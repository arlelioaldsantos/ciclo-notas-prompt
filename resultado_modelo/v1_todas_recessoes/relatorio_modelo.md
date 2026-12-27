# Modelo de Indicadores Antecedentes de Recessao e Colapso — Brasil (24 a 48 Meses)

_Periodo analisado: 1995-01 a 2026-12 (384 meses) | Base de literatura: 446 estudos | Redacao/Revisao: pool de IAs gratuitas (groq:openai/gpt-oss-120b / groq:openai/gpt-oss-20b)_

**RELATÓRIO TÉCNICO‑EXECUTIVO – ANÁLISE DE RISCO MACROECONÔMICO (24‑48 meses)**  
*Para Diretores Financeiros, Conselheiros e Executivos*

---

## 1. Visão geral do cenário em 2026

| Indicador | Último valor | Percentil de risco | Status |
|-----------|--------------|--------------------|--------|
| **Dívida Bruta / PIB (p.p.)** | 5,89 | 76,3 % | ATENÇÃO |
| **Dívida Líquida / PIB (p.p.)** | 8,22 | 89,1 % | ATENÇÃO |
| **Juros reais Selic (p.p.)** | 2,547 | 76,7 % | ATENÇÃO |
| **Produção industrial (12 m)** | –2,788 % | 77,3 % | ALERTA |
| **Câmbio real efetivo (desvio)** | –4,653 | 70,7 % | ALERTA |
| **Endividamento das famílias (% renda)** | 50,02 | 99,6 % | ALERTA |
| **Comprometimento de renda das famílias (%)** | 29,02 | 100,0 % | ALERTA |
| **Volatilidade global VIX** | 23,725 | 76,5 % | ATENÇÃO |
| **Inadimplência (12 m)** | 0,92 | 96,0 % | ATENÇÃO |

> **Resumo**  
> - A dívida pública (bruta e líquida) está entre os percentis mais altos da série histórica, indicando fragilidade fiscal.  
> - O juro real da Selic permanece elevado, aumentando o custo de financiamento.  
> - A produção industrial e o câmbio real apresentam desvios negativos significativos, sinalizando pressão sobre a atividade real e sobre a moeda.  
> - O endividamento e o comprometimento de renda das famílias estão nos percentis mais críticos, refletindo vulnerabilidade do setor privado.  
> - A volatilidade global (VIX) e a inadimplência também estão em níveis de risco elevado.  

---

## 2. Indicadores em alerta e atenção

### 2.1 Indicadores em **ALERTA** (8)

| Indicador | Rótulo | Área | Última data | Último valor | Percentil de risco |
|-----------|--------|------|-------------|--------------|--------------------|
| cambio_real_hiato | Desvio do câmbio real efetivo (valorização = ‑) | externo_cambio | 2026‑11 | –4,653 | 70,7 % |
| prod_ind_var12m | Produção industrial variação em 12 m (%) | atividade_emprego | 2026‑12 | –2,788 | 77,3 % |
| divida_bruta_pib_nivel | Dívida bruta do governo geral (% PIB) | fiscal | 2026‑12 | 83,28 | 96,2 % |
| endividamento_fam_nivel | Endividamento das famílias (% renda) | credito_alavancagem | 2026‑11 | 50,02 | 99,6 % |
| us_curva_10y3m | Curva de juros EUA 10A‑3M (p.p.) | global_commodities | 2026‑12 | 0,673 | 66,3 % |
| comprometimento_renda_fam | Comprometimento de renda das famílias (%) | credito_alavancagem | 2026‑11 | 29,02 | 100,0 % |
| us_vix | Volatilidade global VIX | global_commodities | 2026‑12 | 23,725 | 76,5 % |
| inadimplencia_var12m | Variação em 12 m da inadimplência total (p.p.) | credito_alavancagem | 2026‑12 | 0,92 | 96,0 % |

### 2.2 Indicadores em **ATENÇÃO** (4)

