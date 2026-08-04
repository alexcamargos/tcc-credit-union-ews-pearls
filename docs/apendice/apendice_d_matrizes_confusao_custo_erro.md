# Apêndice D – Matrizes de Confusão e Parametrização do Custo de Erro: Avaliação de Risco e Assimetria de Classificação

Este apêndice detalha a formulação matemática da função de custo regulatório adotada na pesquisa, apresenta as matrizes de confusão completas (valores absolutos e taxas percentuais) obtidas no conjunto de teste *out-of-time* (9.393 observações entre 2022-Q1 e 2024-Q4) e examina os impactos econômicos e prudenciais do *trade-off* entre os Erros do Tipo I e do Tipo II.

---

### D.1 Fundamentação da Assimetria de Custos em Alertas Precoces

Em modelos de predição de insolvência bancária e cooperativa, a assunção clássica de simetria de perdas ($c_{\text{FP}} = c_{\text{FN}}$) é inadequada para fins de supervisão prudencial. A natureza dos custos envolvidos nas duas classes de erro é intrinsecamente assimétrica:

1. **Falso Negativo (Erro do Tipo II — FN):** Ocorre quando uma cooperativa efetivamente insolvente é erroneamente classificada pelo algoritmo como saudável. Esse erro acarreta a não deflagração tempestiva de medidas de intervenção, saneamento ou liquidação extrajudicial pelo Banco Central do Brasil (BCB) e pelas Centrais, culminando na ampliação do déficit patrimonial, no risco de contágio sistêmico e no acionamento do Fundo Garantidor do Cooperativismo de Crédito (FGCoop). Trata-se do **erro mais severo**.
2. **Falso Positivo (Erro do Tipo I — FP):** Ocorre quando uma cooperativa saudável é incorretamente apontada como de alto risco de insolvência. Esse erro gera custos de fricção operacional, tais como alocação desnecessária de equipes de auditoria, inspeções *in loco* extraordinárias e solicitações de esclarecimentos prudenciais. Trata-se de um custo administrativo gerenciável.

Formaliza-se a **Função de Custo Total Regulatório ($C_{\text{Total}}$)** ponderada pela relação de penalidade $w_{\text{cost}} = 10:1$, conforme a Equação (D.1):

$$C_{\text{Total}} = c_{\text{FN}} \cdot \text{FN} + c_{\text{FP}} \cdot \text{FP} = 10 \cdot \text{FN} + 1 \cdot \text{FP} \qquad \text{(D.1)}$$

onde:
* $\text{FN}$ é a quantidade absoluta de instituições insolventes não detectadas;
* $\text{FP}$ é a quantidade absoluta de instituições saudáveis indevidamente sinalizadas;
* $c_{\text{FN}} = 10$ e $c_{\text{FP}} = 1$ refletem que a negligência em relação a uma insolvência real é uma ordem de grandeza mais gravosa do que a realização de uma auditoria preventiva excedente.

---

### D.2 Matrizes de Confusão no Conjunto de Teste *Out-of-Time*

O conjunto de avaliação final compreende $N = 9.393$ trimestres-cooperativa, distribuídos em **9.138 observações saudáveis** ($Y = 0$, $97{,}29\%$) e **255 eventos de insolvência** ($Y = 1$, $2{,}71\%$).

As classificações binárias foram geradas a partir dos limiares de decisão ($\tau$) calibrados estritamente nas janelas de validação temporal interna ao bloco de desenvolvimento, garantindo imunidade a vazamento de dados (*data leakage*).

---

#### **Tabela D.1 – Matriz de Confusão: Regressão Logística Baseline ($\tau = 0{,}5924$)**

| Realidade \ Predição | Predito: Saudável ($\hat{Y} = 0$) | Predito: Insolvente ($\hat{Y} = 1$) | Total Real | Taxa Específica |
| :--- | :---: | :---: | :---: | :---: |
| **Real: Saudável ($Y = 0$)** | **8.904** (VN) | **234** (FP) | **9.138** | Especificidade: $97{,}44\%$ |
| **Real: Insolvente ($Y = 1$)** | **186** (FN) | **69** (VP) | **255** | Sensibilidade (Recall): $27{,}06\%$ |
| **Total Predito** | **9.090** | **303** | **9.393** | Precisão: $22{,}77\%$ |

