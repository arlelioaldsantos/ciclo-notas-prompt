# Modelo de indicadores antecedentes, versao 3: horizonte de 12 a 24 meses e recessoes de origem domestica

Este texto foi gerado por calculo em Python, sem redacao por IA. Todos os numeros vem dos arquivos desta pasta.

## A pergunta

Reduzir o horizonte de 24 a 48 meses para 12 a 24 meses melhora a estimativa, olhando apenas as recessoes que comecaram na economia brasileira (2001, 2003 e 2014-2016)?

## Resposta curta

Sim, em parte. Com a mesma mascara de 48 meses da versao 2 e a validacao leave-one-episode-out, o indice composto sobe de AUC 0.463 no horizonte de 24 a 48 meses para 0.675 no horizonte de 12 a 24 meses, com acerto de 0.564 e alarme falso de 0.116. O logit fica em 0.507, praticamente o acaso. O probit fica em 0.543, um pouco abaixo dos 0.571 que tinha em 24 a 48 meses. A melhora aparece no indice composto, nao em todos os modelos. E nenhum modelo avisou a recessao de 2014-2016 dentro da janela de 12 a 24 meses. Como ha apenas tres episodios domesticos, a evidencia continua pequena.

A mascara principal e a de 48 meses antes de cada episodio externo, igual a da versao 2. A variante de 24 meses tambem foi rodada e esta na tabela.

## Comparacao v2 (24 a 48 meses) x v3 (12 a 24 meses)

| versao | horizonte | mascara | validacao | modelo | auc | acerto | alarme_falso | meses_avaliados | meses_positivos |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v2 | 24-48m | mascara_48m | LOEO | Indice Composto (Kaminsky-Reinhart) | 0.463 | 0.0 | 0.043 | 162 | 47 |
| v2 | 24-48m | mascara_48m | Expansiva | Indice Composto (Kaminsky-Reinhart) | 0.5 | 0.0 | 0.07 | 111 | 25 |
| v2 | 24-48m | mascara_48m | LOEO | Logit Regularizado (L2) | 0.285 | 0.0 | 0.017 | 162 | 47 |
| v2 | 24-48m | mascara_48m | Expansiva | Logit Regularizado (L2) | 0.135 | 0.0 | 0.244 | 111 | 25 |
| v2 | 24-48m | mascara_48m | LOEO | Probit | 0.571 | 0.362 | 0.026 | 162 | 47 |
| v2 | 24-48m | mascara_48m | Expansiva | Probit | 0.209 | 0.0 | 0.081 | 111 | 25 |
| v3 | 12-24m | mascara_48m | LOEO | Indice Composto (Kaminsky-Reinhart) | 0.675 | 0.564 | 0.116 | 186 | 39 |
| v3 | 12-24m | mascara_48m | Expansiva | Indice Composto (Kaminsky-Reinhart) | 0.619 | 0.0 | 0.066 | 135 | 13 |
| v3 | 12-24m | mascara_48m | LOEO | Logit Regularizado (L2) | 0.507 | 0.154 | 0.203 | 192 | 39 |
| v3 | 12-24m | mascara_48m | Expansiva | Logit Regularizado (L2) | 0.602 | 0.0 | 0.289 | 141 | 13 |
| v3 | 12-24m | mascara_48m | LOEO | Probit | 0.543 | 0.308 | 0.137 | 192 | 39 |
| v3 | 12-24m | mascara_48m | Expansiva | Probit | 0.258 | 0.0 | 0.141 | 141 | 13 |
| v3 | 12-24m | mascara_24m | LOEO | Indice Composto (Kaminsky-Reinhart) | 0.703 | 0.564 | 0.062 | 231 | 39 |
| v3 | 12-24m | mascara_24m | Expansiva | Indice Composto (Kaminsky-Reinhart) | 0.255 | 0.0 | 0.042 | 180 | 13 |
| v3 | 12-24m | mascara_24m | LOEO | Logit Regularizado (L2) | 0.585 | 0.154 | 0.113 | 243 | 39 |
| v3 | 12-24m | mascara_24m | Expansiva | Logit Regularizado (L2) | 0.706 | 0.0 | 0.196 | 192 | 13 |
| v3 | 12-24m | mascara_24m | LOEO | Probit | 0.578 | 0.128 | 0.098 | 243 | 39 |
| v3 | 12-24m | mascara_24m | Expansiva | Probit | 0.358 | 0.0 | 0.106 | 192 | 13 |
| v3-reestimativa | 24-48m | mascara_48m | LOEO | Indice Composto (Kaminsky-Reinhart) | 0.463 | 0.0 | 0.043 | 162 | 47 |
| v3-reestimativa | 24-48m | mascara_48m | Expansiva | Indice Composto (Kaminsky-Reinhart) | 0.5 | 0.0 | 0.07 | 111 | 25 |
| v3-reestimativa | 24-48m | mascara_48m | LOEO | Logit Regularizado (L2) | 0.285 | 0.0 | 0.017 | 162 | 47 |
| v3-reestimativa | 24-48m | mascara_48m | Expansiva | Logit Regularizado (L2) | 0.135 | 0.0 | 0.244 | 111 | 25 |
| v3-reestimativa | 24-48m | mascara_48m | LOEO | Probit | 0.571 | 0.362 | 0.026 | 162 | 47 |
| v3-reestimativa | 24-48m | mascara_48m | Expansiva | Probit | 0.209 | 0.0 | 0.081 | 111 | 25 |