| Indicador | Rótulo | Área | Última data | Último valor | Percentil de risco |
|-----------|--------|------|-------------|--------------|--------------------|
| divida_bruta_pib_var24m | Variação em 24 m da Dívida Bruta/PIB (p.p.) | fiscal | 2026‑12 | 5,89 | 76,3 % |
| divida_liquida_pib_var24m | Variação em 24 m da Dívida Líquida/PIB (p.p.) | fiscal | 2026‑12 | 8,22 | 89,1 % |
| selic_real_var24m | Variação em 24 m do juro real Selic (p.p.) | monetaria_juros | 2026‑12 | 2,547 | 76,7 % |
| pib_var12m | PIB real variação em 12 m (%) | atividade_emprego | 2026‑12 | 1,103 | 71,3 % |

> **Observação**: 8 indicadores estão em alerta e 4 em atenção, totalizando 12 de 34 indicadores analisados.

---

## 3. Avaliação dos modelos de previsão (out‑of‑sample)

| Horizonte | Cenário | Modelo | AUC | Hit Rate | False Alarm | NSR | Observações |
|-----------|---------|--------|-----|----------|-------------|-----|-------------|
| 24‑48 m | Todas CODACE | Índice Composto (Kaminsky‑Reinhart) | 0,553 | 0,50 | 0,563 | 1,127 | Desempenho moderado; taxa de falsos alarmes alta. |
| 24‑48 m | Todas CODACE | Logit Regularizado (L2) | 0,618 | 0,50 | 0,282 | 0,563 | Melhor separação que o índice composto; taxa de falsos alarmes mais baixa. |
| 24‑48 m | Todas CODACE | Probit | 0,583 | 0,50 | 0,366 | 0,732 | Desempenho intermediário. |
| 24‑48 m | Grandes Recessões | Índice Composto | 0,652 | 0,50 | 0,283 | 0,566 | Maior capacidade discriminatória em cenários extremos. |
| 24‑48 m | Grandes Recessões | Logit Regularizado | 0,672 | 0,40 | 0,239 | 0,597 | Melhor taxa de falsos alarmes, porém menor hit‑rate. |
| 24‑48 m | Grandes Recessões | Probit | 0,573 | 0,54 | 0,283 | 0,524 | Desempenho semelhante ao índice composto. |
| 24‑48 m | Grandes sem 2020 | Índice Composto | 0,920 | 1,00 | 0,232 | 0,232 | Hit‑rate perfeito, mas com risco de over‑fitting; deve ser interpretado com cautela. |
| 24‑48 m | Grandes sem 2020 | Logit Regularizado | 0,631 | 0,44 | 0,246 | 0,560 | Desempenho razoável. |
| 24‑48 m | Grandes sem 2020 | Probit | 0,368 | 0,32 | 0,384 | 1,200 | Desempenho fraco. |
| 24‑36 m | Todas CODACE | Índice Composto | 0,602 | 0,472 | 0,289 | 0,612 | Desempenho moderado. |
| 24‑36 m | Todas CODACE | Logit Regularizado | 0,613 | 0,389 | 0,267 | 0,686 | Levemente melhor que o índice composto. |
| 24‑36 m | Todas CODACE | Probit | 0,559 | 0,361 | 0,250 | 0,692 | Desempenho inferior. |
| 12‑24 m | Todas CODACE | Índice Composto | 0,237 | 0,000 | 0,224 | 9,99 | Desempenho muito baixo; modelo não identifica crises neste horizonte. |
| 12‑24 m | Todas CODACE | Logit Regularizado | 0,235 | 0,333 | 0,607 | 1,821 | Taxa de falsos alarmes alta. |
| 12‑24 m | Todas CODACE | Probit | 0,304 | 0,333 | 0,527 | 1,582 | Desempenho limitado. |
| 12‑24 m | Grandes Recessões | Índice Composto | 0,485 | 0,192 | 0,273 | 1,421 | Desempenho fraco. |
| 12‑24 m | Grandes Recessões | Logit Regularizado | 0,129

---

## Anexos Numericos Verificados (Calculados em Python)

### A. Desempenho Fora da Amostra por Horizonte e Definicao de Recessao

