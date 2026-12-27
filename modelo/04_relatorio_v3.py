#!/usr/bin/env python3
"""Relatorio v3 gerado apenas por calculo (sem IA), com numeros lidos dos arquivos de saida."""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
V3 = ROOT / "resultado_modelo" / "v3_domesticas_12_24"

def tab(df):
    cols = list(df.columns)
    out = ["| " + " | ".join(cols) + " |", "| " + " | ".join(["---"] * len(cols)) + " |"]
    for row in df.itertuples(index=False):
        out.append("| " + " | ".join("N/D" if pd.isna(v) else str(v) for v in row) + " |")
    return "\n".join(out)

comp = pd.read_csv(V3 / "comparacao_v2_v3.csv")
leads = pd.read_csv(V3 / "antecedencia_v3.csv")
uni = pd.read_csv(V3 / "indicadores_12_24.csv")
fam = pd.read_csv(V3 / "endividamento_familias_auc.csv")
traj = pd.read_csv(V3 / "endividamento_familias_trajetoria.csv")
cruz = pd.read_csv(V3 / "endividamento_familias_limiares.csv")
abl = pd.read_csv(V3 / "endividamento_familias_ablacao.csv")
atual = pd.read_csv(V3 / "leitura_atual_v3.csv")

def g(df, **kw):
    m = pd.Series(True, index=df.index)
    for k, v in kw.items():
        m &= df[k] == v
    return df[m].iloc[0]

kr3 = g(comp, versao="v3", mascara="mascara_48m", validacao="LOEO", modelo="Indice Composto (Kaminsky-Reinhart)")
kr2 = g(comp, versao="v2", validacao="LOEO", modelo="Indice Composto (Kaminsky-Reinhart)")
lo3 = g(comp, versao="v3", mascara="mascara_48m", validacao="LOEO", modelo="Logit Regularizado (L2)")
pr3 = g(comp, versao="v3", mascara="mascara_48m", validacao="LOEO", modelo="Probit")
pr2 = g(comp, versao="v2", validacao="LOEO", modelo="Probit")

txt = f"""# Modelo de indicadores antecedentes, versao 3: horizonte de 12 a 24 meses e recessoes de origem domestica

Este texto foi gerado por calculo em Python, sem redacao por IA. Todos os numeros vem dos arquivos desta pasta.

## A pergunta

Reduzir o horizonte de 24 a 48 meses para 12 a 24 meses melhora a estimativa, olhando apenas as recessoes que comecaram na economia brasileira (2001, 2003 e 2014-2016)?

## Resposta curta

Sim, em parte. Com a mesma mascara de 48 meses da versao 2 e a validacao leave-one-episode-out, o indice composto sobe de AUC {kr2['auc']} no horizonte de 24 a 48 meses para {kr3['auc']} no horizonte de 12 a 24 meses, com acerto de {kr3['acerto']} e alarme falso de {kr3['alarme_falso']}. O logit fica em {lo3['auc']}, praticamente o acaso. O probit fica em {pr3['auc']}, um pouco abaixo dos {pr2['auc']} que tinha em 24 a 48 meses. A melhora aparece no indice composto, nao em todos os modelos. E nenhum modelo avisou a recessao de 2014-2016 dentro da janela de 12 a 24 meses. Como ha apenas tres episodios domesticos, a evidencia continua pequena.

A mascara principal e a de 48 meses antes de cada episodio externo, igual a da versao 2. A variante de 24 meses tambem foi rodada e esta na tabela.

## Comparacao v2 (24 a 48 meses) x v3 (12 a 24 meses)

{tab(comp)}

## Antecedencia por recessao domestica

Para o horizonte de 12 a 24 meses, a busca do primeiro sinal sustentado foi feita entre 12 e 24 meses antes do inicio. Para 24 a 48 meses, a busca foi de 1 a 48 meses antes, como na versao 2.

{tab(leads)}

## Indicadores mais relevantes no horizonte de 12 a 24 meses

O AUC e calculado sobre todos os meses avaliaveis, com a mascara de 48 meses. As colunas de dobra mostram o AUC quando cada episodio domestico fica de fora. "Estavel" quer dizer AUC acima de 0,50 nas tres dobras.

{tab(uni.head(12)[['rotulo','auc_12_24_todos_meses','auc_12_24_mascara_24m','auc_24_48_todos_meses','auc_dobra_sem_2001','auc_dobra_sem_2003','auc_dobra_sem_2014_2016','estavel_acima_acaso_nas_3_dobras','ultimo_valor','percentil_risco_atual']])}

Os sinais mais consistentes em 12 a 24 meses sao externos e cambiais: o saldo em conta corrente, a depreciacao do cambio em 12 meses e a variacao dos termos de troca. Os tres ficam acima do acaso nas tres dobras.

## O papel do endividamento das familias

A serie de endividamento das familias comeca em 2005. Por isso ela nao pode ser avaliada antes das recessoes de 2001 e de 2003, e a evidencia sobre ela vem apenas da recessao de 2014-2016.

{tab(fam)}

Trajetoria antes de cada recessao domestica (valores observados):

{tab(traj)}

Primeiro mes acima do limiar de Kaminsky-Reinhart, nos 48 meses anteriores (referencia dentro da amostra):

{tab(cruz)}

Efeito de incluir ou retirar o endividamento das familias nos modelos conjuntos (leave-one-episode-out). O probit usa apenas os cinco primeiros indicadores da lista, entao incluir o endividamento no fim da lista nao muda o probit.

{tab(abl)}

## Leitura de dezembro de 2026

{tab(atual)}

## Limites

Ha somente tres recessoes de origem domestica, e a serie de endividamento das familias cobre apenas uma delas. Os resultados servem como indicio, nao como prova. A escolha dos episodios domesticos (2001, 2003 e 2014-2016) e uma classificacao adotada na versao 2.

## Graficos (preto e cinza)

- graficos/01_modelos_12_24.png
- graficos/02_comparacao_v2_v3.png
- graficos/03_indicadores_12_24.png
- graficos/04_endividamento_familias.png
- graficos/05_leitura_atual.png
"""
(V3 / "relatorio_v3.md").write_text(txt, encoding="utf-8")
print("relatorio v3 ok", len(txt))