## Antecedencia por recessao domestica

Para o horizonte de 12 a 24 meses, a busca do primeiro sinal sustentado foi feita entre 12 e 24 meses antes do inicio. Para 24 a 48 meses, a busca foi de 1 a 48 meses antes, como na versao 2.

| mascara | horizonte | modelo | janela_busca | recessao | sinalizou | antecedencia_meses | meses_com_previsao | pico |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| mascara_48m | 12-24m | Indice Composto (Kaminsky-Reinhart) | 12-24 meses antes | 2001 | SIM | 23.0 | 13 | N/D |
| mascara_48m | 12-24m | Indice Composto (Kaminsky-Reinhart) | 12-24 meses antes | 2003 | SIM | 20.0 | 13 | N/D |
| mascara_48m | 12-24m | Indice Composto (Kaminsky-Reinhart) | 12-24 meses antes | 2014-2016 | NAO | N/D | 13 | 0.0 |
| mascara_48m | 12-24m | Logit Regularizado (L2) | 12-24 meses antes | 2001 | SIM | 20.0 | 13 | N/D |
| mascara_48m | 12-24m | Logit Regularizado (L2) | 12-24 meses antes | 2003 | NAO | N/D | 13 | 0.239 |
| mascara_48m | 12-24m | Logit Regularizado (L2) | 12-24 meses antes | 2014-2016 | NAO | N/D | 13 | 0.128 |
| mascara_48m | 12-24m | Probit | 12-24 meses antes | 2001 | SIM | 21.0 | 13 | N/D |
| mascara_48m | 12-24m | Probit | 12-24 meses antes | 2003 | SIM | 21.0 | 13 | N/D |
| mascara_48m | 12-24m | Probit | 12-24 meses antes | 2014-2016 | NAO | N/D | 13 | 0.013 |
| mascara_48m | 24-48m | Indice Composto (Kaminsky-Reinhart) | 1-48 meses antes | 2001 | NAO | N/D | 24 | 0.162 |
| mascara_48m | 24-48m | Indice Composto (Kaminsky-Reinhart) | 1-48 meses antes | 2003 | NAO | N/D | 45 | 0.162 |
| mascara_48m | 24-48m | Indice Composto (Kaminsky-Reinhart) | 1-48 meses antes | 2014-2016 | NAO | N/D | 48 | 0.112 |
| mascara_48m | 24-48m | Logit Regularizado (L2) | 1-48 meses antes | 2001 | NAO | N/D | 24 | 0.193 |
| mascara_48m | 24-48m | Logit Regularizado (L2) | 1-48 meses antes | 2003 | NAO | N/D | 45 | 0.285 |
| mascara_48m | 24-48m | Logit Regularizado (L2) | 1-48 meses antes | 2014-2016 | NAO | N/D | 48 | 0.08 |
| mascara_48m | 24-48m | Probit | 1-48 meses antes | 2001 | SIM | 23.0 | 24 | N/D |
| mascara_48m | 24-48m | Probit | 1-48 meses antes | 2003 | SIM | 44.0 | 45 | N/D |
| mascara_48m | 24-48m | Probit | 1-48 meses antes | 2014-2016 | NAO | N/D | 48 | 0.0 |
| mascara_24m | 12-24m | Indice Composto (Kaminsky-Reinhart) | 12-24 meses antes | 2001 | SIM | 23.0 | 13 | N/D |
| mascara_24m | 12-24m | Indice Composto (Kaminsky-Reinhart) | 12-24 meses antes | 2003 | SIM | 20.0 | 13 | N/D |
| mascara_24m | 12-24m | Indice Composto (Kaminsky-Reinhart) | 12-24 meses antes | 2014-2016 | NAO | N/D | 13 | 0.0 |
| mascara_24m | 12-24m | Logit Regularizado (L2) | 12-24 meses antes | 2001 | SIM | 20.0 | 13 | N/D |
| mascara_24m | 12-24m | Logit Regularizado (L2) | 12-24 meses antes | 2003 | NAO | N/D | 13 | 0.251 |
| mascara_24m | 12-24m | Logit Regularizado (L2) | 12-24 meses antes | 2014-2016 | NAO | N/D | 13 | 0.124 |
| mascara_24m | 12-24m | Probit | 12-24 meses antes | 2001 | SIM | 20.0 | 13 | N/D |
| mascara_24m | 12-24m | Probit | 12-24 meses antes | 2003 | NAO | N/D | 13 | 0.07 |
| mascara_24m | 12-24m | Probit | 12-24 meses antes | 2014-2016 | NAO | N/D | 13 | 0.013 |
| mascara_24m | 24-48m | Indice Composto (Kaminsky-Reinhart) | 1-48 meses antes | 2001 | NAO | N/D | 24 | 0.131 |
| mascara_24m | 24-48m | Indice Composto (Kaminsky-Reinhart) | 1-48 meses antes | 2003 | NAO | N/D | 45 | 0.131 |
| mascara_24m | 24-48m | Indice Composto (Kaminsky-Reinhart) | 1-48 meses antes | 2014-2016 | NAO | N/D | 48 | 0.159 |
| mascara_24m | 24-48m | Logit Regularizado (L2) | 1-48 meses antes | 2001 | NAO | N/D | 24 | 0.026 |
| mascara_24m | 24-48m | Logit Regularizado (L2) | 1-48 meses antes | 2003 | NAO | N/D | 45 | 0.327 |
| mascara_24m | 24-48m | Logit Regularizado (L2) | 1-48 meses antes | 2014-2016 | NAO | N/D | 48 | 0.059 |
| mascara_24m | 24-48m | Probit | 1-48 meses antes | 2001 | SIM | 23.0 | 24 | N/D |
| mascara_24m | 24-48m | Probit | 1-48 meses antes | 2003 | SIM | 44.0 | 45 | N/D |
| mascara_24m | 24-48m | Probit | 1-48 meses antes | 2014-2016 | NAO | N/D | 48 | 0.0 |