| cenario | modelo | oos_auc | oos_hit_rate | oos_false_alarm | oos_nsr | oos_obs |
| --- | --- | --- | --- | --- | --- | --- |
| 24-48m (Todas CODACE) | Indice Composto (Kaminsky-Reinhart) | 0.553 | 0.5 | 0.563 | 1.127 | 192 |
| 24-48m (Todas CODACE) | Logit Regularizado (L2) | 0.618 | 0.5 | 0.282 | 0.563 | 192 |
| 24-48m (Todas CODACE) | Probit | 0.583 | 0.5 | 0.366 | 0.732 | 192 |
| 24-48m (Grandes Recessoes) | Indice Composto (Kaminsky-Reinhart) | 0.652 | 0.5 | 0.283 | 0.566 | 163 |
| 24-48m (Grandes Recessoes) | Logit Regularizado (L2) | 0.672 | 0.4 | 0.239 | 0.597 | 163 |
| 24-48m (Grandes Recessoes) | Probit | 0.573 | 0.54 | 0.283 | 0.524 | 163 |
| 24-48m (Grandes sem 2020) | Indice Composto (Kaminsky-Reinhart) | 0.92 | 1.0 | 0.232 | 0.232 | 163 |
| 24-48m (Grandes sem 2020) | Logit Regularizado (L2) | 0.631 | 0.44 | 0.246 | 0.56 | 163 |
| 24-48m (Grandes sem 2020) | Probit | 0.368 | 0.32 | 0.384 | 1.2 | 163 |
| 24-36m (Todas CODACE) | Indice Composto (Kaminsky-Reinhart) | 0.602 | 0.472 | 0.289 | 0.612 | 216 |
| 24-36m (Todas CODACE) | Logit Regularizado (L2) | 0.613 | 0.389 | 0.267 | 0.686 | 216 |
| 24-36m (Todas CODACE) | Probit | 0.559 | 0.361 | 0.25 | 0.692 | 216 |
| 12-24m (Todas CODACE) | Indice Composto (Kaminsky-Reinhart) | 0.237 | 0.0 | 0.224 | 9.99 | 240 |
| 12-24m (Todas CODACE) | Logit Regularizado (L2) | 0.235 | 0.333 | 0.607 | 1.821 | 240 |
| 12-24m (Todas CODACE) | Probit | 0.304 | 0.333 | 0.527 | 1.582 | 240 |
| 12-24m (Grandes Recessoes) | Indice Composto (Kaminsky-Reinhart) | 0.485 | 0.192 | 0.273 | 1.421 | 187 |
| 12-24m (Grandes Recessoes) | Logit Regularizado (L2) | 0.129 | 0.0 | 0.379 | 9.99 | 187 |
| 12-24m (Grandes Recessoes) | Probit | 0.258 | 0.0 | 0.099 | 9.99 | 187 |

### B. Top 10 Indicadores Individuais (24 a 48 Meses, Fora da Amostra)

| rotulo | area | oos_auc_24_48 | oos_nsr_24_48 | oos_auc_12_24 | ultimo_valor | percentil_risco_atual | status_atual_2026 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Variacao em 24m da Divida Bruta/PIB (p.p.) | fiscal | 1.0 | 0.475 | 0.652 | 5.89 | 76.3 | ATENCAO |
| Variacao em 24m da Divida Liquida/PIB (p.p.) | fiscal | 0.848 | 0.696 | 0.49 | 8.22 | 89.1 | ATENCAO |
| Variacao em 24m do juro real Selic (p.p.) | monetaria_juros | 0.774 | 0.667 | 0.365 | 2.547 | 76.7 | ATENCAO |
| IBC-Br variacao em 12m (%) | atividade_emprego | 0.769 | 0.66 | 0.545 | 1.005 | 67.5 | NORMAL |
| Piora em 24m do resultado primario (p.p. PIB) | fiscal | 0.759 | 0.505 | 0.308 | -1.52 | 12.9 | NORMAL |
| Juro real Selic ex-post (% a.a.) | monetaria_juros | 0.707 | 9.99 | 0.445 | 8.428 | 61.8 | NORMAL |
| Deficit primario 12m (% PIB, +=deficit) | fiscal | 0.679 | 0.908 | 0.385 | 0.4 | 62.2 | NORMAL |
| Desvio do cambio real efetivo (valorizacao=-) | externo_cambio | 0.653 | 0.5 | 0.595 | -4.653 | 70.7 | ALERTA |
| Producao industrial variacao em 12m (%) | atividade_emprego | 0.614 | 0.784 | 0.45 | -2.788 | 77.3 | ALERTA |
| Alta do juro basico EUA em 18m (p.p.) | global_commodities | 0.609 | 0.75 | 0.727 | -0.45 | 34.2 | NORMAL |

