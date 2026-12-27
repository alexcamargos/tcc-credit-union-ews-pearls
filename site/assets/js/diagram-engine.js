/* ==========================================================================
   EWS-PEARLS — Native Interactive SVG Diagram Engine (Pure Vanilla ES6+)
   Zero external dependencies. Supports 7 diagram types:
     dataflow | architecture | erd | tree | workflow | timeline | lifecycle
   Features:
     - Animated flow strokes & moving pulse dots (toggleable + reduced motion)
     - Pan & Zoom (drag, wheel, +, -, 100%, Fit)
     - Click-to-focus highlighting & slide-in Inspector with GitHub source links
     - Node Finder (/)
     - Directed Route Probe (R) via BFS
     - Semantic Lens filter pills (L)
     - Radar minimap (M)
     - Collapsible branches in Tree diagrams
     - Native SVG & 2x PNG export with resolved Light/Dark theme colors
     - Fullscreen stage mode (Escape to exit)
   ========================================================================== */

(function () {
  "use strict";

  const SVG_NS = "http://www.w3.org/2000/svg";
  const REPO_BLOB =
    "https://github.com/alexcamargos/tcc-credit-union-ews-pearls/blob/main/";
  const DOC_ROOT = document.documentElement.getAttribute("data-root") || ".";

  const TYPE_LABELS = {
    external: "Fonte Externa",
    backend: "Backend / Pipeline",
    database: "Base / Parquet",
    security: "Guarda / Anti-Leakage",
    frontend: "Interface / CLI",
    cloud: "Arquitetura / Módulo",
    start: "Estado Inicial",
    waiting: "Atenção / Preventivo",
    active: "Supervisão Ativa",
    decision: "Decisão / Crítico",
    neutral: "Resolução",
    end: "Encerramento",
    failure: "Intervenção / Terminal",
    recovery: "Holdout / Retomada",
    raw: "Raw",
    intermediary: "Intermediary",
    processed: "Processed",
    auditoria: "Auditoria",
    default: "Marco",
    change: "Mudança",
    action: "Validação",
    alert: "Alerta / Choque",
    pillar: "Pilar PEARLS",
    root: "Sistema",
    indicator: "Indicador",
  };

  function el(tag, attrs, parent) {
    const node = document.createElementNS(SVG_NS, tag);
    if (attrs) {
      for (const [k, v] of Object.entries(attrs)) {
        if (v !== undefined && v !== null) node.setAttribute(k, String(v));
      }
    }
    if (parent) parent.appendChild(node);
    return node;
  }

  function h(tag, attrs, children) {
    const node = document.createElement(tag);
    if (attrs) {
      for (const [k, v] of Object.entries(attrs)) {
        if (k === "class") node.className = v;
        else if (k === "text") node.textContent = v;
        else if (k.startsWith("on") && typeof v === "function") {
          node.addEventListener(k.slice(2).toLowerCase(), v);
        } else if (v !== undefined && v !== null && v !== false) {
          node.setAttribute(k, v === true ? "" : String(v));
        }
      }
    }
    if (Array.isArray(children)) {
      children.forEach((c) => {
        if (c) node.appendChild(typeof c === "string" ? document.createTextNode(c) : c);
      });
    }
    return node;
  }

  function clamp(v, min, max) {
    return Math.max(min, Math.min(max, v));
  }

  function norm(s) {
    return (s || "")
      .toLowerCase()
      .normalize("NFD")
      .replace(/[\u0300-\u036f]/g, "");
  }

  function trunc(str, maxLen) {
    const s = String(str || "").trim();
    if (s.length <= maxLen) return s;
    return s.slice(0, Math.max(1, maxLen - 1)).trimEnd() + "…";
  }

  function wrapLines(str, maxChars, maxLines) {
    const words = String(str || "").trim().split(/\s+/).filter(Boolean);
    if (!words.length) return [];
    const lines = [];
    let current = "";
    for (const word of words) {
      const candidate = current ? `${current} ${word}` : word;
      if (candidate.length <= maxChars) {
        current = candidate;
      } else {
        if (current) lines.push(current);
        current = word.length > maxChars ? trunc(word, maxChars) : word;
        if (lines.length >= maxLines - 1) {
          lines.push(trunc(words.slice(words.indexOf(word)).join(" "), maxChars));
          return lines;
        }
      }
    }
    if (current) lines.push(current);
    return lines.slice(0, maxLines);
  }

  function resolveDocHref(href) {
    if (!href) return "#";
    if (/^https?:\/\//i.test(href)) return href;
    return DOC_ROOT === "." ? href : `${DOC_ROOT}/${href}`;
  }

  function nodeColorClass(type) {
    const allowed = new Set([
      "external",
      "backend",
      "database",
      "security",
      "frontend",
      "cloud",
      "start",
      "waiting",
      "active",
      "decision",
      "neutral",
      "end",
      "failure",
      "recovery",
      "raw",
      "intermediary",
      "processed",
      "auditoria",
      "default",
      "change",
      "action",
      "alert",
      "pillar",
      "root",
      "indicator",
    ]);
    return allowed.has(type) ? type : "backend";
  }

  /* ----------------------------------------------------------------------
     Icon paths (14x14 minimal monoline glyphs)
     ---------------------------------------------------------------------- */
  function drawIcon(parent, name, x, y, strokeVar) {
    const g = el("g", {
      transform: `translate(${x}, ${y})`,
      fill: "none",
      stroke: strokeVar || "currentColor",
      "stroke-width": "1.6",
      "stroke-linecap": "round",
      "stroke-linejoin": "round",
      class: "diag-node-icon",
    }, parent);
    switch (name) {
      case "database":
        el("ellipse", { cx: 7, cy: 3.5, rx: 5, ry: 2 }, g);
        el("path", { d: "M2 3.5v7c0 1.1 2.2 2 5 2s5-.9 5-2v-7M2 7c0 1.1 2.2 2 5 2s5-.9 5-2" }, g);
        break;
      case "lock":
        el("rect", { x: 2.5, y: 6.5, width: 9, height: 6, rx: 1.5 }, g);
        el("path", { d: "M4.5 6.5V4.8a2.5 2.5 0 0 1 5 0v1.7" }, g);
        break;
      case "globe":
        el("circle", { cx: 7, cy: 7, r: 5.5 }, g);
        el("path", { d: "M1.5 7h11M7 1.5c1.8 2 1.8 9 0 11M7 1.5c-1.8 2-1.8 9 0 11" }, g);
        break;
      case "terminal":
        el("path", { d: "m3 4.5 3 2.5-3 2.5M7.5 10h3.5" }, g);
        break;
      case "filter":
        el("path", { d: "M2 3h10L8 7.6v3.7L6 10V7.6L2 3z" }, g);
        break;
      case "chart":
        el("path", { d: "M2.5 11.5h9M4.5 11.5V7m3 4.5V4m3 7.5V5.8" }, g);
        break;
      case "calendar":
        el("rect", { x: 2, y: 3, width: 10, height: 9, rx: 1.5 }, g);
        el("path", { d: "M2 6h10M4.5 1.8v2.4M9.5 1.8v2.4" }, g);
        break;
      case "search":
        el("circle", { cx: 6.2, cy: 6.2, r: 3.8 }, g);
        el("path", { d: "m9.2 9.2 2.8 2.8" }, g);
        break;
      case "flag":
        el("path", { d: "M3.5 12.5V2.5m0 .5h7l-1.6 2.5 1.6 2.5h-7" }, g);
        break;
      case "stop":
        el("circle", { cx: 7, cy: 7, r: 5.2 }, g);
        el("path", { d: "m3.5 3.5 7 7" }, g);
        break;
      case "sync":
        el("path", { d: "M11.5 6a4.8 4.8 0 0 0-8-2.2L2 5.3M2.5 8a4.8 4.8 0 0 0 8 2.2L12 8.7" }, g);
        break;
      case "doc":
        el("path", { d: "M3.5 2h5l3 3v7h-8zM8.5 2v3h3M5.5 7.5h4M5.5 9.8h4" }, g);
        break;
      case "brain":
      case "ai":
        el("circle", { cx: 7, cy: 7, r: 2.2 }, g);
        el("path", { d: "M7 1.8v2m0 6.4v2M1.8 7h2m6.4 0h2M3.3 3.3l1.4 1.4m4.6 4.6 1.4 1.4M10.7 3.3 9.3 4.7M4.7 9.3l-1.4 1.4" }, g);
        break;
      default:
        el("rect", { x: 2.2, y: 2.2, width: 9.6, height: 9.6, rx: 2 }, g);
        el("path", { d: "M5 7h4M7 5v4" }, g);
    }
  }

  /* ----------------------------------------------------------------------
     Layout Engine 1: Dataflow (5 vertical stages)
     ---------------------------------------------------------------------- */
  function layoutDataflow(spec) {
    const stages = spec.stages || [];
    const colW = 248;
    const colGap = 44;
    const padX = 36;
    const headerH = 56;
    const nodeW = 212;
    const nodeH = 82;
    const rowGap = 28;
    const topY = 82;

    const byStage = stages.map(() => []);
    (spec.nodes || []).forEach((n) => {
      const idx = clamp(Number(n.stage) || 0, 0, Math.max(0, stages.length - 1));
      byStage[idx].push(n);
    });

    const maxRows = Math.max(1, ...byStage.map((arr) => arr.length));
    const innerH = maxRows * nodeH + Math.max(0, maxRows - 1) * rowGap;
    const totalW = padX * 2 + stages.length * colW + Math.max(0, stages.length - 1) * colGap;
    const totalH = topY + innerH + 64;

    const zones = stages.map((st, idx) => ({
      x: padX + idx * (colW + colGap),
      y: 22,
      w: colW,
      h: totalH - 44,
      label: `${idx + 1}. ${st.label}`,
      kind: "stage",
    }));

    const nodes = [];
    byStage.forEach((arr, sIdx) => {
      const groupH = arr.length * nodeH + Math.max(0, arr.length - 1) * rowGap;
      const startY = topY + (innerH - groupH) / 2;
      const x = padX + sIdx * (colW + colGap) + (colW - nodeW) / 2;
      arr.forEach((n, rIdx) => {
        nodes.push({
          ...n,
          x,
          y: startY + rIdx * (nodeH + rowGap),
          w: nodeW,
          h: nodeH,
          semantic: n.type || "backend",
        });
      });
    });

    const nodeMap = new Map(nodes.map((n) => [n.id, n]));
    const edges = (spec.flows || []).map((f) => {
      const a = nodeMap.get(f.from);
      const b = nodeMap.get(f.to);
      if (!a || !b) return null;
      const sameCol = Math.abs(a.x - b.x) < 10;
      let path;
      let lx;
      let ly;
      if (sameCol) {
        const down = b.y > a.y;
        const rowDiff = Math.abs((Number(b.row) || 0) - (Number(a.row) || 0));
        if (rowDiff > 1) {
          // Route long vertical edges cleanly around the right side of intermediate entities
          const sx = a.x + a.w;
          const sy = a.y + a.h * 0.65;
          const ex = b.x + b.w;
          const ey = b.y + b.h * 0.35;
          const outX = Math.max(sx, ex) + 78;
          path = `M ${sx} ${sy} C ${outX} ${sy}, ${outX} ${ey}, ${ex} ${ey}`;
          lx = outX;
          ly = (sy + ey) / 2;
        } else {
          const x1 = a.x + a.w / 2;
          const y1 = down ? a.y + a.h : a.y;
          const x2 = b.x + b.w / 2;
          const y2 = down ? b.y : b.y + b.h;
          path = `M ${x1} ${y1} L ${x2} ${y2}`;
          lx = x1 + 52;
          ly = (y1 + y2) / 2;
        }
      } else {
        const right = b.x > a.x;
        const x1 = right ? a.x + a.w : a.x;
        const y1 = a.y + a.h / 2;
        const x2 = right ? b.x : b.x + b.w;
        const y2 = b.y + b.h / 2;
        const dx = Math.max(40, Math.abs(x2 - x1) * 0.45);
        path = `M ${x1} ${y1} C ${x1 + (right ? dx : -dx)} ${y1}, ${x2 - (right ? dx : -dx)} ${y2}, ${x2} ${y2}`;
        lx = (x1 + x2) / 2;
        ly = (y1 + y2) / 2 - 4;
      }
      return {
        ...f,
        path,
        lx,
        ly,
        displayLabel: f.label || f.classification || "",
        subLabel: f.classification && f.classification !== f.label ? f.classification : "",
        emphasis: f.variant === "emphasis",
        warn: f.variant === "security" || f.role === "error",
        dashed: f.variant === "dashed" || f.variant === "security" || f.role === "error",
      };
    }).filter(Boolean);

    return { width: totalW, height: totalH, zones, nodes, edges, headerH };
  }

  /* ----------------------------------------------------------------------
     Layout Engine 2: Architecture (Boundaries + Unwrapped Top/Bottom Nodes)
     ---------------------------------------------------------------------- */
  function layoutArchitecture(spec) {
    const boundaries = spec.boundaries || [];
    const components = spec.components || [];
    const compMap = new Map(components.map((c) => [c.id, c]));

    const wrappedIds = new Set();
    boundaries.forEach((b) => (b.wraps || []).forEach((id) => wrappedIds.add(id)));

    const unwrapped = components.filter((c) => !wrappedIds.has(c.id));
    const inDeg = new Map(unwrapped.map((c) => [c.id, 0]));
    (spec.connections || []).forEach((conn) => {
      if (inDeg.has(conn.to)) {
        inDeg.set(conn.to, (inDeg.get(conn.to) || 0) + 1);
      }
    });
    const topNodes = unwrapped.filter((c) => (inDeg.get(c.id) || 0) === 0);
    const bottomNodes = unwrapped.filter((c) => (inDeg.get(c.id) || 0) > 0);

    const nodeW = 224;
    const nodeH = 82;
    const bPadX = 22;
    const bPadTop = 44;
    const bPadBottom = 22;
    const bGapX = 48;
    const nodeGapY = 24;
    const marginX = 40;

    const maxInBoundary = Math.max(1, ...boundaries.map((b) => (b.wraps || []).length));
    const boundaryInnerH = maxInBoundary * nodeH + Math.max(0, maxInBoundary - 1) * nodeGapY;
    const boundaryW = nodeW + bPadX * 2;
    const boundaryH = bPadTop + boundaryInnerH + bPadBottom;

    const topRowH = topNodes.length ? nodeH + 54 : 0;
    const bottomRowH = bottomNodes.length ? nodeH + 54 : 0;
    const totalW = Math.max(
      marginX * 2 + boundaries.length * boundaryW + Math.max(0, boundaries.length - 1) * bGapX,
      marginX * 2 + Math.max(topNodes.length, bottomNodes.length) * (nodeW + 40)
    );
    const midY = 30 + topRowH;
    const totalH = midY + boundaryH + bottomRowH + 34;

    const zones = [];
    const nodes = [];

    // Top unwrapped nodes centered horizontally
    if (topNodes.length) {
      const span = topNodes.length * nodeW + (topNodes.length - 1) * 40;
      const sx = (totalW - span) / 2;
      topNodes.forEach((c, i) => {
        nodes.push({ ...c, x: sx + i * (nodeW + 40), y: 26, w: nodeW, h: nodeH, semantic: c.type || "frontend" });
      });
    }

    // Boundary columns
    const allBoundsW = boundaries.length * boundaryW + Math.max(0, boundaries.length - 1) * bGapX;
    const bxStart = (totalW - allBoundsW) / 2;
    boundaries.forEach((b, bIdx) => {
      const bx = bxStart + bIdx * (boundaryW + bGapX);
      zones.push({ x: bx, y: midY, w: boundaryW, h: boundaryH, label: b.label, kind: "boundary" });
      const items = (b.wraps || []).map((id) => compMap.get(id)).filter(Boolean);
      const groupH = items.length * nodeH + Math.max(0, items.length - 1) * nodeGapY;
      const nyStart = midY + bPadTop + (boundaryInnerH - groupH) / 2;
      items.forEach((c, idx) => {
        nodes.push({ ...c, x: bx + bPadX, y: nyStart + idx * (nodeH + nodeGapY), w: nodeW, h: nodeH, semantic: c.type || "backend" });
      });
    });

    // Bottom unwrapped nodes centered horizontally
    if (bottomNodes.length) {
      const span = bottomNodes.length * nodeW + (bottomNodes.length - 1) * 40;
      const sx = (totalW - span) / 2;
      const by = midY + boundaryH + 46;
      bottomNodes.forEach((c, i) => {
        nodes.push({ ...c, x: sx + i * (nodeW + 40), y: by, w: nodeW, h: nodeH, semantic: c.type || "security" });
      });
    }

    const nodeMap = new Map(nodes.map((n) => [n.id, n]));
    const edges = (spec.connections || []).map((c) => {
      const a = nodeMap.get(c.from);
      const b = nodeMap.get(c.to);
      if (!a || !b) return null;
      const acx = a.x + a.w / 2;
      const acy = a.y + a.h / 2;
      const bcx = b.x + b.w / 2;
      const bcy = b.y + b.h / 2;
      const sameCol = Math.abs(acx - bcx) < 20;
      let path;
      let lx;
      let ly;
      if (sameCol) {
        const down = bcy > acy;
        const y1 = down ? a.y + a.h : a.y;
        const y2 = down ? b.y : b.y + b.h;
        path = `M ${acx} ${y1} L ${bcx} ${y2}`;
        lx = acx;
        ly = (y1 + y2) / 2;
      } else if (Math.abs(a.y - (midY + boundaryH + 46)) < 20 || Math.abs(b.y - (midY + boundaryH + 46)) < 20 || Math.abs(a.y - 26) < 10) {
        const down = bcy > acy;
        const x1 = acx;
        const y1 = down ? a.y + a.h : a.y;
        const x2 = bcx;
        const y2 = down ? b.y : b.y + b.h;
        const dy = Math.max(30, Math.abs(y2 - y1) * 0.48);
        path = `M ${x1} ${y1} C ${x1} ${y1 + (down ? dy : -dy)}, ${x2} ${y2 - (down ? dy : -dy)}, ${x2} ${y2}`;
        lx = (x1 + x2) / 2;
        ly = (y1 + y2) / 2;
      } else {
        const right = bcx > acx;
        const x1 = right ? a.x + a.w : a.x;
        const y1 = acy;
        const x2 = right ? b.x : b.x + b.w;
        const y2 = bcy;
        const dx = Math.max(36, Math.abs(x2 - x1) * 0.45);
        path = `M ${x1} ${y1} C ${x1 + (right ? dx : -dx)} ${y1}, ${x2 - (right ? dx : -dx)} ${y2}, ${x2} ${y2}`;
        lx = (x1 + x2) / 2;
        ly = (y1 + y2) / 2 - 4;
      }
      return {
        ...c,
        path,
        lx,
        ly,
        displayLabel: c.label || "",
        emphasis: c.variant === "emphasis",
        warn: c.variant === "security" || c.role === "error",
        dashed: c.variant === "dashed" || c.variant === "security" || c.role === "error",
      };
    }).filter(Boolean);

    return { width: totalW, height: totalH, zones, nodes, edges };
  }

  /* ----------------------------------------------------------------------
     Layout Engine 3: ERD (Grid with attribute rows & cardinalities)
     ---------------------------------------------------------------------- */
  function layoutErd(spec) {
    const entities = spec.entities || [];
    const cardW = 264;
    const headH = 48;
    const attrH = 22;
    const padX = 40;
    const padY = 36;
    const gapX = 160;
    const gapY = 38;

    const maxCol = Math.max(0, ...entities.map((e) => Number(e.col) || 0));
    const maxRow = Math.max(0, ...entities.map((e) => Number(e.row) || 0));

    // Calculate height of each entity
    const rowHeights = new Array(maxRow + 1).fill(0);
    const sized = entities.map((e) => {
      const attrs = e.attributes || [];
      const h = headH + Math.max(1, attrs.length) * attrH + 14;
      const r = Number(e.row) || 0;
      rowHeights[r] = Math.max(rowHeights[r], h);
      return { ...e, h };
    });

    const rowY = [];
    let accY = padY;
    for (let r = 0; r <= maxRow; r++) {
      rowY[r] = accY;
      accY += rowHeights[r] + gapY;
    }

    const totalW = padX * 2 + (maxCol + 1) * cardW + maxCol * gapX + 148;
    const totalH = accY + 12;

    const nodes = sized.map((e) => {
      const col = Number(e.col) || 0;
      const row = Number(e.row) || 0;
      return {
        ...e,
        x: padX + col * (cardW + gapX),
        y: rowY[row] + (rowHeights[row] - e.h) / 2,
        w: cardW,
        h: e.h,
        type: e.tag || "processed",
        semantic: e.tag || "processed",
        isErd: true,
      };
    });

    const nodeMap = new Map(nodes.map((n) => [n.id, n]));
    const edges = (spec.relationships || []).map((rel) => {
      const a = nodeMap.get(rel.from);
      const b = nodeMap.get(rel.to);
      if (!a || !b) return null;
      const sameCol = Math.abs(a.x - b.x) < 10;
      let path;
      let lx;
      let ly;
      if (sameCol) {
        const down = b.y > a.y;
        const rowDiff = Math.abs((Number(b.row) || 0) - (Number(a.row) || 0));
        if (rowDiff > 1) {
          // Route long vertical edges cleanly around the right side of intermediate entities
          const sx = a.x + a.w;
          const sy = a.y + a.h * 0.65;
          const ex = b.x + b.w;
          const ey = b.y + b.h * 0.35;
          const outX = Math.max(sx, ex) + 78;
          path = `M ${sx} ${sy} C ${outX} ${sy}, ${outX} ${ey}, ${ex} ${ey}`;
          lx = outX;
          ly = (sy + ey) / 2;
        } else {
          const x1 = a.x + a.w / 2;
          const y1 = down ? a.y + a.h : a.y;
          const x2 = b.x + b.w / 2;
          const y2 = down ? b.y : b.y + b.h;
          path = `M ${x1} ${y1} L ${x2} ${y2}`;
          lx = x1 + 52;
          ly = (y1 + y2) / 2;
        }
      } else {
        const right = b.x > a.x;
        const x1 = right ? a.x + a.w : a.x;
        const y1 = a.y + Math.min(headH + 18, a.h / 2);
        const x2 = right ? b.x : b.x + b.w;
        const y2 = b.y + Math.min(headH + 18, b.h / 2);
        const dx = Math.max(42, Math.abs(x2 - x1) * 0.45);
        path = `M ${x1} ${y1} C ${x1 + (right ? dx : -dx)} ${y1}, ${x2 - (right ? dx : -dx)} ${y2}, ${x2} ${y2}`;
        lx = (x1 + x2) / 2;
        ly = (y1 + y2) / 2 - 4;
      }
      const fc = rel.fromCardinality === "many" ? "N" : "1";
      const tc = rel.toCardinality === "many" ? "N" : "1";
      const cardLabel = `${fc}:${tc}`;
      return {
        ...rel,
        path,
        lx,
        ly,
        displayLabel: rel.label ? `${rel.label} (${cardLabel})` : cardLabel,
        cardLabel,
        emphasis: rel.variant === "emphasis",
        warn: rel.variant === "security" || rel.role === "error",
        dashed: rel.variant === "dashed" || rel.variant === "security" || rel.role === "error",
      };
    }).filter(Boolean);

    return { width: totalW, height: totalH, zones: [], nodes, edges };
  }

  /* ----------------------------------------------------------------------
     Layout Engine 4: Tree (Horizontal 3-level with collapsible branches)
     ---------------------------------------------------------------------- */
  function layoutTree(spec, collapsedSet) {
    const rawNodes = spec.nodes || [];
    const byId = new Map(rawNodes.map((n) => [n.id, n]));
    const children = new Map();
    rawNodes.forEach((n) => {
      if (n.parent) {
        if (!children.has(n.parent)) children.set(n.parent, []);
        children.get(n.parent).push(n);
      }
    });
    const root = rawNodes.find((n) => !n.parent);
    if (!root) return { width: 800, height: 400, zones: [], nodes: [], edges: [] };

    const xCols = [36, 300, 610];
    const widths = [196, 224, 290];
    const leafH = 38;
    const leafGap = 8;
    const pillarH = 74;
    const pillarGap = 24;
    const padY = 30;

    const nodes = [];
    const edges = [];
    const pillars = children.get(root.id) || [];

    let curY = padY;
    const pillarCenters = [];

    pillars.forEach((p) => {
      const isCollapsed = collapsedSet.has(p.id);
      const kids = children.get(p.id) || [];
      let blockH;
      let py;

      if (isCollapsed || !kids.length) {
        blockH = pillarH;
        py = curY;
      } else {
        blockH = kids.length * leafH + (kids.length - 1) * leafGap;
        py = curY + blockH / 2 - pillarH / 2;
        kids.forEach((k, idx) => {
          const ky = curY + idx * (leafH + leafGap);
          nodes.push({
            ...k,
            x: xCols[2],
            y: ky,
            w: widths[2],
            h: leafH,
            type: k.emphasis ? "frontend" : "indicator",
            semantic: p.label ? p.label.slice(0, 1) : "X",
            isLeaf: true,
          });
          const x1 = xCols[1] + widths[1];
          const y1 = py + pillarH / 2;
          const x2 = xCols[2];
          const y2 = ky + leafH / 2;
          const dx = 42;
          edges.push({
            id: `te_${p.id}_${k.id}`,
            from: p.id,
            to: k.id,
            path: `M ${x1} ${y1} C ${x1 + dx} ${y1}, ${x2 - dx} ${y2}, ${x2} ${y2}`,
            emphasis: Boolean(k.emphasis),
            displayLabel: "",
          });
        });
      }

      nodes.push({
        ...p,
        x: xCols[1],
        y: py,
        w: widths[1],
        h: pillarH,
        type: "pillar",
        semantic: p.label ? p.label.slice(0, 1) : "X",
        collapsible: kids.length > 0,
        childCount: kids.length,
        isCollapsed,
      });

      pillarCenters.push({ id: p.id, cy: py + pillarH / 2 });
      curY += blockH + pillarGap;
    });

    const totalH = Math.max(400, curY - pillarGap + padY);
    const rootH = 68;
    const rootY = totalH / 2 - rootH / 2;
    nodes.unshift({
      ...root,
      x: xCols[0],
      y: rootY,
      w: widths[0],
      h: rootH,
      type: "root",
      semantic: "Sistema",
    });

    pillarCenters.forEach((pc) => {
      const x1 = xCols[0] + widths[0];
      const y1 = rootY + rootH / 2;
      const x2 = xCols[1];
      const y2 = pc.cy;
      edges.push({
        id: `te_root_${pc.id}`,
        from: root.id,
        to: pc.id,
        path: `M ${x1} ${y1} C ${x1 + 36} ${y1}, ${x2 - 36} ${y2}, ${x2} ${y2}`,
        emphasis: true,
        displayLabel: "",
      });
    });

    return { width: xCols[2] + widths[2] + 40, height: totalH, zones: [], nodes, edges };
  }

  /* ----------------------------------------------------------------------
     Layout Engine 5: Workflow (Swimlanes + MainPath left-to-right)
     ---------------------------------------------------------------------- */
  function layoutWorkflow(spec) {
    const lanes = spec.lanes || [];
    const mainPath = spec.mainPath || [];
    const rawNodes = spec.nodes || [];
    const laneLabelW = 148;
    const colW = 186;
    const colGap = 30;
    const nodeW = 164;
    const nodeH = 74;
    const laneH = 122;
    const padTop = 30;
    const padRight = 32;

    const phases = spec.phases || [];
    const mainIdx = new Map(mainPath.map((id, i) => [id, i]));
    const mainCols = Math.max(1, mainPath.length);
    const totalW = laneLabelW + mainCols * colW + (mainCols - 1) * colGap + padRight;
    const phaseBandH = phases.length ? 42 : 0;
    const totalH = padTop + phaseBandH + lanes.length * laneH + 30;

    const laneYMap = new Map();
    const zones = lanes.map((l, idx) => {
      const y = padTop + phaseBandH + idx * laneH;
      laneYMap.set(l.id, y);
      return {
        x: 16,
        y,
        w: totalW - 32,
        h: laneH - 8,
        label: l.label,
        kind: "lane",
        laneLabelW: laneLabelW - 16,
      };
    });

    const nodeMapRaw = new Map(rawNodes.map((n) => [n.id, n]));
    const colOfNode = new Map();
    rawNodes.forEach((n) => {
      if (mainIdx.has(n.id)) colOfNode.set(n.id, mainIdx.get(n.id));
    });
    // Align exception nodes directly beneath their incoming source node
    (spec.edges || []).forEach((e) => {
      if (!colOfNode.has(e.to) && colOfNode.has(e.from)) {
        colOfNode.set(e.to, colOfNode.get(e.from));
      }
    });
    let fallbackCol = 0;
    const nodes = rawNodes.map((n) => {
      const c = colOfNode.has(n.id) ? colOfNode.get(n.id) : fallbackCol++;
      const ly = laneYMap.has(n.lane) ? laneYMap.get(n.lane) : padTop;
      const x = laneLabelW + c * (colW + colGap) + (colW - nodeW) / 2;
      const y = ly + (laneH - 8 - nodeH) / 2;
      return { ...n, x, y, w: nodeW, h: nodeH, semantic: n.lane || n.type || "backend" };
    });

    const nodeMap = new Map(nodes.map((n) => [n.id, n]));
    const phaseBoxes = phases.map((ph) => {
      const members = (ph.nodeIds || []).map((id) => nodeMap.get(id)).filter(Boolean);
      if (!members.length) return null;
      const minX = Math.min(...members.map((m) => m.x));
      const maxX = Math.max(...members.map((m) => m.x + m.w));
      return {
        x: minX - 4,
        y: padTop - 4,
        w: maxX - minX + 8,
        h: 32,
        label: ph.label,
        kind: "phase",
      };
    }).filter(Boolean);
    const allZones = [...phaseBoxes, ...zones];
    const edges = (spec.edges || []).map((e) => {
      const a = nodeMap.get(e.from);
      const b = nodeMap.get(e.to);
      if (!a || !b) return null;
      const isReturn = e.role === "error" || e.variant === "security" || b.lane === "ex" || a.lane === "ex";
      const sameCol = Math.abs(a.x - b.x) < 12;
      let path;
      let lx;
      let ly;
      if (sameCol) {
        const down = b.y > a.y;
        const x1 = a.x + a.w / 2;
        const y1 = down ? a.y + a.h : a.y;
        const x2 = b.x + b.w / 2;
        const y2 = down ? b.y : b.y + b.h;
        path = `M ${x1} ${y1} L ${x2} ${y2}`;
        lx = x1;
        ly = (y1 + y2) / 2;
      } else {
        const right = b.x > a.x;
        const x1 = right ? a.x + a.w : a.x;
        const y1 = a.y + a.h / 2;
        const x2 = right ? b.x : b.x + b.w;
        const y2 = b.y + b.h / 2;
        const dx = Math.max(26, Math.abs(x2 - x1) * 0.48);
        path = `M ${x1} ${y1} C ${x1 + (right ? dx : -dx)} ${y1}, ${x2 - (right ? dx : -dx)} ${y2}, ${x2} ${y2}`;
        lx = (x1 + x2) / 2;
        ly = (y1 + y2) / 2 - 4;
      }
      return {
        ...e,
        path,
        lx,
        ly,
        displayLabel: e.label || "",
        emphasis: e.role === "main" || e.variant === "emphasis",
        dashed: isReturn || e.variant === "dashed",
        warn: e.role === "error" || e.variant === "security",
      };
    }).filter(Boolean);

    return { width: totalW, height: totalH, zones: allZones, nodes, edges };
  }

  /* ----------------------------------------------------------------------
     Layout Engine 6: Timeline (Horizontal axis + 3 swimlanes)
     ---------------------------------------------------------------------- */
  function layoutTimeline(spec) {
    const lanes = spec.lanes || [];
    const events = [...(spec.events || [])].sort((a, b) => new Date(a.at) - new Date(b.at));
    const laneLabelW = 166;
    const stepX = 148;
    const cardW = 140;
    const cardH = 68;
    const laneH = 112;
    const axisY = 58;
    const padRight = 56;

    const totalW = laneLabelW + events.length * stepX + padRight;
    const totalH = axisY + 26 + lanes.length * laneH + 34;

    const laneYMap = new Map();
    const zones = lanes.map((l, idx) => {
      const y = axisY + 26 + idx * laneH;
      laneYMap.set(l.id, y);
      return {
        x: 16,
        y,
        w: totalW - 32,
        h: laneH - 8,
        label: l.label,
        kind: "lane",
        laneLabelW: laneLabelW - 16,
      };
    });

    const nodes = [];
    const edges = [];
    const ticks = [];

    events.forEach((ev, idx) => {
      const cx = laneLabelW + idx * stepX + stepX / 2;
      const ly = laneYMap.get(ev.lane) || axisY + 26;
      const dt = String(ev.at || "").slice(0, 10);
      const year = dt.slice(0, 4);
      const month = Number(dt.slice(5, 7));
      const quarter = month <= 3 ? "Q1" : month <= 6 ? "Q2" : month <= 9 ? "Q3" : "Q4";
      const tickLabel = `${year}-${quarter}`;

      ticks.push({ x: cx, y: axisY, label: tickLabel, kind: ev.kind || "default" });

      const y = ly + (laneH - 8 - cardH) / 2;
      nodes.push({
        id: ev.id,
        label: ev.title,
        sublabel: tickLabel,
        tag: ev.kind || "marco",
        type: ev.kind || "default",
        detail: ev.detail,
        sources: ev.sources,
        x: cx - cardW / 2,
        y,
        w: cardW,
        h: cardH,
        semantic: ev.kind || "default",
        isTimelineEvent: true,
      });

      edges.push({
        id: `tl_drop_${ev.id}`,
        from: ev.id,
        to: ev.id,
        path: `M ${cx} ${axisY + 6} L ${cx} ${y}`,
        displayLabel: "",
        dashed: true,
        isConnectorOnly: true,
      });
    });

    return {
      width: totalW,
      height: totalH,
      zones,
      nodes,
      edges,
      axis: { x1: laneLabelW, x2: totalW - padRight + 10, y: axisY, ticks },
    };
  }

  /* ----------------------------------------------------------------------
     Layout Engine 7: Lifecycle (Main path horizontal + branches above/below)
     ---------------------------------------------------------------------- */
  function layoutLifecycle(spec) {
    const mainPath = spec.mainPath || [];
    const states = spec.states || [];
    const stateMap = new Map(states.map((s) => [s.id, s]));

    const nodeW = 216;
    const nodeH = 86;
    const gapX = 96;
    const padX = 48;
    const midY = 178;

    const mainSet = new Set(mainPath);
    const branches = states.filter((s) => !mainSet.has(s.id));

    const totalW = padX * 2 + mainPath.length * nodeW + Math.max(0, mainPath.length - 1) * gapX;
    const totalH = branches.length ? 410 : 300;

    const nodes = [];
    mainPath.forEach((id, idx) => {
      const s = stateMap.get(id);
      if (!s) return;
      nodes.push({
        ...s,
        x: padX + idx * (nodeW + gapX),
        y: midY,
        w: nodeW,
        h: nodeH,
        semantic: s.type || "neutral",
      });
    });

    // Place branch states below mainPath aligned neatly
    branches.forEach((s, idx) => {
      const anchorIdx = idx === 0 ? 2 : 3;
      const x = clamp(padX + anchorIdx * (nodeW + gapX), padX, totalW - padX - nodeW);
      nodes.push({
        ...s,
        x,
        y: midY + nodeH + 74,
        w: nodeW,
        h: nodeH,
        semantic: s.type || "neutral",
      });
    });

    const nodeMap = new Map(nodes.map((n) => [n.id, n]));
    const edges = (spec.transitions || []).map((t, idx) => {
      const a = nodeMap.get(t.from);
      const b = nodeMap.get(t.to);
      if (!a || !b) return null;
      const forward = b.x > a.x;
      const sameRow = Math.abs(a.y - b.y) < 10;
      let path;
      let lx;
      let ly;
      if (sameRow && forward && Math.abs(b.x - (a.x + a.w)) <= gapX + 12) {
        const x1 = a.x + a.w;
        const y1 = a.y + a.h / 2;
        const x2 = b.x;
        const y2 = b.y + b.h / 2;
        path = `M ${x1} ${y1} L ${x2} ${y2}`;
        lx = (x1 + x2) / 2;
        ly = y1 - 12;
      } else if (sameRow && !forward) {
        // Return arc routed cleanly above main path
        const arcH = 54 + (idx % 3) * 26;
        const x1 = a.x + a.w / 2;
        const y1 = a.y;
        const x2 = b.x + b.w / 2;
        const y2 = b.y;
        const cy = Math.min(y1, y2) - arcH;
        path = `M ${x1} ${y1} C ${x1} ${cy}, ${x2} ${cy}, ${x2} ${y2}`;
        lx = (x1 + x2) / 2;
        ly = cy + 16;
      } else {
        const down = b.y > a.y;
        const x1 = a.x + a.w / 2;
        const y1 = down ? a.y + a.h : a.y;
        const x2 = b.x + b.w / 2;
        const y2 = down ? b.y : b.y + b.h;
        const dy = Math.max(30, Math.abs(y2 - y1) * 0.45);
        path = `M ${x1} ${y1} C ${x1} ${y1 + (down ? dy : -dy)}, ${x2} ${y2 - (down ? dy : -dy)}, ${x2} ${y2}`;
        lx = (x1 + x2) / 2;
        ly = (y1 + y2) / 2;
      }
      return {
        ...t,
        path,
        lx,
        ly,
        displayLabel: t.label || "",
        emphasis: t.variant === "emphasis",
        warn: t.variant === "security" || t.role === "error",
        dashed: t.variant === "dashed" || t.variant === "security" || t.role === "error",
      };
    }).filter(Boolean);

    return { width: totalW, height: totalH, zones: [], nodes, edges };
  }

  function computeLayout(spec, collapsedSet) {
    switch (spec.diagram_type) {
      case "dataflow":
        return layoutDataflow(spec);
      case "architecture":
        return layoutArchitecture(spec);
      case "erd":
        return layoutErd(spec);
      case "tree":
        return layoutTree(spec, collapsedSet);
      case "workflow":
        return layoutWorkflow(spec);
      case "timeline":
        return layoutTimeline(spec);
      case "lifecycle":
        return layoutLifecycle(spec);
      default:
        return layoutDataflow(spec);
    }
  }

  /* ----------------------------------------------------------------------
     Export helpers (inline CSS vars so downloaded SVG/PNG match active theme)
     ---------------------------------------------------------------------- */
  const EXPORT_VARS = [
    "--diag-bg", "--diag-dot", "--diag-zone-bg", "--diag-zone-border",
    "--diag-node-bg", "--diag-node-border", "--diag-edge", "--diag-edge-emphasis",
    "--diag-edge-warn", "--diag-label-bg", "--text-primary", "--text-secondary",
    "--text-muted", "--accent-primary", "--font-body", "--font-mono",
    "--diag-c-external", "--diag-c-backend", "--diag-c-database",
    "--diag-c-security", "--diag-c-frontend", "--diag-c-cloud",
    "--diag-c-start", "--diag-c-waiting", "--diag-c-active",
    "--diag-c-decision", "--diag-c-neutral", "--diag-c-end",
  ];

  function resolveThemeVars(forcedTheme) {
    const activeTheme = document.documentElement.getAttribute("data-theme") === "dark" ? "dark" : "light";
    const target = forcedTheme === "light" || forcedTheme === "dark" ? forcedTheme : activeTheme;
    let sourceEl = document.documentElement;
    let probe = null;
    if (target !== activeTheme) {
      probe = document.createElement("div");
      probe.setAttribute("data-theme", target);
      probe.style.cssText = "position:fixed;width:0;height:0;overflow:hidden;pointer-events:none;visibility:hidden;";
      document.body.appendChild(probe);
      sourceEl = probe;
    }
    const cs = window.getComputedStyle(sourceEl);
    const map = {};
    EXPORT_VARS.forEach((v) => {
      map[v] = cs.getPropertyValue(v).trim();
    });
    if (probe) probe.remove();
    return { theme: target, map };
  }

  function serializeThemedSvg(svgEl, layout, forcedTheme) {
    const clone = svgEl.cloneNode(true);
    clone.setAttribute("xmlns", SVG_NS);
    clone.setAttribute("viewBox", `0 0 ${layout.width} ${layout.height}`);
    clone.setAttribute("width", String(layout.width));
    clone.setAttribute("height", String(layout.height));

    const { map } = resolveThemeVars(forcedTheme);
    const varDefs = Object.entries(map).map(([k, v]) => `${k}:${v}`).join(";");
    clone.setAttribute("style", `${varDefs};background:${map["--diag-bg"] || "#ffffff"};`);

    const vp = clone.querySelector(".diag-viewport-g");
    if (vp) vp.setAttribute("transform", "translate(0,0) scale(1)");

    // Standalone styles for exported SVG
    const style = document.createElementNS(SVG_NS, "style");
    style.textContent = `
      text { font-family: "IBM Plex Sans", system-ui, sans-serif; }
      .diag-mono { font-family: "IBM Plex Mono", ui-monospace, monospace; }
      .diag-zone-rect { fill: var(--diag-zone-bg); stroke: var(--diag-zone-border); stroke-width: 1; }
      .diag-zone-rect--boundary { stroke-dasharray: 6 4; }
      .diag-zone-rect--phase { fill: var(--diag-zone-bg); stroke: var(--accent-primary); stroke-width: 1; }
      .diag-zone-label { fill: var(--text-muted); font-size: 11px; font-weight: 600; letter-spacing: 0.04em; text-transform: uppercase; }
      .diag-node-rect { fill: var(--diag-node-bg); stroke: var(--diag-node-border); stroke-width: 1.4; }
      .diag-node-title { fill: var(--text-primary); font-size: 13px; font-weight: 600; }
      .diag-node-title--sm { font-size: 11.2px; }
      .diag-node-sub { fill: var(--text-secondary); font-size: 11px; }
      .diag-node-sub--sm { font-size: 9.8px; }
      .diag-node-tag { fill: var(--text-muted); font-size: 10px; font-family: "IBM Plex Mono", monospace; }
      .diag-erd-head { fill: var(--diag-zone-bg); }
      .diag-erd-sep { stroke: var(--diag-node-border); stroke-width: 1; }
      .diag-erd-attr { fill: var(--text-secondary); font-size: 10.2px; font-family: "IBM Plex Mono", monospace; }
      .diag-erd-type { fill: var(--text-muted); font-size: 9.2px; font-family: "IBM Plex Mono", monospace; }
      .diag-edge-path { fill: none; stroke: var(--diag-edge); stroke-width: 1.6; }
      .diag-edge-path--emphasis { stroke: var(--diag-edge-emphasis); stroke-width: 2.1; }
      .diag-edge-path--dashed { stroke-dasharray: 6 4; }
      .diag-edge-path--warn { stroke: var(--diag-edge-warn); stroke-width: 1.8; stroke-dasharray: 5 4; }
      .diag-edge-label-bg { fill: var(--diag-label-bg); stroke: var(--diag-zone-border); stroke-width: 1; }
      .diag-edge-label { fill: var(--text-secondary); font-size: 10px; font-family: "IBM Plex Mono", monospace; }
    `;
    clone.insertBefore(style, clone.firstChild);

    return { xml: new XMLSerializer().serializeToString(clone), bg: map["--diag-bg"] || "#ffffff" };
  }

  function renderRasterBlob(svgEl, layout, mimeType, quality) {
    return new Promise((resolve, reject) => {
      const { xml, bg } = serializeThemedSvg(svgEl, layout);
      const blob = new Blob([xml], { type: "image/svg+xml;charset=utf-8" });
      const url = URL.createObjectURL(blob);
      const img = new Image();
      img.onload = () => {
        const scale = 2;
        const canvas = document.createElement("canvas");
        canvas.width = Math.round(layout.width * scale);
        canvas.height = Math.round(layout.height * scale);
        const ctx = canvas.getContext("2d");
        ctx.fillStyle = bg;
        ctx.fillRect(0, 0, canvas.width, canvas.height);
        ctx.scale(scale, scale);
        ctx.drawImage(img, 0, 0);
        URL.revokeObjectURL(url);
        canvas.toBlob(
          (out) => (out ? resolve(out) : reject(new Error("Falha ao renderizar imagem."))),
          mimeType,
          quality
        );
      };
      img.onerror = () => {
        URL.revokeObjectURL(url);
        reject(new Error("Falha ao carregar SVG para exportação."));
      };
      img.src = url;
    });
  }

  function makeExportIcon(kind) {
    const icon = el("svg", {
      class: "icon-svg diag-export-item-icon",
      viewBox: "0 0 24 24",
      fill: "none",
      stroke: "currentColor",
      "stroke-width": "1.8",
      "stroke-linecap": "round",
      "stroke-linejoin": "round",
      "aria-hidden": "true",
    });
    if (kind === "copy") {
      el("rect", { x: 9, y: 9, width: 11, height: 11, rx: 2 }, icon);
      el("path", { d: "M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1" }, icon);
    } else if (kind === "image") {
      el("path", { d: "M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" }, icon);
      el("path", { d: "M14 2v6h6M8 15l2-2 3 3 2-2 1 1" }, icon);
    } else {
      el("path", { d: "M12 2 4 6.5v11L12 22l8-4.5v-11z" }, icon);
      el("path", { d: "M4 6.5 12 11l8-4.5M12 11v11" }, icon);
    }
    return icon;
  }

  function downloadBlob(blob, filename) {
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    a.remove();
    window.setTimeout(() => URL.revokeObjectURL(url), 1000);
  }

  /* ----------------------------------------------------------------------
     Mount & Interactive Controller
     ---------------------------------------------------------------------- */
  function mountDiagram(mountEl, key) {
    const spec = window.EWS_DIAGRAMS && window.EWS_DIAGRAMS[key];
    if (!spec) {
      mountEl.textContent = `Diagrama "${key}" não encontrado.`;
      return;
    }

    mountEl.innerHTML = "";
    const heightPx = Number(mountEl.getAttribute("data-height")) || (spec.diagram_type === "tree" ? 680 : 540);
    const prefersReduced =
      window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

    const state = {
      tx: 0,
      ty: 0,
      scale: 1,
      animated: !prefersReduced,
      selectedId: null,
      routeMode: false,
      routeStart: null,
      routePathIds: new Set(),
      routeEdgeIds: new Set(),
      lensValue: null,
      lensOpen: false,
      finderOpen: false,
      radarOpen: false,
      collapsed: new Set(),
      layout: null,
    };

    const stage = h("div", { class: "diagram-stage", tabindex: "0", "data-diagram-stage": key });

    // Header
    const typeLabel = spec.diagram_type.toUpperCase();
    const btnAnim = h("button", {
      class: "btn btn-sm",
      type: "button",
      "aria-pressed": String(state.animated),
      title: "Alternar animação de fluxo",
      text: state.animated ? "Animado" : "Estático",
    });
    const btnRoute = h("button", {
      class: "btn btn-sm",
      type: "button",
      "aria-pressed": "false",
      title: "Traçar rota entre dois nós (R)",
      text: "Rota",
    });
    const btnLens = h("button", {
      class: "btn btn-sm",
      type: "button",
      "aria-pressed": "false",
      title: "Filtrar por tipo semântico (L)",
      text: "Lente",
    });
    const btnFind = h("button", {
      class: "btn btn-sm",
      type: "button",
      "aria-pressed": "false",
      title: "Buscar nó (/)",
      text: "Buscar",
    });
    const btnRadar = h("button", {
      class: "btn btn-sm",
      type: "button",
      "aria-pressed": "false",
      title: "Mostrar minimapa (M)",
      text: "Radar",
    });
    const menuId = `diag-export-menu-${key}-${Math.random().toString(36).slice(2, 6)}`;
    const btnExportLabel = h("span", { text: "Exportar" });
    const chevronSvg = el("svg", {
      class: "icon-svg diag-export-chevron",
      viewBox: "0 0 24 24",
      fill: "none",
      stroke: "currentColor",
      "stroke-width": "2",
      "stroke-linecap": "round",
      "stroke-linejoin": "round",
      "aria-hidden": "true",
    });
    el("path", { d: "m6 9 6 6 6-6" }, chevronSvg);

    const btnExport = h("button", {
      class: "btn btn-sm diag-export-btn",
      type: "button",
      "aria-haspopup": "menu",
      "aria-expanded": "false",
      "aria-controls": menuId,
      title: "Exportar diagrama (E)",
    }, [btnExportLabel, chevronSvg]);

    const exportMenu = h("div", {
      id: menuId,
      class: "diag-export-menu",
      role: "menu",
      "aria-label": "Opções de exportação",
      hidden: true,
    });

    function flashExportStatus(msg) {
      btnExportLabel.textContent = msg;
      window.setTimeout(() => {
        btnExportLabel.textContent = "Exportar";
      }, 1700);
    }

    function setExportOpen(open) {
      exportMenu.hidden = !open;
      btnExport.setAttribute("aria-expanded", String(open));
    }

    function buildExportItem(iconKind, titleTxt, descTxt, onRun) {
      return h("button", {
        class: "diag-export-item",
        type: "button",
        role: "menuitem",
        onClick: async () => {
          setExportOpen(false);
          try {
            await onRun();
          } catch (_) {
            flashExportStatus("Falhou");
          }
        },
      }, [
        makeExportIcon(iconKind),
        h("span", { class: "diag-export-item-title", text: titleTxt }),
        h("span", { class: "diag-export-item-desc", text: descTxt }),
      ]);
    }

    exportMenu.appendChild(h("div", { class: "diag-export-head" }, [
      h("div", {}, [
        h("strong", { text: "Exportar diagrama" }),
        h("div", { class: "diag-export-subtitle", text: "Formatos prontos para compartilhar" }),
      ]),
      h("span", { class: "kbd", text: "E", "aria-hidden": "true" }),
    ]));

    exportMenu.appendChild(h("div", { class: "diag-export-group", role: "group", "aria-label": "Compartilhar" }, [
      h("div", { class: "diag-export-group-label", text: "Compartilhar" }),
      buildExportItem("copy", "Copiar", "PNG para a área de transferência", async () => {
        const pngBlob = await renderRasterBlob(svg, state.layout, "image/png");
        if (navigator.clipboard && window.ClipboardItem) {
          await navigator.clipboard.write([new window.ClipboardItem({ "image/png": pngBlob })]);
          flashExportStatus("Copiado");
        } else {
          downloadBlob(pngBlob, `ews-pearls-${key}.png`);
          flashExportStatus("Baixado");
        }
      }),
    ]));

    exportMenu.appendChild(h("div", { class: "diag-export-group", role: "group", "aria-label": "Imagem" }, [
      h("div", { class: "diag-export-group-label", text: "Imagem" }),
      buildExportItem("image", "PNG", "Imagem sem perdas · 2×", async () => {
        const blob = await renderRasterBlob(svg, state.layout, "image/png");
        downloadBlob(blob, `ews-pearls-${key}.png`);
      }),
      buildExportItem("image", "JPEG", "Imagem compacta · 2×", async () => {
        const blob = await renderRasterBlob(svg, state.layout, "image/jpeg", 0.92);
        downloadBlob(blob, `ews-pearls-${key}.jpg`);
      }),
      buildExportItem("image", "WebP", "Imagem moderna · 2×", async () => {
        const blob = await renderRasterBlob(svg, state.layout, "image/webp", 0.92);
        downloadBlob(blob, `ews-pearls-${key}.webp`);
      }),
    ]));

    exportMenu.appendChild(h("div", { class: "diag-export-group", role: "group", "aria-label": "Vetores" }, [
      h("div", { class: "diag-export-group-label", text: "Vetores" }),
      buildExportItem("vector", "SVG · Automático", "Segue o tema atual", () => {
        const { xml } = serializeThemedSvg(svg, state.layout);
        downloadBlob(new Blob([xml], { type: "image/svg+xml;charset=utf-8" }), `ews-pearls-${key}.svg`);
      }),
      buildExportItem("vector", "SVG · Claro", "Sempre claro", () => {
        const { xml } = serializeThemedSvg(svg, state.layout, "light");
        downloadBlob(new Blob([xml], { type: "image/svg+xml;charset=utf-8" }), `ews-pearls-${key}-claro.svg`);
      }),
      buildExportItem("vector", "SVG · Escuro", "Sempre escuro", () => {
        const { xml } = serializeThemedSvg(svg, state.layout, "dark");
        downloadBlob(new Blob([xml], { type: "image/svg+xml;charset=utf-8" }), `ews-pearls-${key}-escuro.svg`);
      }),
    ]));

    const exportWrap = h("div", { class: "diag-export-wrap" }, [btnExport, exportMenu]);
    const btnFull = h("button", {
      class: "icon-btn diag-fullscreen-btn",
      type: "button",
      "aria-pressed": "false",
      "aria-label": "Expandir em tela cheia",
      title: "Tela cheia",
    });
    const iconExpand = el("svg", {
      class: "icon-svg diag-icon-expand",
      viewBox: "0 0 24 24",
      fill: "none",
      stroke: "currentColor",
      "stroke-width": "2",
      "stroke-linecap": "round",
      "stroke-linejoin": "round",
      "aria-hidden": "true",
    });
    el("path", { d: "M8 3H5a2 2 0 0 0-2 2v3m18 0V5a2 2 0 0 0-2-2h-3M3 16v3a2 2 0 0 0 2 2h3m8 0h3a2 2 0 0 0 2-2v-3" }, iconExpand);
    const iconClose = el("svg", {
      class: "icon-svg diag-icon-close",
      viewBox: "0 0 24 24",
      fill: "none",
      stroke: "currentColor",
      "stroke-width": "2",
      "stroke-linecap": "round",
      "stroke-linejoin": "round",
      "aria-hidden": "true",
    });
    el("path", { d: "M18 6 6 18M6 6l12 12" }, iconClose);
    btnFull.appendChild(iconExpand);
    btnFull.appendChild(iconClose);

    const header = h("div", { class: "diagram-stage-header" }, [
      h("div", { class: "diagram-stage-top" }, [
        h("div", { class: "diagram-stage-meta" }, [
          h("span", { class: "diagram-type-pill", text: typeLabel }),
          h("span", { class: "diagram-stage-title", text: spec.meta?.title || key }),
        ]),
        btnFull,
      ]),
      h("div", { class: "diagram-stage-actions diag-toolbar-wrap" }, [
        btnAnim,
        btnFind,
        btnRoute,
        btnLens,
        btnRadar,
        exportWrap,
      ]),
    ]);

    // Contextual sub-bars (Finder / Lens / Route)
    const finderInput = h("input", {
      class: "filter-input",
      type: "search",
      placeholder: "Digite nome, sublabel, tag ou ID do nó...",
      "aria-label": "Buscar nó neste diagrama",
    });
    const finderResults = h("div", { class: "diag-finder-results" });
    const finderBar = h("div", { class: "diag-subbar", hidden: true }, [finderInput, finderResults]);

    const lensBar = h("div", { class: "diag-subbar diag-lens-bar", hidden: true });

    const routeStatus = h("span", { text: "Clique no nó de origem para traçar a rota direcionada." });
    const routeClearBtn = h("button", { class: "btn btn-sm", type: "button", text: "Limpar rota" });
    const routeBar = h("div", { class: "diag-subbar diag-route-bar", hidden: true }, [
      routeStatus,
      routeClearBtn,
    ]);

    // Canvas Viewport
    const viewport = h("div", {
      class: "diagram-viewport diag-canvas-wrap",
      style: `height: ${heightPx}px;`,
    });

    const svg = el("svg", {
      class: "diag-svg",
      role: "img",
      "aria-label": spec.meta?.title || `Diagrama ${key}`,
    });

    // Defs (markers + dot pattern)
    const defs = el("defs", {}, svg);
    const markerId = `arrow-${key}-${Math.random().toString(36).slice(2, 7)}`;
    const markerEmphId = `${markerId}-emph`;
    const markerWarnId = `${markerId}-warn`;

    [
      [markerId, "var(--diag-edge)"],
      [markerEmphId, "var(--diag-edge-emphasis)"],
      [markerWarnId, "var(--diag-edge-warn)"],
    ].forEach(([id, color]) => {
      const m = el("marker", {
        id,
        viewBox: "0 0 10 10",
        refX: "9",
        refY: "5",
        markerWidth: "6.5",
        markerHeight: "6.5",
        orient: "auto-start-reverse",
      }, defs);
      el("path", { d: "M 0 1.2 L 9.2 5 L 0 8.8 z", fill: color }, m);
    });

    const vpG = el("g", { class: "diag-viewport-g" }, svg);
    const zonesG = el("g", { class: "diag-layer-zones" }, vpG);
    const edgesG = el("g", { class: "diag-layer-edges" }, vpG);
    const nodesG = el("g", { class: "diag-layer-nodes" }, vpG);

    // Zoom Controls Overlay
    const zoomLabel = h("span", { class: "diag-zoom-val", text: "100%" });
    const btnZoomOut = h("button", { class: "diag-ctrl-btn", type: "button", title: "Afastar (−)", text: "−" });
    const btnZoomFit = h("button", { class: "diag-ctrl-btn", type: "button", title: "Ajustar à tela (0)", text: "Ajustar" });
    const btnZoomIn = h("button", { class: "diag-ctrl-btn", type: "button", title: "Aproximar (+)", text: "+" });
    const zoomBar = h("div", { class: "diag-zoom-bar" }, [btnZoomOut, zoomLabel, btnZoomIn, btnZoomFit]);

    // Radar minimap overlay
    const radarWrap = h("div", { class: "diag-radar", hidden: true });
    const radarSvg = el("svg", { class: "diag-radar-svg" });
    radarWrap.appendChild(radarSvg);

    // Inspector Drawer
    const inspector = h("div", { class: "diag-inspector", hidden: true, role: "region", "aria-label": "Detalhes do elemento selecionado" });

    viewport.appendChild(svg);
    viewport.appendChild(zoomBar);
    viewport.appendChild(radarWrap);
    viewport.appendChild(inspector);

    const hint = h("div", { class: "diagram-stage-hint" }, [
      h("span", { text: "Arraste para mover · Roda para zoom · Clique para inspecionar · Atalhos: / buscar · R rota · L lente · M radar · E exportar · 0 ajustar" }),
      h("span", { text: spec.diagram_type === "tree" ? "Clique em um pilar para expandir ou recolher" : "Tema claro/escuro sincronizado" }),
    ]);

    stage.appendChild(header);
    stage.appendChild(finderBar);
    stage.appendChild(lensBar);
    stage.appendChild(routeBar);
    stage.appendChild(viewport);
    stage.appendChild(hint);

    // Legend strip from meta.legend.entries
    const legendEntries = spec.meta?.legend?.entries;
    if (legendEntries && typeof legendEntries === "object") {
      const legendBar = h("div", { class: "diag-legend-bar" });
      Object.entries(legendEntries).forEach(([tKey, info]) => {
        const labelTxt = typeof info === "string" ? info : info?.label || tKey;
        legendBar.appendChild(h("span", { class: "diag-legend-item" }, [
          h("span", { class: `diag-legend-dot diag-type-${nodeColorClass(tKey)}` }),
          h("span", { text: labelTxt }),
        ]));
      });
      stage.appendChild(legendBar);
    }

    // Synthesis summary cards from base spec.cards
    if (Array.isArray(spec.cards) && spec.cards.length) {
      const cardsGrid = h("div", { class: "diag-summary-cards" });
      spec.cards.forEach((card) => {
        const ul = h("ul", { class: "diag-summary-list" });
        (card.items || []).forEach((itemTxt) => ul.appendChild(h("li", { text: itemTxt })));
        cardsGrid.appendChild(h("div", { class: "diag-summary-card" }, [
          h("div", { class: "diag-summary-head" }, [
            h("span", { class: `diag-summary-dot diag-dot-${card.dot || "emerald"}` }),
            h("strong", { text: card.title || "" }),
          ]),
          ul,
        ]));
      });
      stage.appendChild(cardsGrid);
    }

    mountEl.appendChild(stage);

    function applyTransform() {
      vpG.setAttribute("transform", `translate(${state.tx.toFixed(1)}, ${state.ty.toFixed(1)}) scale(${state.scale.toFixed(3)})`);
      zoomLabel.textContent = `${Math.round(state.scale * 100)}%`;
      updateRadarViewport();
    }

    function fitToViewport() {
      if (!state.layout) return;
      const rect = viewport.getBoundingClientRect();
      const vw = Math.max(320, rect.width - 24);
      const vh = Math.max(240, rect.height - 24);
      const sx = vw / state.layout.width;
      const sy = vh / state.layout.height;
      state.scale = clamp(Math.min(sx, sy, 1.08), 0.35, 1.25);
      state.tx = (rect.width - state.layout.width * state.scale) / 2;
      state.ty = (rect.height - state.layout.height * state.scale) / 2;
      applyTransform();
    }

    function centerOnNode(node) {
      const rect = viewport.getBoundingClientRect();
      state.scale = clamp(Math.max(state.scale, 0.85), 0.5, 1.5);
      state.tx = rect.width / 2 - (node.x + node.w / 2) * state.scale;
      state.ty = rect.height / 2 - (node.y + node.h / 2) * state.scale;
      applyTransform();
    }

    function updateRadarViewport() {
      if (!state.radarOpen || !state.layout) return;
      const vpRectEl = radarSvg.querySelector(".diag-radar-vp");
      if (!vpRectEl) return;
      const rect = viewport.getBoundingClientRect();
      const rx = -state.tx / state.scale;
      const ry = -state.ty / state.scale;
      const rw = rect.width / state.scale;
      const rh = rect.height / state.scale;
      vpRectEl.setAttribute("x", String(rx));
      vpRectEl.setAttribute("y", String(ry));
      vpRectEl.setAttribute("width", String(rw));
      vpRectEl.setAttribute("height", String(rh));
    }

    function renderRadar() {
      if (!state.layout) return;
      radarSvg.innerHTML = "";
      radarSvg.setAttribute("viewBox", `0 0 ${state.layout.width} ${state.layout.height}`);
      state.layout.nodes.forEach((n) => {
        el("rect", {
          x: n.x,
          y: n.y,
          width: n.w,
          height: n.h,
          rx: 6,
          class: `diag-radar-node diag-type-${nodeColorClass(n.type)}`,
        }, radarSvg);
      });
      el("rect", { class: "diag-radar-vp", x: 0, y: 0, width: state.layout.width, height: state.layout.height }, radarSvg);
      updateRadarViewport();
    }

    function computeAdjacency() {
      const outMap = new Map();
      const inMap = new Map();
      const edgeById = new Map();
      (state.layout?.edges || []).forEach((e) => {
        if (e.isConnectorOnly) return;
        edgeById.set(e.id, e);
        if (!outMap.has(e.from)) outMap.set(e.from, []);
        if (!inMap.has(e.to)) inMap.set(e.to, []);
        outMap.get(e.from).push(e);
        inMap.get(e.to).push(e);
      });
      return { outMap, inMap, edgeById };
    }

    function findRoute(fromId, toId) {
      const { outMap } = computeAdjacency();
      const queue = [[fromId, []]];
      const visited = new Set([fromId]);
      while (queue.length) {
        const [cur, pathEdges] = queue.shift();
        if (cur === toId) {
          const nodeIds = new Set([fromId]);
          const edgeIds = new Set();
          pathEdges.forEach((e) => {
            nodeIds.add(e.from);
            nodeIds.add(e.to);
            edgeIds.add(e.id);
          });
          return { nodeIds, edgeIds, steps: pathEdges };
        }
        (outMap.get(cur) || []).forEach((e) => {
          if (!visited.has(e.to)) {
            visited.add(e.to);
            queue.push([e.to, [...pathEdges, e]]);
          }
        });
      }
      return null;
    }

    function updateHighlighting() {
      const activeId = state.selectedId;
      const lens = state.lensValue;
      const hasRoute = state.routePathIds.size > 0;
      const { outMap, inMap } = computeAdjacency();

      const connectedNodes = new Set();
      const connectedEdges = new Set();
      if (activeId) {
        connectedNodes.add(activeId);
        (outMap.get(activeId) || []).forEach((e) => { connectedNodes.add(e.to); connectedEdges.add(e.id); });
        (inMap.get(activeId) || []).forEach((e) => { connectedNodes.add(e.from); connectedEdges.add(e.id); });
      }

      nodesG.querySelectorAll(".diag-node").forEach((g) => {
        const id = g.getAttribute("data-id");
        const sem = g.getAttribute("data-semantic");
        let dimmed = false;
        let selected = id === activeId || state.routePathIds.has(id) || id === state.routeStart;
        if (hasRoute) dimmed = !state.routePathIds.has(id);
        else if (activeId) dimmed = !connectedNodes.has(id);
        else if (lens) dimmed = sem !== lens;

        g.classList.toggle("is-dimmed", dimmed);
        g.classList.toggle("is-selected", selected);
      });

      edgesG.querySelectorAll(".diag-edge").forEach((g) => {
        const id = g.getAttribute("data-id");
        let dimmed = false;
        let active = false;
        if (hasRoute) {
          active = state.routeEdgeIds.has(id);
          dimmed = !active;
        } else if (activeId) {
          active = connectedEdges.has(id);
          dimmed = !active;
        } else if (lens) {
          dimmed = true;
        }
        g.classList.toggle("is-dimmed", dimmed);
        g.classList.toggle("is-route-active", active);
      });
    }

    function openInspector(item, kind) {
      inspector.innerHTML = "";
      inspector.hidden = false;

      const closeBtn = h("button", {
        class: "diag-insp-close",
        type: "button",
        "aria-label": "Fechar inspetor",
        text: "×",
        onClick: () => {
          state.selectedId = null;
          inspector.hidden = true;
          updateHighlighting();
        },
      });

      const badge = h("span", {
        class: `diag-insp-badge diag-type-${nodeColorClass(item.type || "backend")}`,
        text: TYPE_LABELS[item.type] || item.type || kind,
      });

      inspector.appendChild(h("div", { class: "diag-insp-head" }, [badge, closeBtn]));
      inspector.appendChild(h("h4", { class: "diag-insp-title", text: item.label || item.title || item.id }));

      if (item.sublabel || item.tag) {
        const metaTxt = [item.sublabel, item.tag].filter(Boolean).join(" · ");
        inspector.appendChild(h("div", { class: "diag-insp-sub", text: metaTxt }));
      }

      if (item.detail) {
        inspector.appendChild(h("p", { class: "diag-insp-body", text: item.detail }));
      }
      if (item.explanation && item.explanation !== item.detail) {
        inspector.appendChild(h("p", { class: "diag-insp-body diag-insp-expl", text: item.explanation }));
      }

      // Direct overview navigation link
      if (item.href) {
        inspector.appendChild(h("a", {
          class: "btn btn-primary btn-sm",
          href: resolveDocHref(item.href),
          style: "margin-top: 8px; width: 100%;",
          text: "Abrir página na documentação →",
        }));
      }

      // Collapsible toggle button for tree pillars
      if (item.collapsible) {
        inspector.appendChild(h("button", {
          class: "btn btn-sm",
          type: "button",
          style: "margin-top: 8px; width: 100%;",
          text: item.isCollapsed ? `Expandir ${item.childCount} indicadores` : `Recolher ${item.childCount} indicadores`,
          onClick: () => {
            if (state.collapsed.has(item.id)) state.collapsed.delete(item.id);
            else state.collapsed.add(item.id);
            renderAll(false);
            const refreshed = state.layout.nodes.find((n) => n.id === item.id);
            if (refreshed) openInspector(refreshed, "node");
          },
        }));
      }

      // ERD attributes list
      if (Array.isArray(item.attributes) && item.attributes.length) {
        const ul = h("ul", { class: "diag-insp-list" });
        item.attributes.forEach((a) => {
          const rawKey = (a.key || "").toLowerCase();
          const role = rawKey === "pk" ? "PK" : rawKey === "uk" ? "UK" : rawKey === "fk" ? "FK" : a.pk ? "PK" : a.fk ? "FK" : "";
          ul.appendChild(h("li", {}, [
            role ? h("span", { class: `badge${role === "PK" ? " badge--regular" : ""}`, text: role, style: "margin-right:6px;" }) : null,
            h("code", { text: a.name || a.label || "" }),
            a.type ? h("span", { text: ` (${a.type})`, style: "color:var(--text-muted);" }) : null,
          ]));
        });
        inspector.appendChild(h("div", { class: "diag-insp-sec-label", text: "Campos / Chaves" }));
        inspector.appendChild(ul);
      }

      // Edge condition / cardinality / payload
      if (item.cardLabel) {
        inspector.appendChild(h("div", { class: "diag-insp-sec-label", text: "Cardinalidade" }));
        inspector.appendChild(h("code", { text: item.cardLabel }));
      }
      if (item.condition) {
        inspector.appendChild(h("div", { class: "diag-insp-sec-label", text: "Condição" }));
        inspector.appendChild(h("code", { text: String(item.condition), style: "display:block;word-break:break-word;" }));
      }
      if (item.payload) {
        inspector.appendChild(h("div", { class: "diag-insp-sec-label", text: "Payload" }));
        if (typeof item.payload === "string") {
          inspector.appendChild(h("code", { text: item.payload, style: "display:block;word-break:break-word;" }));
        } else if (Array.isArray(item.payload)) {
          const pul = h("ul", { class: "diag-insp-list" });
          item.payload.forEach((pv) => pul.appendChild(h("li", { text: String(pv) })));
          inspector.appendChild(pul);
        } else if (typeof item.payload === "object") {
          const pul = h("ul", { class: "diag-insp-list" });
          Object.entries(item.payload).forEach(([pk, pv]) => {
            const valStr = pv !== null && typeof pv === "object" ? JSON.stringify(pv) : String(pv);
            pul.appendChild(h("li", {}, [h("code", { text: pk }), h("span", { text: `: ${valStr}`, style: "color:var(--text-secondary);" })]));
          });
          inspector.appendChild(pul);
        }
      }

      // Upstream / Downstream connections
      if (kind === "node") {
        const { outMap, inMap } = computeAdjacency();
        const nodeMap = new Map(state.layout.nodes.map((n) => [n.id, n]));
        const ins = inMap.get(item.id) || [];
        const outs = outMap.get(item.id) || [];

        if (ins.length) {
          inspector.appendChild(h("div", { class: "diag-insp-sec-label", text: `Entradas (${ins.length})` }));
          const row = h("div", { class: "diag-insp-chips" });
          ins.forEach((e) => {
            const src = nodeMap.get(e.from);
            if (!src) return;
            row.appendChild(h("button", {
              class: "diag-chip",
              type: "button",
              text: `← ${src.label}`,
              onClick: () => selectNode(src),
            }));
          });
          inspector.appendChild(row);
        }

        if (outs.length) {
          inspector.appendChild(h("div", { class: "diag-insp-sec-label", text: `Saídas (${outs.length})` }));
          const row = h("div", { class: "diag-insp-chips" });
          outs.forEach((e) => {
            const dst = nodeMap.get(e.to);
            if (!dst) return;
            row.appendChild(h("button", {
              class: "diag-chip",
              type: "button",
              text: `${dst.label} →`,
              onClick: () => selectNode(dst),
            }));
          });
          inspector.appendChild(row);
        }
      }

      // GitHub source citations (supports both sources and edge citations)
      const allSources = [
        ...(Array.isArray(item.sources) ? item.sources : []),
        ...(Array.isArray(item.citations) ? item.citations : []),
      ].filter((s) => s && s.path);
      if (allSources.length) {
        inspector.appendChild(h("div", { class: "diag-insp-sec-label", text: "Código-fonte verificado" }));
        const ul = h("ul", { class: "diag-insp-sources" });
        allSources.forEach((s) => {
          const path = s.path || "";
          const range = s.lines ? `#L${String(s.lines).replace(":", "-L")}` : "";
          const label = s.lines ? `${path}:${s.lines}` : path;
          ul.appendChild(h("li", {}, [
            h("a", {
              href: `${REPO_BLOB}${path}${range}`,
              target: "_blank",
              rel: "noopener",
              text: label,
            }),
          ]));
        });
        inspector.appendChild(ul);
      }
    }

    function selectNode(node) {
      if (state.routeMode) {
        if (!state.routeStart) {
          state.routeStart = node.id;
          routeStatus.textContent = `Origem: "${node.label}". Agora clique no nó de destino.`;
          updateHighlighting();
        } else if (state.routeStart === node.id) {
          state.routeStart = null;
          state.routePathIds.clear();
          state.routeEdgeIds.clear();
          routeStatus.textContent = "Clique no nó de origem para traçar a rota direcionada.";
          updateHighlighting();
        } else {
          const found = findRoute(state.routeStart, node.id);
          const startNode = state.layout.nodes.find((n) => n.id === state.routeStart);
          if (found) {
            state.routePathIds = found.nodeIds;
            state.routeEdgeIds = found.edgeIds;
            const names = [startNode?.label || state.routeStart, ...found.steps.map((e) => state.layout.nodes.find((n) => n.id === e.to)?.label || e.to)];
            routeStatus.textContent = `Rota (${found.steps.length} etapas): ${names.join(" → ")}`;
          } else {
            state.routePathIds.clear();
            state.routeEdgeIds.clear();
            routeStatus.textContent = `Sem rota direcionada de "${startNode?.label || state.routeStart}" até "${node.label}".`;
          }
          state.routeStart = null;
          updateHighlighting();
        }
        return;
      }

      state.selectedId = node.id;
      updateHighlighting();
      openInspector(node, "node");
      centerOnNode(node);
    }

    function buildLensPills() {
      lensBar.innerHTML = "";
      const counts = new Map();
      (state.layout?.nodes || []).forEach((n) => {
        const s = n.semantic || "backend";
        counts.set(s, (counts.get(s) || 0) + 1);
      });
      const allBtn = h("button", {
        class: `pill-btn${!state.lensValue ? " is-active" : ""}`,
        type: "button",
        text: `Todos (${state.layout.nodes.length})`,
        onClick: () => {
          state.lensValue = null;
          buildLensPills();
          updateHighlighting();
        },
      });
      lensBar.appendChild(allBtn);

      counts.forEach((cnt, val) => {
        const label = TYPE_LABELS[val] || val;
        const btn = h("button", {
          class: `pill-btn${state.lensValue === val ? " is-active" : ""}`,
          type: "button",
          text: `${label} (${cnt})`,
          onClick: () => {
            state.lensValue = state.lensValue === val ? null : val;
            buildLensPills();
            updateHighlighting();
          },
        });
        lensBar.appendChild(btn);
      });
    }

    function renderFinder() {
      const q = norm(finderInput.value.trim());
      finderResults.innerHTML = "";
      const matches = (state.layout?.nodes || []).filter((n) => {
        if (!q) return true;
        return norm(`${n.id} ${n.label} ${n.sublabel || ""} ${n.tag || ""}`).includes(q);
      }).slice(0, 8);
      if (!matches.length) {
        finderResults.appendChild(h("span", { style: "font-size:0.78rem;color:var(--text-muted);", text: "Nenhum nó encontrado." }));
        return;
      }
      matches.forEach((n) => {
        finderResults.appendChild(h("button", {
          class: "diag-chip",
          type: "button",
          text: n.label,
          onClick: () => {
            selectNode(n);
            if (!state.routeMode) {
              state.finderOpen = false;
              finderBar.hidden = true;
              btnFind.setAttribute("aria-pressed", "false");
            }
          },
        }));
      });
    }

    function renderAll(shouldFit) {
      const layout = computeLayout(spec, state.collapsed);
      state.layout = layout;
      zonesG.innerHTML = "";
      edgesG.innerHTML = "";
      nodesG.innerHTML = "";

      svg.classList.toggle("is-animated", state.animated);

      // Zones (stages, boundaries, swimlanes)
      layout.zones.forEach((z) => {
        const g = el("g", { class: `diag-zone diag-zone--${z.kind}` }, zonesG);
        el("rect", {
          x: z.x,
          y: z.y,
          width: z.w,
          height: z.h,
          rx: 12,
          class: `diag-zone-rect diag-zone-rect--${z.kind}`,
        }, g);
        if (z.kind === "lane") {
          el("line", {
            x1: z.x + z.laneLabelW,
            y1: z.y,
            x2: z.x + z.laneLabelW,
            y2: z.y + z.h,
            stroke: "var(--diag-zone-border)",
            "stroke-width": "1",
          }, g);
          const lines = wrapLines(z.label, 18, 3);
          const startY = z.y + z.h / 2 - ((lines.length - 1) * 14) / 2 + 4;
          lines.forEach((ln, i) => {
            const t = el("text", {
              x: z.x + z.laneLabelW / 2,
              y: startY + i * 14,
              "text-anchor": "middle",
              class: "diag-zone-label",
            }, g);
            t.textContent = ln;
          });
        } else {
          const t = el("text", {
            x: z.kind === "stage" || z.kind === "phase" ? z.x + z.w / 2 : z.x + 14,
            y: z.kind === "phase" ? z.y + 20 : z.y + 22,
            "text-anchor": z.kind === "stage" || z.kind === "phase" ? "middle" : "start",
            class: `diag-zone-label${z.kind === "phase" ? " diag-phase-label" : ""}`,
          }, g);
          t.textContent = trunc(z.label, 38);
          if (z.kind === "boundary") {
            const bgW = Math.min(z.w - 20, t.textContent.length * 6.9 + 14);
            const pill = el("rect", {
              x: z.x + 10,
              y: z.y + 8,
              width: bgW,
              height: 20,
              rx: 5,
              fill: "var(--diag-bg)",
              opacity: "0.94",
            });
            g.insertBefore(pill, t);
          }
        }
      });

      // Timeline top axis
      if (layout.axis) {
        const ag = el("g", { class: "diag-axis" }, zonesG);
        el("line", {
          x1: layout.axis.x1,
          y1: layout.axis.y,
          x2: layout.axis.x2,
          y2: layout.axis.y,
          class: "diag-axis-line",
        }, ag);
        layout.axis.ticks.forEach((tk) => {
          el("circle", {
            cx: tk.x,
            cy: tk.y,
            r: 5.5,
            class: `diag-axis-dot diag-type-${nodeColorClass(tk.kind)}`,
          }, ag);
          const t = el("text", {
            x: tk.x,
            y: tk.y - 14,
            "text-anchor": "middle",
            class: "diag-axis-label",
          }, ag);
          t.textContent = tk.label;
        });
      }

      // Edges
      layout.edges.forEach((e) => {
        const g = el("g", {
          class: `diag-edge${e.emphasis ? " is-emphasis" : ""}${e.dashed ? " is-dashed" : ""}${e.warn ? " is-warn" : ""}`,
          "data-id": e.id,
        }, edgesG);

        const mk = e.isConnectorOnly
          ? null
          : e.warn
            ? `url(#${markerWarnId})`
            : e.emphasis
              ? `url(#${markerEmphId})`
              : `url(#${markerId})`;

        const pathEl = el("path", {
          d: e.path,
          class: `diag-edge-path${e.emphasis ? " diag-edge-path--emphasis" : ""}${e.dashed ? " diag-edge-path--dashed" : ""}${e.warn ? " diag-edge-path--warn" : ""}`,
          "marker-end": mk,
        }, g);

        if (state.animated && e.emphasis && !e.isConnectorOnly) {
          const dot = el("circle", { r: 3.1, class: "diag-flow-dot" }, g);
          const am = el("animateMotion", {
            dur: "3.2s",
            repeatCount: "indefinite",
            path: e.path,
          }, dot);
          if (prefersReduced) am.setAttribute("repeatCount", "1");
        }

        let labelBg = null;
        let labelTxtEl = null;
        if (e.displayLabel) {
          const labelTxt = trunc(e.displayLabel, 26);
          const w = Math.max(46, labelTxt.length * 6.3 + 14);
          labelBg = el("rect", {
            x: e.lx - w / 2,
            y: e.ly - 10,
            width: w,
            height: 19,
            rx: 5,
            class: "diag-edge-label-bg",
          }, g);
          labelTxtEl = el("text", {
            x: e.lx,
            y: e.ly + 3.2,
            "text-anchor": "middle",
            class: "diag-edge-label",
          }, g);
          labelTxtEl.textContent = labelTxt;
        }

        if (!e.isConnectorOnly && (e.detail || e.condition || e.payload || e.citations?.length || e.displayLabel)) {
          const openEdge = (ev) => {
            ev.stopPropagation();
            if (e.detail || e.condition || e.payload || e.citations?.length) {
              openInspector({ ...e, label: e.displayLabel || `${e.from} → ${e.to}`, type: e.warn ? "security" : "backend" }, "edge");
            }
          };
          const hit = el("path", {
            d: e.path,
            fill: "none",
            stroke: "transparent",
            "stroke-width": "14",
            style: "cursor: pointer;",
          }, g);
          hit.addEventListener("click", openEdge);
          if (labelBg) {
            labelBg.style.cursor = "pointer";
            labelBg.addEventListener("click", openEdge);
          }
          if (labelTxtEl) {
            labelTxtEl.style.cursor = "pointer";
            labelTxtEl.addEventListener("click", openEdge);
          }
        }
      });

      // Nodes
      layout.nodes.forEach((n) => {
        const cClass = nodeColorClass(n.type);
        const g = el("g", {
          class: `diag-node diag-type-${cClass}${n.emphasis ? " is-emphasis" : ""}`,
          "data-id": n.id,
          "data-semantic": n.semantic || cClass,
          tabindex: "0",
          role: "button",
          "aria-label": `${n.label}${n.sublabel ? " — " + n.sublabel : ""}`,
        }, nodesG);

        if (n.isErd) {
          el("rect", { x: n.x, y: n.y, width: n.w, height: n.h, rx: 10, class: "diag-node-rect" }, g);
          el("rect", { x: n.x, y: n.y, width: n.w, height: 46, rx: 10, class: "diag-erd-head" }, g);
          el("rect", { x: n.x, y: n.y + 34, width: n.w, height: 12, class: "diag-erd-head" }, g);
          el("rect", { x: n.x, y: n.y, width: n.w, height: 3.5, rx: 2, class: "diag-node-accent" }, g);
          el("line", { x1: n.x, y1: n.y + 46, x2: n.x + n.w, y2: n.y + 46, class: "diag-erd-sep" }, g);
          const tt = el("text", { x: n.x + 12, y: n.y + 22, class: "diag-node-title" }, g);
          tt.textContent = trunc(n.label, 28);
          const st = el("text", { x: n.x + 12, y: n.y + 37, class: "diag-node-tag" }, g);
          st.textContent = trunc(n.sublabel || n.tag || "", 34);
          (n.attributes || []).forEach((a, idx) => {
            const ry = n.y + 64 + idx * 22;
            const rawKey = (a.key || "").toLowerCase();
            const roleTxt = rawKey === "pk" ? "PK" : rawKey === "uk" ? "UK" : rawKey === "fk" ? "FK" : a.pk ? "PK" : a.fk ? "FK" : "";
            let textX = n.x + 12;
            if (roleTxt) {
              el("rect", {
                x: n.x + 10,
                y: ry - 10,
                width: 22,
                height: 13,
                rx: 3,
                class: roleTxt === "PK" ? "diag-erd-key-pk" : "diag-erd-key-uk",
              }, g);
              const kt = el("text", {
                x: n.x + 21,
                y: ry - 0.5,
                "text-anchor": "middle",
                class: roleTxt === "PK" ? "diag-erd-key-txt-pk" : "diag-erd-key-txt-uk",
              }, g);
              kt.textContent = roleTxt;
              textX = n.x + 37;
            }
            const at = el("text", { x: textX, y: ry, class: "diag-erd-attr" }, g);
            at.textContent = trunc(a.name || "", roleTxt ? 22 : 26);
            if (a.type) {
              const tp = el("text", { x: n.x + n.w - 10, y: ry, "text-anchor": "end", class: "diag-erd-type" }, g);
              tp.textContent = trunc(a.type, 13);
            }
          });
        } else if (n.isLeaf) {
          el("rect", { x: n.x, y: n.y, width: n.w, height: n.h, rx: 7, class: "diag-node-rect" }, g);
          el("rect", { x: n.x, y: n.y + 6, width: 3.5, height: n.h - 12, rx: 2, class: "diag-node-accent" }, g);
          const t = el("text", { x: n.x + 12, y: n.y + 16, class: "diag-node-title diag-node-title--sm" }, g);
          t.textContent = trunc(n.label, 28);
          const sub = el("text", { x: n.x + 12, y: n.y + 30, class: "diag-node-sub diag-node-sub--sm" }, g);
          sub.textContent = trunc(n.sublabel || "", 36);
        } else if (n.isTimelineEvent) {
          el("rect", { x: n.x, y: n.y, width: n.w, height: n.h, rx: 9, class: "diag-node-rect" }, g);
          el("rect", { x: n.x, y: n.y, width: n.w, height: 4, rx: 2, class: "diag-node-accent" }, g);
          const lines = wrapLines(n.label, 20, 2);
          lines.forEach((ln, i) => {
            const t = el("text", { x: n.x + 10, y: n.y + 26 + i * 15, class: "diag-node-title diag-node-title--sm" }, g);
            t.textContent = ln;
          });
          const tag = el("text", { x: n.x + 10, y: n.y + n.h - 10, class: "diag-node-tag" }, g);
          tag.textContent = n.sublabel || "";
        } else {
          el("rect", { x: n.x, y: n.y, width: n.w, height: n.h, rx: 10, class: "diag-node-rect" }, g);
          el("rect", { x: n.x, y: n.y + 10, width: 4, height: n.h - 20, rx: 2, class: "diag-node-accent" }, g);
          drawIcon(g, n.icon || "tool", n.x + 14, n.y + 14, "var(--diag-node-accent)");
          const title = el("text", { x: n.x + 34, y: n.y + 25, class: "diag-node-title" }, g);
          title.textContent = trunc(n.label, n.w > 208 ? 26 : 18);
          if (n.sublabel) {
            const sub = el("text", { x: n.x + 14, y: n.y + 46, class: "diag-node-sub" }, g);
            sub.textContent = trunc(n.sublabel, n.w > 208 ? 30 : 22);
          }
          const footTxt = n.collapsible
            ? `${n.isCollapsed ? "▸ Expandir" : "▾ Recolher"} (${n.childCount})`
            : n.tag || "";
          if (footTxt) {
            const tag = el("text", { x: n.x + 14, y: n.y + n.h - 13, class: "diag-node-tag" }, g);
            tag.textContent = trunc(footTxt, 28);
          }
          if (n.href) {
            const linkMark = el("text", { x: n.x + n.w - 12, y: n.y + 22, "text-anchor": "end", class: "diag-node-tag" }, g);
            linkMark.textContent = "↗";
          }
        }

        g.addEventListener("click", (ev) => {
          ev.stopPropagation();
          selectNode(n);
        });
        g.addEventListener("keydown", (ev) => {
          if (ev.key === "Enter" || ev.key === " ") {
            ev.preventDefault();
            selectNode(n);
          }
        });
      });

      buildLensPills();
      renderRadar();
      updateHighlighting();
      if (shouldFit) fitToViewport();
    }

    // Pan & Zoom interactions
    let dragging = false;
    let dragStartX = 0;
    let dragStartY = 0;
    let startTx = 0;
    let startTy = 0;

    svg.addEventListener("pointerdown", (ev) => {
      if (ev.target.closest(".diag-node") || ev.target.closest(".diag-edge")) return;
      dragging = true;
      dragStartX = ev.clientX;
      dragStartY = ev.clientY;
      startTx = state.tx;
      startTy = state.ty;
      svg.setPointerCapture(ev.pointerId);
      svg.classList.add("is-dragging");
    });

    svg.addEventListener("pointermove", (ev) => {
      if (!dragging) return;
      state.tx = startTx + (ev.clientX - dragStartX);
      state.ty = startTy + (ev.clientY - dragStartY);
      applyTransform();
    });

    const endDrag = () => {
      dragging = false;
      svg.classList.remove("is-dragging");
    };
    svg.addEventListener("pointerup", endDrag);
    svg.addEventListener("pointercancel", endDrag);

    svg.addEventListener("click", (ev) => {
      if (!ev.target.closest(".diag-node") && !ev.target.closest(".diag-edge")) {
        state.selectedId = null;
        inspector.hidden = true;
        updateHighlighting();
      }
    });

    svg.addEventListener("wheel", (ev) => {
      ev.preventDefault();
      const rect = viewport.getBoundingClientRect();
      const mx = ev.clientX - rect.left;
      const my = ev.clientY - rect.top;
      const factor = ev.deltaY < 0 ? 1.12 : 0.89;
      const nextScale = clamp(state.scale * factor, 0.35, 2.6);
      state.tx = mx - ((mx - state.tx) / state.scale) * nextScale;
      state.ty = my - ((my - state.ty) / state.scale) * nextScale;
      state.scale = nextScale;
      applyTransform();
    }, { passive: false });

    function zoomBy(factor) {
      const rect = viewport.getBoundingClientRect();
      const mx = rect.width / 2;
      const my = rect.height / 2;
      const nextScale = clamp(state.scale * factor, 0.35, 2.6);
      state.tx = mx - ((mx - state.tx) / state.scale) * nextScale;
      state.ty = my - ((my - state.ty) / state.scale) * nextScale;
      state.scale = nextScale;
      applyTransform();
    }

    btnZoomIn.addEventListener("click", () => zoomBy(1.2));
    btnZoomOut.addEventListener("click", () => zoomBy(0.82));
    btnZoomFit.addEventListener("click", fitToViewport);

    // Toolbar actions
    btnAnim.addEventListener("click", () => {
      state.animated = !state.animated;
      btnAnim.setAttribute("aria-pressed", String(state.animated));
      btnAnim.textContent = state.animated ? "Animado" : "Estático";
      renderAll(false);
    });

    btnFind.addEventListener("click", () => {
      state.finderOpen = !state.finderOpen;
      finderBar.hidden = !state.finderOpen;
      btnFind.setAttribute("aria-pressed", String(state.finderOpen));
      if (state.finderOpen) {
        renderFinder();
        finderInput.focus();
      }
    });
    finderInput.addEventListener("input", renderFinder);

    btnLens.addEventListener("click", () => {
      state.lensOpen = !state.lensOpen;
      lensBar.hidden = !state.lensOpen;
      btnLens.setAttribute("aria-pressed", String(state.lensOpen));
      if (!state.lensOpen) {
        state.lensValue = null;
        updateHighlighting();
      }
    });

    btnRoute.addEventListener("click", () => {
      state.routeMode = !state.routeMode;
      routeBar.hidden = !state.routeMode;
      btnRoute.setAttribute("aria-pressed", String(state.routeMode));
      if (!state.routeMode) {
        state.routeStart = null;
        state.routePathIds.clear();
        state.routeEdgeIds.clear();
        updateHighlighting();
      } else {
        inspector.hidden = true;
        state.selectedId = null;
        routeStatus.textContent = "Clique no nó de origem para traçar a rota direcionada.";
      }
    });
    routeClearBtn.addEventListener("click", () => {
      state.routeStart = null;
      state.routePathIds.clear();
      state.routeEdgeIds.clear();
      routeStatus.textContent = "Clique no nó de origem para traçar a rota direcionada.";
      updateHighlighting();
    });

    btnRadar.addEventListener("click", () => {
      state.radarOpen = !state.radarOpen;
      radarWrap.hidden = !state.radarOpen;
      btnRadar.setAttribute("aria-pressed", String(state.radarOpen));
      if (state.radarOpen) updateRadarViewport();
    });

    btnExport.addEventListener("click", (ev) => {
      ev.stopPropagation();
      setExportOpen(exportMenu.hidden);
    });
    document.addEventListener("click", (ev) => {
      if (!exportMenu.hidden && !exportWrap.contains(ev.target)) {
        setExportOpen(false);
      }
    });

    btnFull.addEventListener("click", () => {
      const isFull = stage.classList.toggle("is-fullscreen");
      document.body.classList.toggle("has-fullscreen-diagram", isFull);
      btnFull.setAttribute("aria-pressed", String(isFull));
      btnFull.setAttribute("aria-label", isFull ? "Fechar tela cheia" : "Expandir em tela cheia");
      btnFull.setAttribute("title", isFull ? "Fechar tela cheia (Esc)" : "Tela cheia");
      window.requestAnimationFrame(fitToViewport);
    });

    // Keyboard shortcuts scoped to focused stage
    stage.addEventListener("keydown", (ev) => {
      if (ev.target === finderInput) return;
      if (ev.key === "/") {
        ev.preventDefault();
        btnFind.click();
      } else if (ev.key === "r" || ev.key === "R") {
        ev.preventDefault();
        btnRoute.click();
      } else if (ev.key === "l" || ev.key === "L") {
        ev.preventDefault();
        btnLens.click();
      } else if (ev.key === "m" || ev.key === "M") {
        ev.preventDefault();
        btnRadar.click();
      } else if (ev.key === "e" || ev.key === "E") {
        ev.preventDefault();
        setExportOpen(exportMenu.hidden);
      } else if (ev.key === "+" || ev.key === "=") {
        ev.preventDefault();
        zoomBy(1.2);
      } else if (ev.key === "-") {
        ev.preventDefault();
        zoomBy(0.82);
      } else if (ev.key === "0") {
        ev.preventDefault();
        fitToViewport();
      } else if (ev.key === "Escape") {
        if (!exportMenu.hidden) {
          setExportOpen(false);
          btnExport.focus();
        } else if (stage.classList.contains("is-fullscreen")) {
          btnFull.click();
        } else {
          state.selectedId = null;
          state.routeMode = false;
          state.routeStart = null;
          state.routePathIds.clear();
          state.routeEdgeIds.clear();
          state.lensValue = null;
          inspector.hidden = true;
          routeBar.hidden = true;
          btnRoute.setAttribute("aria-pressed", "false");
          updateHighlighting();
        }
      }
    });

    renderAll(true);
    window.addEventListener("resize", () => {
      if (viewport.isConnected) fitToViewport();
    });
  }

  function mountAll() {
    document.querySelectorAll(".diagram-mount[data-diagram]").forEach((el) => {
      const key = el.getAttribute("data-diagram");
      mountDiagram(el, key);
    });
  }

  window.EWS_DIAGRAM_ENGINE = { mount: mountDiagram, mountAll };
})();