## Indicadores mais relevantes no horizonte de 12 a 24 meses

O AUC e calculado sobre todos os meses avaliaveis, com a mascara de 48 meses. As colunas de dobra mostram o AUC quando cada episodio domestico fica de fora. "Estavel" quer dizer AUC acima de 0,50 nas tres dobras.

| rotulo | auc_12_24_todos_meses | auc_12_24_mascara_24m | auc_24_48_todos_meses | auc_dobra_sem_2001 | auc_dobra_sem_2003 | auc_dobra_sem_2014_2016 | estavel_acima_acaso_nas_3_dobras | ultimo_valor | percentil_risco_atual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Conta corrente 12m (% PIB) | 0.862 | 0.892 | 0.69 | 0.712 | 0.707 | 0.99 | sim | -2.34 | 47.1 |
| Depreciacao cambial PTAX em 12m (%) | 0.801 | 0.826 | 0.37 | 0.737 | 0.787 | 0.833 | sim | 6.059 | 50.4 |
| Variacao em 12m dos termos de troca (%) | 0.731 | 0.748 | 0.362 | 0.734 | 0.755 | 0.735 | sim | 0.229 | 52.6 |
| Nivel do juro basico EUA (% a.a.) | 0.718 | 0.679 | 0.662 | 0.482 | 0.513 | 0.785 | nao | 3.88 | 63.4 |
| Juro real Selic ex-post (% a.a.) | 0.692 | 0.648 | 0.732 | 0.272 | 0.244 | 0.901 | nao | 8.428 | 61.8 |
| Variacao em 12m da inadimplencia total (p.p.) | 0.682 | 0.592 | N/D | 0.682 | 0.682 | N/D | nao | 0.92 | 96.0 |
| Curva de juros EUA 10A-3M (p.p.) | 0.66 | 0.608 | 0.609 | 0.625 | 0.623 | 0.549 | sim | 0.673 | 66.3 |
| Variacao em 24m do endividamento das familias (p.p.) | 0.654 | 0.711 | 0.785 | 0.654 | 0.654 | N/D | nao | 1.88 | 40.5 |
| Curva de juros EUA 10A-2A (p.p.) | 0.654 | 0.589 | 0.561 | 0.585 | 0.55 | 0.565 | sim | 0.288 | 69.5 |
| Spread de credito corporativo EUA Baa-10A (p.p.) | 0.612 | 0.656 | 0.472 | 0.811 | 0.862 | 0.585 | sim | 1.54 | 8.9 |
| IBC-Br variacao em 12m (%) | 0.609 | 0.588 | 0.215 | 0.609 | 0.609 | N/D | nao | 1.005 | 67.5 |
| Producao industrial variacao em 12m (%) | 0.609 | 0.62 | 0.298 | 0.609 | 0.609 | N/D | nao | -2.788 | 77.3 |

