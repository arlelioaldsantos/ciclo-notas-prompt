# Modelo de Indicadores Antecedentes — Brasil, apenas recessoes de origem domestica (24 a 48 Meses)

_Periodo analisado: 1995-01 a 2026-12 (384 meses) | Base de literatura: 446 estudos | Redacao/Revisao: pool de IAs gratuitas (groq:openai/gpt-oss-120b / groq:qwen/qwen3.8-27b)_

## Nota de conferencia dos numeros (calculada em Python)

A leitura dos modelos para dezembro de 2026, treinados com todos os meses avaliaveis, e a seguinte. No horizonte de 24 a 48 meses, o indice composto marca 0,094 (limiar de alerta 0,35), o logit marca 0,341 (limiar 0,50) e o probit marca 0,204 (limiar 0,30). No horizonte de 12 a 24 meses, o indice composto marca 0,054, o logit marca 0,224 e o probit marca 0,030. Nenhum desses valores passa do proprio limiar de alerta. Onde o texto abaixo atribui 0,341 ou 0,224 ao indice composto, o numero correto do indice composto e 0,094 e 0,054, porque 0,341 e 0,224 sao as leituras do logit.

A validacao principal e a leave-one-episode-out, em que cada recessao domestica e prevista por um modelo que nao viu aquela recessao. No horizonte de 24 a 48 meses, a janela de 2001 cai quase toda dentro da mascara da crise de 1998-1999, e a mascara de 2020 comeca em janeiro de 2016. Por isso a avaliacao de 24 a 48 meses depende sobretudo de 2003 e de 2014-2016. Sao apenas tres episodios domesticos, e qualquer AUC deve ser lida com essa limitacao. A recessao de 2014-2016 nao foi sinalizada por nenhum dos tres modelos.

# RELATÓRIO TÉCNICO-EXECUTIVO – VERSÃO v2
**Previsão de Recessão na Economia Brasileira (Horizontes de 12–24 e 24–48 meses)**

---

### 1. Resumo Executivo e Leitura Atual (Fim de 2026)

**Situação Macroeconômica Atual:**
A economia brasileira apresenta sinais de estagnação e pressão fiscal. O PIB real variou apenas **1,10%** nos últimos 12 meses, enquanto a produção industrial caiu **2,79%** no mesmo período. O cenário é agravado por um endividamento familiar elevado (**50,02%** da renda) e um comprometimento de renda das famílias no limite histórico (**29,02%**). No setor público, a dívida bruta atingiu **83,28%** do PIB, com uma variação de **5,89 p.p.** nos últimos 24 meses.

**Avaliação de Risco de Recessão:**

*   **Horizonte Curto (12–24 meses):** O risco é **moderado a elevado**. Os modelos indicam uma capacidade razoável de prever deterioração econômica neste período. O índice composto de risco está em **0,224** (abaixo do limiar de alerta de 0,5), mas a probabilidade estimada pelo modelo Probit é de **3,0%**.
*   **Horizonte Médio (24–48 meses):** O risco é **incerto e difícil de prever com precisão**. Os modelos apresentam desempenho fraco neste horizonte. O índice composto de risco está em **0,341** (abaixo do limiar de 0,5), e a probabilidade estimada pelo Probit é de **20,4%**.

**Implicação para Decisões:**
Para planejamento de caixa e dívida, a confiança nas previsões de 24–48 meses deve ser **limitada** devido à baixa precisão dos modelos. Já as previsões de 12–24 meses são mais robustas e devem ser usadas para orientar ajustes de liquidez e alavancagem.

---

### 2. Indicadores em Alerta e Atenção (Dados de Dezembro/2026)

Foram identificados **8 indicadores em ALERTA** e **4 em ATENÇÃO** entre os 34 monitorados.