### C. Backtest por Recessao Oficial (CODACE)

| modelo | recessao | inicio | grande | sinalizou | antecedencia_meses | pico_sinal_janela |
| --- | --- | --- | --- | --- | --- | --- |
| Indice Composto KR (24-48m) | 1998-1999 | 1998-01-01 | False | sem_dados_oos | N/D | N/D |
| Indice Composto KR (24-48m) | 2001 | 2001-04-01 | False | sem_dados_oos | N/D | N/D |
| Indice Composto KR (24-48m) | 2003 | 2003-01-01 | False | sem_dados_oos | N/D | N/D |
| Indice Composto KR (24-48m) | 2008-2009 | 2008-10-01 | True | SIM (20m) | 20.0 | 1.0 |
| Indice Composto KR (24-48m) | 2014-2016 | 2014-04-01 | True | SIM (24-48m) | 47.0 | 0.761 |
| Indice Composto KR (24-48m) | 2020 (Pandemia) | 2020-01-01 | True | NAO | N/D | 0.5 |
| Logit L2 (24-48m) | 1998-1999 | 1998-01-01 | False | sem_dados_oos | N/D | N/D |
| Logit L2 (24-48m) | 2001 | 2001-04-01 | False | sem_dados_oos | N/D | N/D |
| Logit L2 (24-48m) | 2003 | 2003-01-01 | False | sem_dados_oos | N/D | N/D |
| Logit L2 (24-48m) | 2008-2009 | 2008-10-01 | True | NAO | N/D | 0.003 |
| Logit L2 (24-48m) | 2014-2016 | 2014-04-01 | True | NAO | N/D | 0.157 |
| Logit L2 (24-48m) | 2020 (Pandemia) | 2020-01-01 | True | SIM (24-48m) | 47.0 | 0.973 |
| Probit (24-48m) | 1998-1999 | 1998-01-01 | False | sem_dados_oos | N/D | N/D |
| Probit (24-48m) | 2001 | 2001-04-01 | False | sem_dados_oos | N/D | N/D |
| Probit (24-48m) | 2003 | 2003-01-01 | False | sem_dados_oos | N/D | N/D |
| Probit (24-48m) | 2008-2009 | 2008-10-01 | True | NAO | N/D | 0.0 |
| Probit (24-48m) | 2014-2016 | 2014-04-01 | True | NAO | N/D | 0.0 |
| Probit (24-48m) | 2020 (Pandemia) | 2020-01-01 | True | SIM (24-48m) | 47.0 | 1.0 |

### D. Indicadores em Zona de Alerta na Leitura Atual (Fim de 2026)

| rotulo | area | ultima_data | ultimo_valor | percentil_risco_atual |
| --- | --- | --- | --- | --- |
| Desvio do cambio real efetivo (valorizacao=-) | externo_cambio | 2026-11 | -4.653 | 70.7 |
| Producao industrial variacao em 12m (%) | atividade_emprego | 2026-12 | -2.788 | 77.3 |
| Divida bruta do governo geral (% PIB) | fiscal | 2026-12 | 83.28 | 96.2 |
| Endividamento das familias (% renda) | credito_alavancagem | 2026-11 | 50.02 | 99.6 |
| Curva de juros EUA 10A-3M (p.p.) | global_commodities | 2026-12 | 0.673 | 66.3 |
| Comprometimento de renda das familias (%) | credito_alavancagem | 2026-11 | 29.02 | 100.0 |
| Volatilidade global VIX | global_commodities | 2026-12 | 23.725 | 76.5 |
| Variacao em 12m da inadimplencia total (p.p.) | credito_alavancagem | 2026-12 | 0.92 | 96.0 |

### E. Graficos Gerados (Preto e Cinza)

- graficos/01_indice_composto_recessoes.png — Indice Composto (24-48m) e recessoes CODACE
- graficos/02_probabilidade_probit_logit.png — Probabilidades fora da amostra (Logit e Probit)
- graficos/03_ranking_indicadores_auc_nsr.png — Ranking dos indicadores por AUC fora da amostra
- graficos/04_sinal_atual_brasil_2026.png — Termometro atual do Brasil (fim de 2026)
- graficos/05_comparacao_horizontes.png — Comparacao entre horizontes (12-24m, 24-36m, 24-48m)