Os sinais mais consistentes em 12 a 24 meses sao externos e cambiais: o saldo em conta corrente, a depreciacao do cambio em 12 meses e a variacao dos termos de troca. Os tres ficam acima do acaso nas tres dobras.

## O papel do endividamento das familias

A serie de endividamento das familias comeca em 2005. Por isso ela nao pode ser avaliada antes das recessoes de 2001 e de 2003, e a evidencia sobre ela vem apenas da recessao de 2014-2016.

| indicador | rotulo | inicio_serie | auc_12-24m_mascara_48m | meses_12-24m_mascara_48m | positivos_12-24m_mascara_48m | auc_24-48m_mascara_48m | meses_24-48m_mascara_48m | positivos_24-48m_mascara_48m | auc_12-24m_mascara_24m | meses_12-24m_mascara_24m | positivos_12-24m_mascara_24m | auc_24-48m_mascara_24m | meses_24-48m_mascara_24m | positivos_24-48m_mascara_24m | ultima_data | ultimo_valor | percentil_atual | maximo_historico |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| endividamento_fam_nivel | Endividamento das familias (% renda) | 2005-03 | 0.3 | 135 | 13 | 0.14 | 111 | 25 | 0.373 | 178 | 13 | 0.24 | 154 | 25 | 2026-11 | 50.02 | 99.6 | 50.07 |
| endividamento_fam_var24m | Variacao em 24m do endividamento das familias (p.p.) | 2007-03 | 0.654 | 135 | 13 | 0.785 | 111 | 25 | 0.711 | 159 | 13 | 0.832 | 135 | 25 | 2026-11 | 1.88 | 40.5 | 10.68 |
| comprometimento_renda_fam | Comprometimento de renda das familias (%) | 2005-05 | 0.549 | 135 | 13 | 0.629 | 111 | 25 | 0.629 | 176 | 13 | 0.686 | 152 | 25 | 2026-11 | 29.02 | 100.0 | 29.02 |

Trajetoria antes de cada recessao domestica (valores observados):

