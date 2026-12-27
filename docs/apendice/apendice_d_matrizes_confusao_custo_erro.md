# Apêndice D – Matrizes de Confusão e Parametrização do Custo de Erro: Avaliação de Risco e Assimetria de Classificação

Este apêndice detalha a formulação matemática da função de custo regulatório adotada na pesquisa, apresenta as matrizes de confusão completas obtidas no conjunto de teste *out-of-time* (9.393 observações entre 2022-Q1 e 2024-Q4) e examina os impactos econômicos e prudenciais do *trade-off* entre os Erros do Tipo I e do Tipo II.

---

### D.1 Fundamentação da Assimetria de Custos em Alertas Precoces

Em modelos de predição de insolvência bancária e cooperativa, a premissa de simetria de perdas ($c_{\text{FP}} = c_{\text{FN}}$) é inadequada para fins de supervisão prudencial. A natureza dos custos envolvidos nas duas classes de erro é assimétrica:

1. **Falso Negativo (Erro do Tipo II — FN):** Ocorre quando uma cooperativa efetivamente insolvente é classificada pelo algoritmo como saudável. Esse erro atrasa medidas de intervenção, saneamento ou liquidação extrajudicial pelo Banco Central do Brasil (BCB) e pelas Centrais, ampliando o déficit patrimonial, o risco de contágio e o acionamento do Fundo Garantidor do Cooperativismo de Crédito (FGCoop). Trata-se do **erro mais severo**.
2. **Falso Positivo (Erro do Tipo I — FP):** Ocorre quando uma cooperativa saudável é sinalizada como de alto risco de insolvência. Esse erro gera custos operacionais de auditoria, inspeções extraordinárias e pedidos de esclarecimento prudencial, tratáveis dentro da rotina de supervisão.

Formaliza-se a **Função de Custo Total Regulatório** ponderada pela relação de penalidade `10:1` (`cost_ratio = 10.0`), conforme a Equação (D.1):

```math
C_{\text{Total}} = c_{\text{FN}} \cdot \text{FN} + c_{\text{FP}} \cdot \text{FP} = 10 \cdot \text{FN} + 1 \cdot \text{FP} \qquad \text{(D.1)}
```

onde:
* $\text{FN}$ é a quantidade absoluta de instituições insolventes não detectadas;
* $\text{FP}$ é a quantidade absoluta de instituições saudáveis sinalizadas indevidamente;
* $c_{\text{FN}} = 10$ e $c_{\text{FP}} = 1$ expressam que omitir uma insolvência real custa dez vezes mais do que realizar uma auditoria preventiva adicional.

---

### D.2 Matrizes de Confusão no Conjunto de Teste *Out-of-Time*

O conjunto de avaliação final compreende `N = 9.393` trimestres-cooperativa, distribuídos em **9.138 observações saudáveis** (`Y = 0`, 97,29%) e **255 eventos de insolvência** (`Y = 1`, 2,71%).

As classificações binárias foram geradas a partir dos limiares de decisão calibrados no **Modo B (`fast_mode = False`)** exclusivamente sobre a janela de validação temporal interna ao bloco de desenvolvimento (`n_fit = 96.929`, `n_val = 1.699`), sem acesso ao teste final.

---

#### **Tabela D.1 – Matriz de Confusão: Regressão Logística Baseline ($\tau = 0{,}5924$)**

| Realidade \ Predição | Predito: Saudável ($\hat{Y} = 0$) | Predito: Insolvente ($\hat{Y} = 1$) | Total Real | Taxa Específica |
| :--- | :---: | :---: | :---: | :---: |
| **Real: Saudável ($Y = 0$)** | **8.904** (VN) | **234** (FP) | **9.138** | Especificidade: 97,44% |
| **Real: Insolvente ($Y = 1$)** | **186** (FN) | **69** (VP) | **255** | Sensibilidade (Recall): 27,06% |
| **Total Predito** | **9.090** | **303** | **9.393** | Precisão: 22,77% |

```math
\text{Custo Total}_{\text{Logística}} = (10 \times 186) + (1 \times 234) = 1.860 + 234 = \mathbf{2.094}
```

---

#### **Tabela D.2 – Matriz de Confusão: XGBoost Otimizado ($\tau = 0{,}2962$)**

| Realidade \ Predição | Predito: Saudável ($\hat{Y} = 0$) | Predito: Insolvente ($\hat{Y} = 1$) | Total Real | Taxa Específica |
| :--- | :---: | :---: | :---: | :---: |
| **Real: Saudável ($Y = 0$)** | **8.847** (VN) | **291** (FP) | **9.138** | Especificidade: 96,82% |
| **Real: Insolvente ($Y = 1$)** | **150** (FN) | **105** (VP) | **255** | Sensibilidade (Recall): 41,18% |
| **Total Predito** | **8.997** | **396** | **9.393** | Precisão: 26,52% |

```math
\text{Custo Total}_{\text{XGBoost}} = (10 \times 150) + (1 \times 291) = 1.500 + 291 = \mathbf{1.791}
```

---

### D.3 Comparativo de Desempenho e Eficiência Operacional

A Tabela D.3 sintetiza a transição da Regressão Logística para o XGBoost sob a ótica dos componentes de erro e da mitigação do risco sistêmico.

#### **Tabela D.3 – Balanço Comparativo de Erros e Ganho Regulatório**

| Indicador Operacional | Regressão Logística | XGBoost | Variação Absoluta | Variação Relativa |
| :--- | :---: | :---: | :---: | :---: |
| **Verdadeiros Positivos (VP)** | 69 | 105 | +36 alertas corretos | +52,17% |
| **Falsos Negativos (FN)** | 186 | 150 | -36 falhas omitidas | -19,35% |
| **Falsos Positivos (FP)** | 234 | 291 | +57 alarmes falsos | +24,36% |
| **Verdadeiros Negativos (VN)** | 8.904 | 8.847 | -57 | -0,64% |
| **Sensibilidade (Recall)** | 27,06% | 41,18% | +14,12 p.p. | +52,18% |
| **Precisão** | 22,77% | 26,52% | +3,75 p.p. | +16,47% |
| **Custo dos Falsos Negativos (10 × FN)** | 1.860 | 1.500 | -360 | -19,35% |
| **Custo dos Falsos Positivos (1 × FP)** | 234 | 291 | +57 | +24,36% |
| **Custo Total de Erro ($C_{\text{Total}}$)** | **2.094** | **1.791** | **-303** | **-14,47%** |

---

### D.4 Análise Econômica para o Regulador (BCB / FGCoop)

Os resultados evidenciam a vantagem do modelo ensemble não linear frente ao referencial linear:

1. **Aumento de 52,17% na Capacidade de Captura:** O XGBoost antecipou 105 situações de quebra no período 2022–2024, contra 69 do modelo logístico. São **36 cooperativas a mais** colocadas sob monitoramento a tempo de receberem incorporação sadia ou plano de recuperação patrimonial.
2. **Absorção Racional de Falsos Alarmes:** O ganho de sensibilidade teve como contrapartida 57 alarmes falsos adicionais ao longo de 12 trimestres no país (cerca de 4,75 auditorias preventivas extras por trimestre).
3. **Redução Líquida do Custo Regulatório:** A economia decorrente da queda nos Falsos Negativos (-360 pontos) superou o custo dos Falsos Positivos adicionais (+57 pontos), gerando redução líquida de **14,47%** (de 2.094 para 1.791).

---
*Fonte: Elaborado pelo autor com base nos artefatos congelados de `notebook/03_modeling/03.3_pipeline/outputs/` (2026).*
