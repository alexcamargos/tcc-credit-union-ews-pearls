/* ==========================================================================
   EWS-PEARLS — Documentation Runtime (Vanilla ES6+, Zero Dependencies)
   Handles: Theme toggle, Native SVG Diagrams mount, Mobile drawer,
   Scroll-spy TOC, Ctrl+K Search modal, Code copy, PEARLS Explorer,
   Threshold Simulator, Diagram Switcher Tabs, and Figure Lightbox.
   ========================================================================== */

(function () {
  "use strict";

  const DOC_ROOT = document.documentElement.getAttribute("data-root") || ".";
  const THEME_KEY = "ews-docs-theme";

  function safeStorageSet(key, value) {
    try {
      window.localStorage.setItem(key, value);
    } catch (_) {}
  }

  function getCurrentTheme() {
    return document.documentElement.getAttribute("data-theme") === "dark"
      ? "dark"
      : "light";
  }

  /* ---------- 1. Theme Toggle ---------- */
  function setTheme(theme) {
    const next = theme === "dark" ? "dark" : "light";
    document.documentElement.setAttribute("data-theme", next);
    safeStorageSet(THEME_KEY, next);

    const toggleBtn = document.getElementById("theme-toggle");
    if (toggleBtn) {
      toggleBtn.setAttribute("aria-pressed", next === "dark" ? "true" : "false");
      toggleBtn.setAttribute(
        "aria-label",
        next === "dark" ? "Ativar tema claro" : "Ativar tema escuro"
      );
      const label = toggleBtn.querySelector(".theme-label");
      if (label) label.textContent = next === "dark" ? "Claro" : "Escuro";
    }
  }

  function initThemeToggle() {
    setTheme(getCurrentTheme());
    const toggleBtn = document.getElementById("theme-toggle");
    if (toggleBtn) {
      toggleBtn.addEventListener("click", () => {
        setTheme(getCurrentTheme() === "dark" ? "light" : "dark");
      });
    }
  }

  /* ---------- 2. Mobile Sidebar Drawer ---------- */
  function initSidebar() {
    const toggle = document.getElementById("menu-toggle");
    const backdrop = document.getElementById("sidebar-backdrop");
    const sidebar = document.getElementById("sidebar");
    if (!toggle || !sidebar) return;

    function close() {
      document.body.classList.remove("is-sidebar-open");
      toggle.setAttribute("aria-expanded", "false");
    }

    toggle.addEventListener("click", () => {
      const open = document.body.classList.toggle("is-sidebar-open");
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
    });

    if (backdrop) backdrop.addEventListener("click", close);

    sidebar.querySelectorAll("a").forEach((link) => {
      link.addEventListener("click", () => {
        if (window.innerWidth <= 900) close();
      });
    });

    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && document.body.classList.contains("is-sidebar-open")) {
        close();
        toggle.focus();
      }
    });
  }

  /* ---------- 3. Scroll-Spy TOC ---------- */
  function initScrollSpy() {
    const tocLinks = Array.from(document.querySelectorAll(".toc-link"));
    if (!tocLinks.length) return;

    const map = new Map();
    tocLinks.forEach((link) => {
      const id = (link.getAttribute("href") || "").replace(/^#/, "");
      if (!id) return;
      const target = document.getElementById(id);
      if (target) map.set(id, { link, target });
    });
    if (!map.size) return;

    function setActive(activeId) {
      tocLinks.forEach((l) => l.classList.remove("is-active"));
      const entry = map.get(activeId);
      if (entry) entry.link.classList.add("is-active");
    }

    if ("IntersectionObserver" in window) {
      const observer = new IntersectionObserver(
        (entries) => {
          const visible = entries
            .filter((e) => e.isIntersecting)
            .sort((a, b) => a.boundingClientRect.top - b.boundingClientRect.top);
          if (visible.length) setActive(visible[0].target.id);
        },
        { rootMargin: "-76px 0px -68% 0px", threshold: 0 }
      );
      map.forEach(({ target }) => observer.observe(target));
    }

    const firstKey = map.keys().next().value;
    if (firstKey) setActive(firstKey);
  }

  /* ---------- 4. Code Copy Buttons ---------- */
  function initCopyButtons() {
    document.querySelectorAll(".copy-btn").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const block = btn.closest(".code-block");
        const codeEl = block?.querySelector("pre code") || block?.querySelector("pre");
        if (!codeEl) return;
        const text = codeEl.textContent || "";
        let ok = false;
        try {
          if (navigator.clipboard && navigator.clipboard.writeText) {
            await navigator.clipboard.writeText(text);
            ok = true;
          }
        } catch (_) {
          ok = false;
        }
        if (!ok) {
          const ta = document.createElement("textarea");
          ta.value = text;
          ta.style.position = "fixed";
          ta.style.opacity = "0";
          document.body.appendChild(ta);
          ta.select();
          try {
            document.execCommand("copy");
            ok = true;
          } catch (_) {
            ok = false;
          }
          ta.remove();
        }
        const original = btn.dataset.label || btn.textContent || "Copiar";
        btn.dataset.label = original;
        btn.textContent = ok ? "Copiado" : "Falha";
        if (ok) btn.classList.add("is-copied");
        window.setTimeout(() => {
          btn.textContent = original;
          btn.classList.remove("is-copied");
        }, 1600);
      });
    });
  }

  /* ---------- 5. Instant Search Modal (Ctrl+K / /) ---------- */
  function resolveUrl(relPath) {
    if (!relPath) return "#";
    if (/^https?:\/\//i.test(relPath)) return relPath;
    if (DOC_ROOT === ".") return relPath;
    return `${DOC_ROOT}/${relPath}`;
  }

  function normalizeText(value) {
    return (value || "")
      .toLowerCase()
      .normalize("NFD")
      .replace(/[\u0300-\u036f]/g, "");
  }

  function buildSearchItems() {
    const data = window.EWS_DATA || {};
    const items = [...(data.searchIndex || [])];
    (data.pearlsIndicators || []).forEach((ind) => {
      items.push({
        title: `${ind.code} — ${ind.name}`,
        url: "pages/pearls.html#explorador-pearls",
        kind: `Pilar ${ind.pillar}`,
        desc: `${ind.formula} | ${ind.shapPct !== "—" ? `SHAP ${ind.shapPct}` : "Sem rank G.1"}`,
        searchQuery: ind.code,
      });
    });
    return items;
  }

  function initSearch() {
    const modal = document.getElementById("search-modal");
    const trigger = document.getElementById("search-trigger");
    const input = document.getElementById("search-input");
    const resultsEl = document.getElementById("search-results");
    if (!modal || !input || !resultsEl) return;

    const allItems = buildSearchItems();
    let selectedIdx = 0;

    function renderResults(query) {
      const q = normalizeText(query.trim());
      const matches = q
        ? allItems.filter((item) => {
            const hay = normalizeText(
              `${item.title} ${item.kind} ${item.desc} ${item.searchQuery || ""}`
            );
            return q.split(/\s+/).every((part) => hay.includes(part));
          })
        : allItems.slice(0, 12);

      selectedIdx = 0;
      resultsEl.innerHTML = "";

      if (!matches.length) {
        const empty = document.createElement("div");
        empty.className = "search-empty";
        empty.textContent = `Nenhum resultado para "${query}".`;
        resultsEl.appendChild(empty);
        return;
      }

      matches.slice(0, 24).forEach((item, idx) => {
        const link = document.createElement("a");
        link.className = "search-result-item" + (idx === 0 ? " is-selected" : "");
        const targetUrl = resolveUrl(item.url);
        link.href = item.searchQuery
          ? `${targetUrl.split("#")[0]}?q=${encodeURIComponent(item.searchQuery)}${targetUrl.includes("#") ? "#" + targetUrl.split("#")[1] : ""}`
          : targetUrl;

        const top = document.createElement("div");
        top.className = "search-result-top";
        const title = document.createElement("span");
        title.className = "search-result-title";
        title.textContent = item.title;
        const kind = document.createElement("span");
        kind.className = "search-result-kind";
        kind.textContent = item.kind;
        top.appendChild(title);
        top.appendChild(kind);

        const desc = document.createElement("div");
        desc.className = "search-result-desc";
        desc.textContent = item.desc;

        link.appendChild(top);
        link.appendChild(desc);
        link.addEventListener("click", closeModal);
        resultsEl.appendChild(link);
      });
    }

    function updateSelection(nextIdx) {
      const nodes = Array.from(resultsEl.querySelectorAll(".search-result-item"));
      if (!nodes.length) return;
      selectedIdx = (nextIdx + nodes.length) % nodes.length;
      nodes.forEach((n, i) => n.classList.toggle("is-selected", i === selectedIdx));
      nodes[selectedIdx].scrollIntoView({ block: "nearest" });
    }

    function openModal() {
      modal.hidden = false;
      document.body.style.overflow = "hidden";
      renderResults(input.value);
      window.setTimeout(() => input.focus(), 10);
    }

    function closeModal() {
      modal.hidden = true;
      document.body.style.overflow = "";
      if (trigger) trigger.focus();
    }

    if (trigger) trigger.addEventListener("click", openModal);
    modal.addEventListener("click", (event) => {
      if (event.target === modal) closeModal();
    });
    input.addEventListener("input", () => renderResults(input.value));
    input.addEventListener("keydown", (event) => {
      if (event.key === "ArrowDown") {
        event.preventDefault();
        updateSelection(selectedIdx + 1);
      } else if (event.key === "ArrowUp") {
        event.preventDefault();
        updateSelection(selectedIdx - 1);
      } else if (event.key === "Enter") {
        const active = resultsEl.querySelector(".search-result-item.is-selected");
        if (active) {
          event.preventDefault();
          window.location.href = active.getAttribute("href") || "#";
          closeModal();
        }
      } else if (event.key === "Escape") {
        event.preventDefault();
        closeModal();
      }
    });

    document.addEventListener("keydown", (event) => {
      const isCmdK = (event.ctrlKey || event.metaKey) && event.key.toLowerCase() === "k";
      const targetTag = (event.target?.tagName || "").toLowerCase();
      const typing = targetTag === "input" || targetTag === "textarea" || targetTag === "select";
      const inDiagram = Boolean(event.target?.closest?.(".diagram-stage"));

      if (isCmdK) {
        event.preventDefault();
        if (modal.hidden) openModal();
        else closeModal();
      } else if (event.key === "/" && !typing && !inDiagram && modal.hidden) {
        event.preventDefault();
        openModal();
      }
    });
  }

  /* ---------- 6. Diagram Switcher Tabs (pages/diagramas.html) ---------- */
  function initDiagramSwitcher() {
    const switcherMount = document.getElementById("diagram-switcher-mount");
    const buttons = Array.from(document.querySelectorAll("[data-switch-diagram]"));
    if (!switcherMount || !buttons.length || !window.EWS_DIAGRAM_ENGINE) return;

    buttons.forEach((btn) => {
      btn.addEventListener("click", () => {
        const key = btn.getAttribute("data-switch-diagram");
        buttons.forEach((b) => {
          const active = b === btn;
          b.classList.toggle("is-active", active);
          b.setAttribute("aria-pressed", active ? "true" : "false");
        });
        switcherMount.setAttribute("data-diagram", key);
        switcherMount.setAttribute("data-height", key === "pearls" ? "680" : "560");
        window.EWS_DIAGRAM_ENGINE.mount(switcherMount, key);
      });
    });
  }

  /* ---------- 7. Interactive PEARLS Explorer (pearls.html) ---------- */
  function initPearlsExplorer() {
    const tableBody = document.getElementById("pearls-table-body");
    const countEl = document.getElementById("pearls-count");
    const searchInput = document.getElementById("pearls-search");
    const proxyCheckbox = document.getElementById("pearls-only-proxy");
    const pillButtons = Array.from(document.querySelectorAll("[data-pillar-filter]"));
    if (!tableBody || !window.EWS_DATA?.pearlsIndicators) return;

    const indicators = window.EWS_DATA.pearlsIndicators;
    let activePillar = "ALL";

    try {
      const urlQ = new URLSearchParams(window.location.search).get("q");
      if (urlQ && searchInput) searchInput.value = urlQ;
    } catch (_) {}

    function render() {
      const q = normalizeText((searchInput?.value || "").trim());
      const onlyProxy = Boolean(proxyCheckbox?.checked);

      const filtered = indicators.filter((item) => {
        if (activePillar !== "ALL" && item.pillar !== activePillar) return false;
        if (onlyProxy && !item.isProxy) return false;
        if (q) {
          const hay = normalizeText(
            `${item.code} ${item.name} ${item.formula} ${item.accounts} ${item.note}`
          );
          return q.split(/\s+/).every((part) => hay.includes(part));
        }
        return true;
      });

      tableBody.innerHTML = "";
      if (!filtered.length) {
        const tr = document.createElement("tr");
        const td = document.createElement("td");
        td.colSpan = 6;
        td.style.textAlign = "center";
        td.textContent = "Nenhum indicador corresponde aos filtros aplicados.";
        tr.appendChild(td);
        tableBody.appendChild(tr);
      } else {
        filtered.forEach((item) => {
          const tr = document.createElement("tr");

          const tdCode = document.createElement("td");
          const code = document.createElement("code");
          code.textContent = item.code;
          tdCode.appendChild(code);
          if (item.isProxy) {
            tdCode.appendChild(document.createElement("br"));
            const badge = document.createElement("span");
            badge.className = "badge badge--yellow";
            badge.style.marginTop = "4px";
            badge.textContent = "proxy";
            tdCode.appendChild(badge);
          }

          const tdPillar = document.createElement("td");
          tdPillar.className = "center";
          const pBadge = document.createElement("span");
          pBadge.className = "badge";
          pBadge.textContent = item.pillar;
          tdPillar.appendChild(pBadge);

          const tdName = document.createElement("td");
          const strong = document.createElement("strong");
          strong.textContent = item.name;
          const noteDiv = document.createElement("div");
          noteDiv.style.fontSize = "0.8rem";
          noteDiv.style.color = "var(--text-muted)";
          noteDiv.style.marginTop = "2px";
          noteDiv.textContent = item.note;
          tdName.appendChild(strong);
          tdName.appendChild(noteDiv);

          const tdFormula = document.createElement("td");
          const fSpan = document.createElement("div");
          fSpan.style.fontFamily = "var(--font-mono)";
          fSpan.style.fontSize = "0.78rem";
          fSpan.textContent = item.formula;
          const accDiv = document.createElement("div");
          accDiv.style.fontSize = "0.75rem";
          accDiv.style.color = "var(--text-muted)";
          accDiv.style.marginTop = "2px";
          accDiv.textContent = item.accounts;
          tdFormula.appendChild(fSpan);
          tdFormula.appendChild(accDiv);

          const tdShap = document.createElement("td");
          tdShap.className = "num";
          tdShap.textContent = item.shapPct === "—" ? "—" : item.shapPct;
          if (item.shapRank !== null) {
            const rankDiv = document.createElement("div");
            rankDiv.style.fontSize = "0.74rem";
            rankDiv.style.color = "var(--text-muted)";
            rankDiv.textContent = `#${item.shapRank}`;
            tdShap.appendChild(rankDiv);
          }

          const tdDir = document.createElement("td");
          tdDir.style.fontSize = "0.8125rem";
          tdDir.textContent = item.direction;

          tr.appendChild(tdCode);
          tr.appendChild(tdPillar);
          tr.appendChild(tdName);
          tr.appendChild(tdFormula);
          tr.appendChild(tdShap);
          tr.appendChild(tdDir);
          tableBody.appendChild(tr);
        });
      }

      if (countEl) {
        countEl.textContent = `Exibindo ${filtered.length} de ${indicators.length} indicadores canônicos`;
      }
    }

    pillButtons.forEach((btn) => {
      btn.addEventListener("click", () => {
        activePillar = btn.getAttribute("data-pillar-filter") || "ALL";
        pillButtons.forEach((b) => {
          const isAct = b === btn;
          b.classList.toggle("is-active", isAct);
          b.setAttribute("aria-pressed", isAct ? "true" : "false");
        });
        render();
      });
    });

    if (searchInput) searchInput.addEventListener("input", render);
    if (proxyCheckbox) proxyCheckbox.addEventListener("change", render);
    render();
  }

  /* ---------- 8. Interactive Threshold Simulator (governanca-ews.html) ---------- */
  function initThresholdSimulator() {
    const slider = document.getElementById("sim-slider");
    const grid = window.EWS_DATA?.thresholdGrid;
    if (!slider || !Array.isArray(grid) || !grid.length) return;

    const elTau = document.getElementById("sim-tau");
    const elAlerts = document.getElementById("sim-alerts");
    const elRecall = document.getElementById("sim-recall");
    const elPrecision = document.getElementById("sim-precision");
    const elFn = document.getElementById("sim-fn");
    const elCost = document.getElementById("sim-cost");
    const elF1 = document.getElementById("sim-f1");
    const elBand = document.getElementById("sim-band");
    const elProfile = document.getElementById("sim-profile");
    const elAction = document.getElementById("sim-action");
    const tableRows = Array.from(document.querySelectorAll("[data-threshold-row]"));
    const presetButtons = Array.from(document.querySelectorAll("[data-sim-preset]"));

    const bandClassMap = {
      regular: "badge badge--regular",
      yellow: "badge badge--yellow",
      orange: "badge badge--orange",
      red: "badge badge--red",
    };

    const fmt = (n) => Number(n).toLocaleString("pt-BR");

    function update(index) {
      const idx = Math.max(0, Math.min(grid.length - 1, Number(index)));
      const row = grid[idx];
      slider.value = String(idx);

      if (elTau) elTau.textContent = row.label;
      if (elAlerts) elAlerts.textContent = fmt(row.alerts);
      if (elRecall) elRecall.textContent = row.recall;
      if (elPrecision) elPrecision.textContent = row.precision;
      if (elFn) elFn.textContent = fmt(row.fn);
      if (elCost) elCost.textContent = fmt(row.cost);
      if (elF1) elF1.textContent = row.f1;
      if (elBand) {
        elBand.className = bandClassMap[row.band] || "badge";
        elBand.textContent = row.bandLabel;
      }
      if (elProfile) elProfile.textContent = row.profile;
      if (elAction) elAction.textContent = row.action;

      tableRows.forEach((tr) => {
        tr.classList.toggle("is-highlight", tr.getAttribute("data-threshold-row") === row.tau);
      });
      presetButtons.forEach((btn) => {
        const match = Number(btn.getAttribute("data-sim-preset")) === idx;
        btn.classList.toggle("is-active", match);
        btn.setAttribute("aria-pressed", match ? "true" : "false");
      });
    }

    slider.addEventListener("input", () => update(slider.value));
    presetButtons.forEach((btn) => {
      btn.addEventListener("click", () => update(btn.getAttribute("data-sim-preset")));
    });
    tableRows.forEach((tr) => {
      tr.style.cursor = "pointer";
      tr.addEventListener("click", () => {
        const found = grid.findIndex((item) => item.tau === tr.getAttribute("data-threshold-row"));
        if (found >= 0) update(found);
      });
    });

    update(2);
  }

  /* ---------- 9. Image Lightbox ---------- */
  function initLightbox() {
    const imgs = Array.from(document.querySelectorAll(".doc-figure img"));
    if (!imgs.length) return;

    const modal = document.createElement("div");
    modal.className = "lightbox-modal";
    modal.hidden = true;
    modal.setAttribute("role", "dialog");
    modal.setAttribute("aria-modal", "true");
    modal.setAttribute("aria-label", "Visualização ampliada da figura");

    const box = document.createElement("div");
    box.className = "lightbox-content";
    const fullImg = document.createElement("img");
    fullImg.alt = "";
    const bar = document.createElement("div");
    bar.className = "lightbox-bar";
    const caption = document.createElement("span");
    const closeBtn = document.createElement("button");
    closeBtn.type = "button";
    closeBtn.className = "btn btn-sm";
    closeBtn.textContent = "Fechar (Esc)";

    bar.appendChild(caption);
    bar.appendChild(closeBtn);
    box.appendChild(fullImg);
    box.appendChild(bar);
    modal.appendChild(box);
    document.body.appendChild(modal);

    let lastFocus = null;
    function close() {
      modal.hidden = true;
      document.body.style.overflow = "";
      if (lastFocus) lastFocus.focus();
    }

    imgs.forEach((img) => {
      img.setAttribute("tabindex", "0");
      const open = () => {
        lastFocus = img;
        fullImg.src = img.src;
        fullImg.alt = img.alt;
        const figCaption = img.closest("figure")?.querySelector("figcaption");
        caption.textContent = figCaption ? figCaption.textContent.trim() : img.alt;
        modal.hidden = false;
        document.body.style.overflow = "hidden";
        closeBtn.focus();
      };
      img.addEventListener("click", open);
      img.addEventListener("keydown", (event) => {
        if (event.key === "Enter" || event.key === " ") {
          event.preventDefault();
          open();
        }
      });
    });

    closeBtn.addEventListener("click", close);
    modal.addEventListener("click", (event) => {
      if (event.target === modal) close();
    });
    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && !modal.hidden) close();
    });
  }

  /* ---------- Bootstrap ---------- */
  document.addEventListener("DOMContentLoaded", () => {
    initThemeToggle();
    initSidebar();
    initScrollSpy();
    initCopyButtons();
    initSearch();
    if (window.EWS_DIAGRAM_ENGINE) {
      window.EWS_DIAGRAM_ENGINE.mountAll();
    }
    initDiagramSwitcher();
    initPearlsExplorer();
    initThresholdSimulator();
    initLightbox();
  });
})();