| recessao | meses_antes | data | endividamento_familias | comprometimento_renda_fam | endividamento_var24m |
| --- | --- | --- | --- | --- | --- |
| 2001 | 48 | 1997-04 | N/D | N/D | N/D |
| 2001 | 36 | 1998-04 | N/D | N/D | N/D |
| 2001 | 24 | 1999-04 | N/D | N/D | N/D |
| 2001 | 18 | 1999-10 | N/D | N/D | N/D |
| 2001 | 12 | 2000-04 | N/D | N/D | N/D |
| 2001 | 6 | 2000-10 | N/D | N/D | N/D |
| 2001 | 0 | 2001-04 | N/D | N/D | N/D |
| 2003 | 48 | 1999-01 | N/D | N/D | N/D |
| 2003 | 36 | 2000-01 | N/D | N/D | N/D |
| 2003 | 24 | 2001-01 | N/D | N/D | N/D |
| 2003 | 18 | 2001-07 | N/D | N/D | N/D |
| 2003 | 12 | 2002-01 | N/D | N/D | N/D |
| 2003 | 6 | 2002-07 | N/D | N/D | N/D |
| 2003 | 0 | 2003-01 | N/D | N/D | N/D |
| 2014-2016 | 48 | 2010-04 | 30.7 | 22.48 | 4.25 |
| 2014-2016 | 36 | 2011-04 | 34.9 | 23.84 | 7.41 |
| 2014-2016 | 24 | 2012-04 | 36.99 | 24.47 | 6.29 |
| 2014-2016 | 18 | 2012-10 | 37.69 | 23.44 | 4.75 |
| 2014-2016 | 12 | 2013-04 | 38.29 | 22.75 | 3.39 |
| 2014-2016 | 6 | 2013-10 | 38.36 | 22.3 | 1.91 |
| 2014-2016 | 0 | 2014-04 | 38.14 | 22.6 | 1.15 |

Primeiro mes acima do limiar de Kaminsky-Reinhart, nos 48 meses anteriores (referencia dentro da amostra):

| indicador | horizonte_limiar | recessao | limiar_orientado | meses_com_dado | primeiro_mes_acima_limiar | antecedencia_meses | valor_24m_antes | valor_12m_antes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| endividamento_fam_nivel | 12-24m | 2001 | 48.14 | 0 | N/D | N/D | N/D | N/D |
| endividamento_fam_nivel | 12-24m | 2003 | 48.14 | 0 | N/D | N/D | N/D | N/D |
| endividamento_fam_nivel | 12-24m | 2014-2016 | 48.14 | 48 | N/D | N/D | 36.78 | 38.27 |
| endividamento_fam_nivel | 24-48m | 2001 | 41.78 | 0 | N/D | N/D | N/D | N/D |
| endividamento_fam_nivel | 24-48m | 2003 | 41.78 | 0 | N/D | N/D | N/D | N/D |
| endividamento_fam_nivel | 24-48m | 2014-2016 | 41.78 | 48 | N/D | N/D | 36.78 | 38.27 |
| endividamento_fam_var24m | 12-24m | 2001 | 5.359 | 0 | N/D | N/D | N/D | N/D |
| endividamento_fam_var24m | 12-24m | 2003 | 5.359 | 0 | N/D | N/D | N/D | N/D |
| endividamento_fam_var24m | 12-24m | 2014-2016 | 5.359 | 48 | 2011-01 | 39.0 | 6.83 | 4.04 |
| endividamento_fam_var24m | 24-48m | 2001 | 6.525 | 0 | N/D | N/D | N/D | N/D |
| endividamento_fam_var24m | 24-48m | 2003 | 6.525 | 0 | N/D | N/D | N/D | N/D |
| endividamento_fam_var24m | 24-48m | 2014-2016 | 6.525 | 48 | 2011-02 | 38.0 | 6.83 | 4.04 |
| comprometimento_renda_fam | 12-24m | 2001 | 24.389 | 0 | N/D | N/D | N/D | N/D |
| comprometimento_renda_fam | 12-24m | 2003 | 24.389 | 0 | N/D | N/D | N/D | N/D |
| comprometimento_renda_fam | 12-24m | 2014-2016 | 24.389 | 48 | 2011-12 | 28.0 | 24.49 | 23.09 |
| comprometimento_renda_fam | 24-48m | 2001 | 23.88 | 0 | N/D | N/D | N/D | N/D |
| comprometimento_renda_fam | 24-48m | 2003 | 23.88 | 0 | N/D | N/D | N/D | N/D |
| comprometimento_renda_fam | 24-48m | 2014-2016 | 23.88 | 48 | 2011-02 | 38.0 | 24.49 | 23.09 |