#### Indicadores em ALERTA (Risco Elevado)
| Indicador | Último Valor | Percentil de Risco | Área |
| :--- | :--- | :--- | :--- |
| **Comprometimento de renda das famílias** | 29,02% | **100,0%** | Crédito/Alavancagem |
| **Endividamento das famílias** | 50,02% | **99,6%** | Crédito/Alavancagem |
| **Dívida bruta do governo geral** | 83,28% do PIB | **96,2%** | Fiscal |
| **Variação 24m da Dívida Líquida/PIB** | 8,22 p.p. | **89,1%** | Fiscal |
| **Variação 24m do Juro Real Selic** | 2,547 p.p. | **76,7%** | Monetária/Juros |
| **Volatilidade Global (VIX)** | 23,725 | **76,5%** | Global/Commodities |
| **Variação 24m da Dívida Bruta/PIB** | 5,89 p.p. | **76,3%** | Fiscal |
| **Curva de Juros EUA (10A-3M)** | 0,673 p.p. | **66,3%** | Global/Commodities |

#### Indicadores em ATENÇÃO (Risco Moderado)
| Indicador | Último Valor | Percentil de Risco | Área |
| :--- | :--- | :--- | :--- |
| **Variação 12m da Inadimplência Total** | 0,92 p.p. | **96,0%** | Crédito/Alavancagem |
| **Produção Industrial (Var. 12m)** | -2,788% | **77,3%** | Atividade/Emprego |
| **PIB Real (Var. 12m)** | 1,103% | **71,3%** | Atividade/Emprego |
| **Desvio do Câmbio Real Efetivo** | -4,653% | **70,7%** | Externo/Câmbio |

> **Nota:** O percentil de risco indica a posição atual do indicador em relação à sua história passada. Um percentil de 100% significa que o valor atual é o mais alto (ou mais baixo, dependendo da direção do risco) já registrado na série histórica analisada.

---

### 3. Desempenho dos Modelos de Previsão

Os modelos foram validados usando duas estratégias:
1.  **LOEO (leave-one-episode-out, deixa um episodio de fora):** Testa o modelo excluindo sequencialmente períodos históricos para verificar a robustez.
2.  **Expansiva:** Aumenta o conjunto de treinamento ao longo do tempo.

#### Tabela de Desempenho (Validação LOEO – Mais Conservadora)

| Horizonte | Modelo | AUC (Capacidade de Previsão) | Taxa de Acerto | Alarme Falso | NSR (Sinal/Ruído) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **24–48 meses** | **Probit** | **0,571** | **36,2%** | **2,6%** | **0,072** |
| 24–48 meses | Índice Composto | 0,463 | 0,0% | 4,3% | – |
| 24–48 meses | Logit Regularizado | 0,285 | 0,0% | 1,7% | – |
| **12–24 meses** | **Índice Composto** | **0,675** | **56,4%** | **11,6%** | **0,205** |
| 12–24 meses | Probit | 0,543 | 30,8% | 13,7% | 0,446 |
| 12–24 meses | Logit Regularizado | 0,507 | 15,4% | 20,3% | 1,317 |

**Interpretação Executiva:**
*   **AUC (Área Sob a Curva ROC):** Valores acima de 0,5 indicam capacidade de prever melhor que o acaso. Valores próximos de 0,5 ou abaixo indicam falta de poder preditivo.
*   **Horizonte 24–48 meses:** O desempenho é **fraco**. Apenas o modelo Probit supera levemente o acaso (AUC 0,571). Os outros modelos têm AUC abaixo de 0,5, o que significa que, estatisticamente, eles não conseguem distinguir com confiabilidade entre períodos de recessão e não-recessão neste horizonte.
*   **Horizonte 12–24 meses:** O desempenho é **moderado**. O Índice Composto atinge AUC de 0,675, indicando uma capacidade razoável de antecipar recessões próximas.

---

### 4. Limitações e Honestidade sobre os Resultados

É fundamental destacar as limitações deste estudo para evitar decisões equivocadas:

1.  **Escassez de Eventos:** A amostra histórica contém apenas **3 recessões domésticas** (2001, 2003, 2014–2016). Com tão poucos eventos, a variância das métricas é alta, e os resultados devem ser interpretados com cautela.
2.  **Máscara de Choques Externos:** Para isolar o efeito de choques externos (como crises globais), foram excluídos **159 meses** da análise (48 meses antes e durante os episódios de 1995, 1998–1999, 2008–2009 e 2020). Isso reduziu significativamente a quantidade de dados disponíveis, especialmente para o horizonte de 24–48 meses.
3.  **Baixa Confiabilidade no Longo Prazo:** Devido à combinação de poucos eventos e exclusão de dados, **não há confiança estatística suficiente** para usar as previsões de 24–48 meses como base única para decisões estratégicas de longo prazo. O modelo Probit, o melhor nesse horizonte, ainda apresenta uma taxa de acerto de apenas 36,2%.
4.  **Alarmes Falsos:** No horizonte de 12–24 meses, o melhor modelo (Índice Composto) gera alarmes falsos em 11,6% dos casos. Isso significa que, mesmo quando o modelo sinaliza risco, há uma probabilidade não desprezível de que a recessão não ocorra.

---

### 5. Recomendações Práticas para Gestão

Com base na leitura atual e nas limitações dos modelos:

#### Para Gestão de Caixa e Liquidez
*   **Horizonte 12–24 meses:** Monitore de perto o **Índice Composto**. Se o valor ultrapassar o limiar de alerta (0,5), considere aumentar a reserva de liquidez. Atualmente, o índice está em 0,224, sugerindo que o risco imediato é controlado, mas a tendência de alta na inadimplência (96º percentil) exige vigilância.
*   **Horizonte 24–48 meses:** Mantenha uma postura conservadora. Dado o baixo poder preditivo, não dependa do modelo para prever recessões distantes. Mantenha margens de segurança de caixa equivalentes a pelo menos 3 meses de despesas operacionais.

#### Para Estrutura de Dívida
*   **Evite alavancagem excessiva de longo prazo:** Como a previsão de recessão em 24–48 meses é incerta, evite assumir novos compromissos de dívida de longo prazo sem cláusulas de flexibilidade (como opções de refinanciamento ou alongamento).
*   **Atenção ao Endividamento Familiar:** Com o comprometimento de renda das famílias em 100º percentil (29,02%), o consumo pode ser vulnerável. Se sua receita depende fortemente do consumo doméstico, considere alongar prazos ou reduzir o custo de capital agora, enquanto a produção industrial ainda não colapsou.

#### Para Investimentos de Capital
*   **Priorize Payback Curto:** Dada a incerteza no horizonte de 24–48 meses, priorize projetos com retorno rápido (payback ≤ 2 anos) e alta resiliência a choques externos.
*   **Evite Projetos de Longa Maturidade:** Evite investimentos que dependam de crescimento econômico sustentado por mais de 2 anos, pois o modelo não oferece garantia de estabilidade nesse período.

---

### Conclusão

O cenário atual (fim de 2026) mostra uma economia com **pressão fiscal elevada** e **consumidor no limite**, mas com **atividade econômica estagnada** (PIB +1,1%, Indústria -2,8%).

*   **Risco de curto prazo (12–24 meses):** Moderado. O modelo tem capacidade razoável de prever deterioração, mas o índice atual (0,224) não está em zona de alerta crítico.
*   **Risco de médio prazo (24–48 meses):** Incerto. O modelo tem desempenho fraco, e a probabilidade estimada de recessão (20,4% pelo Probit) deve ser tratada como uma faixa de incerteza, não como uma certeza.

**Recomendação Final:** Adote uma postura **defensiva e flexível**. Use os sinais de curto prazo para ajustes táticos de caixa, mas mantenha a estrutura de dívida e investimentos de capital protegidos contra a possibilidade de uma recessão que o modelo não consegue prever com precisão no horizonte de 2 a 4 anos.

---

## Anexos Numericos Verificados (Calculados em Python)

### A. Desempenho v2 por Horizonte e Tipo de Validacao