$$\text{Custo Total}_{\text{Logística}} = (10 \times 186) + (1 \times 234) = 1.860 + 234 = \mathbf{2.094}$$

---

#### **Tabela D.2 – Matriz de Confusão: XGBoost Otimizado ($\tau = 0{,}5057$)**

| Realidade \ Predição | Predito: Saudável ($\hat{Y} = 0$) | Predito: Insolvente ($\hat{Y} = 1$) | Total Real | Taxa Específica |
| :--- | :---: | :---: | :---: | :---: |
| **Real: Saudável ($Y = 0$)** | **8.847** (VN) | **291** (FP) | **9.138** | Especificidade: $96{,}82\%$ |
| **Real: Insolvente ($Y = 1$)** | **150** (FN) | **105** (VP) | **255** | Sensibilidade (Recall): $41{,}18\%$ |
| **Total Predito** | **8.997** | **396** | **9.393** | Precisão: $26{,}52\%$ |

$$\text{Custo Total}_{\text{XGBoost}} = (10 \times 150) + (1 \times 291) = 1.500 + 291 = \mathbf{1.791}$$

---

### D.3 Comparativo de Desempenho e Eficiência Operacional

A Tabela D.3 sintetiza a transição da Regressão Logística para o XGBoost sob a ótica dos componentes de erro e da mitigação do risco sistêmico.

#### **Tabela D.3 – Balanço Comparativo de Erros e Ganho Regulatório**

| Indicador Operacional | Regressão Logística | XGBoost | Variação Absoluta | Variação Relativa |
| :--- | :---: | :---: | :---: | :---: |
| **Verdadeiros Positivos (VP)** | $69$ | $105$ | $+36$ alertas corretos | $+52{,}17\%$ |
| **Falsos Negativos (FN)** | $186$ | $150$ | $-36$ falhas omitidas | $-19{,}35\%$ |
| **Falsos Positivos (FP)** | $234$ | $291$ | $+57$ alarmes falsos | $+24{,}36\%$ |
| **Verdadeiros Negativos (VN)** | $8.904$ | $8.847$ | $-57$ | $-0{,}64\%$ |
| **Sensibilidade (Recall)** | $27{,}06\%$ | $41{,}18\%$ | $+14{,}12$ p.p. | $+52{,}18\%$ |
| **Precisão** | $22{,}77\%$ | $26{,}52\%$ | $+3{,}75$ p.p. | $+16{,}47\%$ |
| **Custo dos Falsos Negativos ($10 \times \text{FN}$)** | $1.860$ | $1.500$ | $-360$ | $-19{,}35\%$ |
| **Custo dos Falsos Positivos ($1 \times \text{FP}$)** | $234$ | $291$ | $+57$ | $+24{,}36\%$ |
| **Custo Total de Erro ($C_{\text{Total}}$)** | $\mathbf{2.094}$ | $\mathbf{1.791}$ | $\mathbf{-303}$ | $\mathbf{-14{,}47\%}$ |

---

### D.4 Análise Econômica para o Regulador (BCB / FGCoop)

Os resultados evidenciam a superioridade do modelo ensemble não linear frente ao referencial linear:

1. **Aumento de $52{,}17\%$ na Capacidade de Captura:** O XGBoost antecipou com sucesso $105$ situações de quebra iminente no período 2022–2024, contra apenas $69$ do modelo logístico. Em termos práticos, são **$36$ cooperativas a mais** colocadas sob monitoramento especial a tempo de sofrerem incorporação sadia ou plano de recuperação patrimonial.
2. **Absorção Racional de Falsos Alarmes:** O ganho substancial de sensibilidade exigiu uma contrapartida modesta no número de alarmes falsos ($+57$ casos distribuídos ao longo de 12 trimestres em todo o território nacional, representando um incremento médio de apenas $\approx 4{,}75$ auditorias preventivas extras por trimestre no SFN).
3. **Redução Líquida do Custo Regulatório:** A economia proporcionada pela redução dos Falsos Negativos ($-360$ pontos) superou amplamente o custo decorrente dos Falsos Positivos adicionais ($+57$ pontos), gerando um **ganho líquido de eficiência de $14{,}47\%$** (queda de $2.094$ para $1.791$).

---
*Fonte: Elaborado pelo autor com base nos resultados das simulações computacionais da pesquisa (2026).*