Efeito de incluir ou retirar o endividamento das familias nos modelos conjuntos (leave-one-episode-out). O probit usa apenas os cinco primeiros indicadores da lista, entao incluir o endividamento no fim da lista nao muda o probit.

| variante | amostra | horizonte | validacao | modelo | auc | acerto | alarme_falso | meses_avaliados | meses_positivos |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| fixos (v2/v3) | todos os meses avaliaveis | 12-24m | LOEO | Logit Regularizado (L2) | 0.507 | 0.154 | 0.203 | 192 | 39 |
| fixos (v2/v3) | todos os meses avaliaveis | 12-24m | LOEO | Probit | 0.543 | 0.308 | 0.137 | 192 | 39 |
| fixos (v2/v3) | meses desde 2005-03 | 12-24m | LOEO | Logit Regularizado (L2) | 0.446 | 0.0 | 0.213 | 135 | 13 |
| fixos (v2/v3) | meses desde 2005-03 | 12-24m | LOEO | Probit | 0.274 | 0.0 | 0.107 | 135 | 13 |
| fixos (v2/v3) | todos os meses avaliaveis | 24-48m | LOEO | Logit Regularizado (L2) | 0.285 | 0.0 | 0.017 | 162 | 47 |
| fixos (v2/v3) | todos os meses avaliaveis | 24-48m | LOEO | Probit | 0.571 | 0.362 | 0.026 | 162 | 47 |
| fixos (v2/v3) | meses desde 2005-03 | 24-48m | LOEO | Logit Regularizado (L2) | 0.219 | 0.0 | 0.023 | 111 | 25 |
| fixos (v2/v3) | meses desde 2005-03 | 24-48m | LOEO | Probit | 0.326 | 0.0 | 0.0 | 111 | 25 |
| fixos + endividamento familias | todos os meses avaliaveis | 12-24m | LOEO | Logit Regularizado (L2) | 0.597 | 0.205 | 0.229 | 192 | 39 |
| fixos + endividamento familias | todos os meses avaliaveis | 12-24m | LOEO | Probit | 0.543 | 0.308 | 0.137 | 192 | 39 |
| fixos + endividamento familias | meses desde 2005-03 | 12-24m | LOEO | Logit Regularizado (L2) | 0.499 | 0.0 | 0.221 | 135 | 13 |
| fixos + endividamento familias | meses desde 2005-03 | 12-24m | LOEO | Probit | 0.274 | 0.0 | 0.107 | 135 | 13 |
| fixos + endividamento familias | todos os meses avaliaveis | 24-48m | LOEO | Logit Regularizado (L2) | 0.335 | 0.0 | 0.035 | 162 | 47 |
| fixos + endividamento familias | todos os meses avaliaveis | 24-48m | LOEO | Probit | 0.571 | 0.362 | 0.026 | 162 | 47 |
| fixos + endividamento familias | meses desde 2005-03 | 24-48m | LOEO | Logit Regularizado (L2) | 0.333 | 0.0 | 0.047 | 111 | 25 |
| fixos + endividamento familias | meses desde 2005-03 | 24-48m | LOEO | Probit | 0.326 | 0.0 | 0.0 | 111 | 25 |
| fixos sem credito/PIB | todos os meses avaliaveis | 12-24m | LOEO | Logit Regularizado (L2) | 0.599 | 0.205 | 0.255 | 192 | 39 |
| fixos sem credito/PIB | todos os meses avaliaveis | 12-24m | LOEO | Probit | 0.74 | 0.667 | 0.216 | 192 | 39 |
| fixos sem credito/PIB | meses desde 2005-03 | 12-24m | LOEO | Logit Regularizado (L2) | 0.623 | 0.0 | 0.279 | 135 | 13 |
| fixos sem credito/PIB | meses desde 2005-03 | 12-24m | LOEO | Probit | 0.323 | 0.0 | 0.098 | 135 | 13 |
| fixos sem credito/PIB | todos os meses avaliaveis | 24-48m | LOEO | Logit Regularizado (L2) | 0.301 | 0.021 | 0.017 | 162 | 47 |
| fixos sem credito/PIB | todos os meses avaliaveis | 24-48m | LOEO | Probit | 0.481 | 0.0 | 0.061 | 162 | 47 |
| fixos sem credito/PIB | meses desde 2005-03 | 24-48m | LOEO | Logit Regularizado (L2) | 0.243 | 0.0 | 0.023 | 111 | 25 |
| fixos sem credito/PIB | meses desde 2005-03 | 24-48m | LOEO | Probit | 0.262 | 0.0 | 0.081 | 111 | 25 |
| fixos sem credito/PIB + endividamento familias | todos os meses avaliaveis | 12-24m | LOEO | Logit Regularizado (L2) | 0.649 | 0.231 | 0.275 | 192 | 39 |
| fixos sem credito/PIB + endividamento familias | todos os meses avaliaveis | 12-24m | LOEO | Probit | 0.74 | 0.667 | 0.216 | 192 | 39 |
| fixos sem credito/PIB + endividamento familias | meses desde 2005-03 | 12-24m | LOEO | Logit Regularizado (L2) | 0.656 | 0.0 | 0.279 | 135 | 13 |
| fixos sem credito/PIB + endividamento familias | meses desde 2005-03 | 12-24m | LOEO | Probit | 0.323 | 0.0 | 0.098 | 135 | 13 |
| fixos sem credito/PIB + endividamento familias | todos os meses avaliaveis | 24-48m | LOEO | Logit Regularizado (L2) | 0.296 | 0.0 | 0.035 | 162 | 47 |
| fixos sem credito/PIB + endividamento familias | todos os meses avaliaveis | 24-48m | LOEO | Probit | 0.481 | 0.0 | 0.061 | 162 | 47 |
| fixos sem credito/PIB + endividamento familias | meses desde 2005-03 | 24-48m | LOEO | Logit Regularizado (L2) | 0.255 | 0.0 | 0.047 | 111 | 25 |
| fixos sem credito/PIB + endividamento familias | meses desde 2005-03 | 24-48m | LOEO | Probit | 0.262 | 0.0 | 0.081 | 111 | 25 |