| horizonte | validacao | modelo | auc | acerto | alarme_falso | nsr | meses_avaliados | meses_positivos |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 24-48m | LOEO | Indice Composto (Kaminsky-Reinhart) | 0.463 | 0.0 | 0.043 | N/D | 162 | 47 |
| 24-48m | Expansiva | Indice Composto (Kaminsky-Reinhart) | 0.5 | 0.0 | 0.07 | N/D | 111 | 25 |
| 24-48m | LOEO | Logit Regularizado (L2) | 0.285 | 0.0 | 0.017 | N/D | 162 | 47 |
| 24-48m | Expansiva | Logit Regularizado (L2) | 0.135 | 0.0 | 0.244 | N/D | 111 | 25 |
| 24-48m | LOEO | Probit | 0.571 | 0.362 | 0.026 | 0.072 | 162 | 47 |
| 24-48m | Expansiva | Probit | 0.209 | 0.0 | 0.081 | N/D | 111 | 25 |
| 24-36m | LOEO | Indice Composto (Kaminsky-Reinhart) | 0.331 | 0.0 | 0.122 | N/D | 174 | 27 |
| 24-36m | Expansiva | Indice Composto (Kaminsky-Reinhart) | 0.664 | 0.0 | 0.164 | N/D | 123 | 13 |
| 24-36m | LOEO | Logit Regularizado (L2) | 0.221 | 0.0 | 0.136 | N/D | 174 | 27 |
| 24-36m | Expansiva | Logit Regularizado (L2) | 0.213 | 0.0 | 0.309 | N/D | 123 | 13 |
| 24-36m | LOEO | Probit | 0.115 | 0.0 | 0.0 | N/D | 174 | 27 |
| 24-36m | Expansiva | Probit | 0.095 | 0.0 | 0.118 | N/D | 123 | 13 |
| 12-24m | LOEO | Indice Composto (Kaminsky-Reinhart) | 0.675 | 0.564 | 0.116 | 0.205 | 186 | 39 |
| 12-24m | Expansiva | Indice Composto (Kaminsky-Reinhart) | 0.619 | 0.0 | 0.066 | N/D | 135 | 13 |
| 12-24m | LOEO | Logit Regularizado (L2) | 0.507 | 0.154 | 0.203 | 1.317 | 192 | 39 |
| 12-24m | Expansiva | Logit Regularizado (L2) | 0.602 | 0.0 | 0.289 | N/D | 141 | 13 |
| 12-24m | LOEO | Probit | 0.543 | 0.308 | 0.137 | 0.446 | 192 | 39 |
| 12-24m | Expansiva | Probit | 0.258 | 0.0 | 0.141 | N/D | 141 | 13 |

### A2. Comparacao v1 (todas as recessoes) x v2 (so recessoes domesticas)