## Leitura de dezembro de 2026

| horizonte | modelo | data | leitura_modelo_final | leitura_expansiva | limiar | acima_do_limiar |
| --- | --- | --- | --- | --- | --- | --- |
| 12-24m | Indice Composto (Kaminsky-Reinhart) | 2026-12 | 0.054 | 0.053 | 0.35 | nao |
| 12-24m | Logit Regularizado (L2) | 2026-12 | 0.224 | 0.229 | 0.5 | nao |
| 12-24m | Probit | 2026-12 | 0.03 | 0.031 | 0.3 | nao |
| 24-48m | Indice Composto (Kaminsky-Reinhart) | 2026-12 | 0.094 | 0.0 | 0.35 | nao |
| 24-48m | Logit Regularizado (L2) | 2026-12 | 0.341 | 0.369 | 0.5 | nao |
| 24-48m | Probit | 2026-12 | 0.204 | 0.212 | 0.3 | nao |

## Limites

Ha somente tres recessoes de origem domestica, e a serie de endividamento das familias cobre apenas uma delas. Os resultados servem como indicio, nao como prova. A escolha dos episodios domesticos (2001, 2003 e 2014-2016) e uma classificacao adotada na versao 2.

## Graficos (preto e cinza)

- graficos/01_modelos_12_24.png
- graficos/02_comparacao_v2_v3.png
- graficos/03_indicadores_12_24.png
- graficos/04_endividamento_familias.png
- graficos/05_leitura_atual.png