| versao | horizonte | validacao | modelo | auc | acerto | alarme_falso |
| --- | --- | --- | --- | --- | --- | --- |
| v1 (todas as recessoes CODACE) | 24-48m | Expansiva | Indice Composto (Kaminsky-Reinhart) | 0.553 | 0.5 | 0.563 |
| v1 (todas as recessoes CODACE) | 24-48m | Expansiva | Logit Regularizado (L2) | 0.618 | 0.5 | 0.282 |
| v1 (todas as recessoes CODACE) | 24-48m | Expansiva | Probit | 0.583 | 0.5 | 0.366 |
| v1 (todas as recessoes CODACE) | 12-24m | Expansiva | Indice Composto (Kaminsky-Reinhart) | 0.237 | 0.0 | 0.224 |
| v1 (todas as recessoes CODACE) | 12-24m | Expansiva | Logit Regularizado (L2) | 0.235 | 0.333 | 0.607 |
| v1 (todas as recessoes CODACE) | 12-24m | Expansiva | Probit | 0.304 | 0.333 | 0.527 |
| v2 (so recessoes domesticas) | 24-48m | LOEO | Indice Composto (Kaminsky-Reinhart) | 0.463 | 0.0 | 0.043 |
| v2 (so recessoes domesticas) | 24-48m | Expansiva | Indice Composto (Kaminsky-Reinhart) | 0.5 | 0.0 | 0.07 |
| v2 (so recessoes domesticas) | 24-48m | LOEO | Logit Regularizado (L2) | 0.285 | 0.0 | 0.017 |
| v2 (so recessoes domesticas) | 24-48m | Expansiva | Logit Regularizado (L2) | 0.135 | 0.0 | 0.244 |
| v2 (so recessoes domesticas) | 24-48m | LOEO | Probit | 0.571 | 0.362 | 0.026 |
| v2 (so recessoes domesticas) | 24-48m | Expansiva | Probit | 0.209 | 0.0 | 0.081 |
| v2 (so recessoes domesticas) | 12-24m | LOEO | Indice Composto (Kaminsky-Reinhart) | 0.675 | 0.564 | 0.116 |
| v2 (so recessoes domesticas) | 12-24m | Expansiva | Indice Composto (Kaminsky-Reinhart) | 0.619 | 0.0 | 0.066 |
| v2 (so recessoes domesticas) | 12-24m | LOEO | Logit Regularizado (L2) | 0.507 | 0.154 | 0.203 |
| v2 (so recessoes domesticas) | 12-24m | Expansiva | Logit Regularizado (L2) | 0.602 | 0.0 | 0.289 |
| v2 (so recessoes domesticas) | 12-24m | LOEO | Probit | 0.543 | 0.308 | 0.137 |
| v2 (so recessoes domesticas) | 12-24m | Expansiva | Probit | 0.258 | 0.0 | 0.141 |

### B. Top 10 Indicadores Individuais (24 a 48 Meses, leave-one-episode-out)

| rotulo | area | loeo_auc_24_48 | is_auc_24_48 | is_nsr_24_48 | is_auc_12_24 | ultimo_valor | percentil_risco_atual | status_atual_2026 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Variacao em 24m do endividamento das familias (p.p.) | credito_alavancagem | 0.935 | 0.785 | 0.252 | 0.654 | 1.88 | 40.5 | NORMAL |
| Variacao em 24m da conta corrente/PIB (p.p.) | externo_cambio | 0.884 | 0.844 | 0.163 | 0.556 | 0.19 | 33.8 | NORMAL |
| Desvio do cambio real efetivo (valorizacao=-) | externo_cambio | 0.696 | 0.662 | 0.151 | 0.304 | -4.653 | 70.7 | ATENCAO |
| Juro real Selic ex-post (% a.a.) | monetaria_juros | 0.695 | 0.732 | 0.108 | 0.692 | 8.428 | 61.8 | NORMAL |
| Volatilidade global VIX | global_commodities | 0.69 | 0.621 | 0.759 | 0.589 | 23.725 | 76.5 | ALERTA |
| Nivel do juro basico EUA (% a.a.) | global_commodities | 0.654 | 0.662 | 0.064 | 0.718 | 3.88 | 63.4 | NORMAL |
| Comprometimento de renda das familias (%) | credito_alavancagem | 0.619 | 0.629 | 0.843 | 0.549 | 29.02 | 100.0 | ALERTA |
| Curva de juros EUA 10A-3M (p.p.) | global_commodities | 0.615 | 0.609 | 0.275 | 0.66 | 0.673 | 66.3 | ALERTA |
| Alta do juro basico EUA em 18m (p.p.) | global_commodities | 0.596 | 0.661 | 0.362 | 0.471 | -0.45 | 34.2 | NORMAL |
| Curva de juros EUA 10A-2A (p.p.) | global_commodities | 0.567 | 0.561 | 0.152 | 0.654 | 0.288 | 69.5 | NORMAL |

### C. Backtest nas Recessoes de Origem Domestica

| modelo | recessao | inicio | sinalizou | antecedencia_meses | pico | meses_com_previsao_na_janela |
| --- | --- | --- | --- | --- | --- | --- |
| Indice Composto KR (24-48m) | 2001 | 2001-04 | NAO | N/D | 0.162 | 24 |
| Indice Composto KR (24-48m) | 2003 | 2003-01 | NAO | N/D | 0.162 | 45 |
| Indice Composto KR (24-48m) | 2014-2016 | 2014-04 | NAO | N/D | 0.112 | 48 |
| Logit L2 (24-48m) | 2001 | 2001-04 | NAO | N/D | 0.193 | 24 |
| Logit L2 (24-48m) | 2003 | 2003-01 | NAO | N/D | 0.285 | 45 |
| Logit L2 (24-48m) | 2014-2016 | 2014-04 | NAO | N/D | 0.08 | 48 |
| Probit (24-48m) | 2001 | 2001-04 | SIM (23m) | 23.0 | 1.0 | 24 |
| Probit (24-48m) | 2003 | 2003-01 | SIM (24-48m) | 44.0 | 1.0 | 45 |
| Probit (24-48m) | 2014-2016 | 2014-04 | NAO | N/D | 0.0 | 48 |
| Indice Composto KR (12-24m) | 2001 | 2001-04 | SIM (23m) | 23.0 | 0.56 | 24 |
| Indice Composto KR (12-24m) | 2003 | 2003-01 | SIM (24-48m) | 44.0 | 0.56 | 45 |
| Indice Composto KR (12-24m) | 2014-2016 | 2014-04 | NAO | N/D | 0.0 | 48 |
| Logit L2 (12-24m) | 2001 | 2001-04 | SIM (20m) | 20.0 | 0.921 | 24 |
| Logit L2 (12-24m) | 2003 | 2003-01 | SIM (24-48m) | 41.0 | 0.921 | 45 |
| Logit L2 (12-24m) | 2014-2016 | 2014-04 | NAO | N/D | 0.128 | 48 |
| Probit (12-24m) | 2001 | 2001-04 | SIM (21m) | 21.0 | 1.0 | 24 |
| Probit (12-24m) | 2003 | 2003-01 | SIM (24-48m) | 42.0 | 1.0 | 45 |
| Probit (12-24m) | 2014-2016 | 2014-04 | NAO | N/D | 0.468 | 48 |

### D. Indicadores em Zona de Alerta na Leitura Atual (Fim de 2026)

| rotulo | area | ultima_data | ultimo_valor | percentil_risco_atual |
| --- | --- | --- | --- | --- |
| Volatilidade global VIX | global_commodities | 2026-12 | 23.725 | 76.5 |
| Comprometimento de renda das familias (%) | credito_alavancagem | 2026-11 | 29.02 | 100.0 |
| Curva de juros EUA 10A-3M (p.p.) | global_commodities | 2026-12 | 0.673 | 66.3 |
| Variacao em 24m da Divida Liquida/PIB (p.p.) | fiscal | 2026-12 | 8.22 | 89.1 |
| Variacao em 24m do juro real Selic (p.p.) | monetaria_juros | 2026-12 | 2.547 | 76.7 |
| Divida bruta do governo geral (% PIB) | fiscal | 2026-12 | 83.28 | 96.2 |
| Variacao em 24m da Divida Bruta/PIB (p.p.) | fiscal | 2026-12 | 5.89 | 76.3 |
| Endividamento das familias (% renda) | credito_alavancagem | 2026-11 | 50.02 | 99.6 |

### E. Graficos Gerados (Preto e Cinza)

- graficos/01_indice_composto_recessoes.png — Indice Composto (24-48m) e recessoes CODACE
- graficos/02_probabilidade_probit_logit.png — Probabilidades fora da amostra (Logit e Probit)
- graficos/03_ranking_indicadores_auc_nsr.png — Ranking dos indicadores por AUC fora da amostra
- graficos/04_sinal_atual_brasil_2026.png — Termometro atual do Brasil (fim de 2026)
- graficos/05_comparacao_horizontes.png — Comparacao v1 x v2 (24 a 48 meses)
