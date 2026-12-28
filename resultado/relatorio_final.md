# Relatório do ciclo de melhoria do prompt de coleta de estudos

Atualizado em 28/12/2026 11:31 (horário de Brasília). Em andamento; o ciclo segue até a meta ou até o teto de minutos do GitHub.

Meta pedida: nota mínima 9,5 e média 9,9 em cada área. A meta não é informada aos avaliadores.

## Versão vigente: v082_MATRIZ

A versão v082_MATRIZ superou a anterior em comparação pareada às cegas (ganho acima de 0,17 com pelo menos 12 pares válidos).

Arquivos da melhor versão: resultado/melhor_versao.txt e resultado/melhor_versao.docx.

Notas da vigente: 94 avaliadores válidos capazes de ler o texto inteiro (fronteira: 26); fonte: completa_v082_MATRIZ.

| Área | Descrição | n | média | mediana | mínima | n fronteira | média fronteira | mínima fronteira |
|---|---|---|---|---|---|---|---|---|
| A1 | definicao do evento e horizontes 24-48 meses | 94 | 9,32 | 9,50 | 8,50 | 26 | 9,19 | 8,50 |
| A2 | macro e ciclos | 94 | 8,67 | 9,00 | 7,00 | 26 | 8,44 | 7,00 |
| A3 | monetaria, credito e financeiro | 94 | 8,85 | 9,00 | 7,40 | 26 | 8,64 | 7,40 |
| A4 | fiscal e divida | 94 | 8,95 | 9,00 | 7,00 | 26 | 8,73 | 7,00 |
| A5 | externo, cambio e commodities | 94 | 8,79 | 8,80 | 7,00 | 26 | 8,65 | 7,50 |
| A6 | empresas, familias e emprego | 94 | 8,83 | 9,00 | 6,50 | 26 | 8,64 | 6,80 |
| A7 | politica e instituicoes | 94 | 8,93 | 9,00 | 6,00 | 26 | 8,79 | 6,50 |
| A8 | econometria e validacao | 94 | 8,93 | 9,00 | 7,00 | 26 | 8,69 | 7,00 |
| A9 | estrategia de busca e cobertura 200+ | 94 | 8,68 | 8,70 | 6,00 | 26 | 8,60 | 6,00 |
| A10 | integridade das fontes e clareza de execucao | 94 | 9,08 | 9,00 | 7,00 | 26 | 8,86 | 7,00 |
| Todas | todas as notas | 94 | 8,90 | 9,00 | 6,00 | 26 | | |

Meta atingida com todos os válidos: não.

## Comparações pareadas às cegas (candidata contra vigente, mesmos avaliadores, ordem alternada)

Regra de troca: ganho pareado médio por avaliador acima do ruído medido (0,17), com pelo menos 12 pares válidos nas duas pontas e a mesma regra de validade.

| Ciclo | Estratégia | Gerador | Candidata | Pares | Média vigente | Média candidata | Ganho pareado | Resultado |
|---|---|---|---|---|---|---|---|---|
| 1 | S1 | tokenharbor:deepseek-v4-flash:free | rejeitada | - | - | - | - | candidata rejeitada na validação |
| 2 | S2 | cohere:command-a-03-2025 | rejeitada | - | - | - | - | candidata rejeitada na validação |
| 3 | S3 | zai:glm-4.7-flash | c003_S3 | 18 | 8,02 | 7,43 | -0,59 | vigente mantida (encerrada com os pares validos; regolo sem cota) |
| 4 | S4 | gemini:gemini-3-flash-preview | rejeitada | - | - | - | - | candidata rejeitada na validação |
| 5 | S5 | requesty:google/gemma-4-31b-it | rejeitada | - | - | - | - | candidata rejeitada na validação |
| 6 | S6 | cohere:command-a-plus-05-2026 | c006_S6 | 18 | 7,89 | 7,56 | -0,33 | vigente mantida |
| 8 | S7 | requesty:google/gemma-4-31b-it | rejeitada | - | - | - | - | candidata rejeitada na validação |
| 9 | S8 | mistral:ministral-14b-latest | rejeitada | - | - | - | - | candidata rejeitada na validação |
| 10 | S1 | tokenharbor:deepseek-v4.1-flash:free | c010_S1 | 15 | 8,04 | 7,59 | -0,44 | vigente mantida (encerrada com os pares validos; pendentes sem cota) |
| 11 | S2 | tokenharbor:deepseek-v4-flash:free | rejeitada | - | - | - | - | candidata rejeitada na validação |
| 12 | S3 | orcarouter:z-ai/glm-5.3-flash-free | rejeitada | - | - | - | - | candidata rejeitada na validação |
| 13 | S4 | requesty:google/gemma-4-31b-it | rejeitada | - | - | - | - | candidata rejeitada na validação |
| 14 | S5 | gemini:gemini-3-flash-preview | rejeitada | - | - | - | - | candidata rejeitada na validação |
| 15 | S6 | sealion:aisingapore/Qwen-SEA-LION-v5-397B-A17B-Plus-NVFP4 | c015_S6 | 8 | 7,91 | 8,51 | 0,59 | vigente mantida (pares insuficientes) (encerrada com os pares validos; pendentes sem cota) |
| 16 | S7 | tokenharbor:deepseek-v4-flash:free | rejeitada | - | - | - | - | candidata rejeitada na validação |
| 17 | S8 | orcarouter:z-ai/glm-5.3-flash-free | rejeitada | - | - | - | - | candidata rejeitada na validação |
| 18 | S1 | requesty:google/gemma-4-31b-it | c018_S1 | 11 | 8,38 | 8,05 | -0,33 | vigente mantida (pares insuficientes) (encerrada com os pares validos; pendentes sem cota) |
| 19 | S2 | inferaft:deepseek-v4.1-flash | c019_S2 | 24 | 7,69 | 8,16 | 0,47 | candidata venceu e virou vigente |
| 20 | S3 | nvidia:nvidia/nemotron-3.5-super-vl-120b-a12b | rejeitada | - | - | - | - | candidata rejeitada na validação |
| 21 | S4 | gemini:gemini-3.5-flash | c021_S4 | 12 | 8,25 | 8,72 | 0,48 | candidata venceu e virou vigente |
| 22 | S5 | tokenharbor:deepseek-v4-flash:free | c022_S5 | 15 | 7,40 | 8,12 | 0,72 | candidata venceu e virou vigente |
| 23 | S6 | vaaya:deepseek/deepseek-v4.1-flash:free | rejeitada | - | - | - | - | candidata rejeitada na validação |
| 24 | S7 | tokenharbor:deepseek-v4-flash:free | rejeitada | - | - | - | - | candidata rejeitada na validação |
| 25 | S8 | vaaya:deepseek/deepseek-v4.1-flash:free | rejeitada | - | - | - | - | candidata rejeitada na validação |
| 26 | S1 | tokenharbor:deepseek-v4-flash:free | rejeitada | - | - | - | - | candidata rejeitada na validação |
| 27 | S2 | vaaya:deepseek/deepseek-v4.1-flash:free | rejeitada | - | - | - | - | candidata rejeitada na validação |
| 28 | S3 | cohere:command-a-03-2025 | c028_S3 | 9 | 8,11 | 8,39 | 0,28 | vigente mantida (pares insuficientes) (encerrada com os pares validos; pendentes sem cota) |
| 29 | S4 | vaaya:openai/gpt-oss-120b:free | rejeitada | - | - | - | - | candidata rejeitada na validação |
| 30 | S5 | requesty:google/gemma-4-31b-it | c030_S5 | 10 | 8,30 | 8,37 | 0,07 | vigente mantida (pares insuficientes) (encerrada com os pares validos; pendentes sem cota) |
| 31 | S6 | tokenharbor:deepseek-v4.1-flash:free | rejeitada | - | - | - | - | candidata rejeitada na validação |
| 32 | S7 | vaaya:deepseek/deepseek-v4.1-flash:free | rejeitada | - | - | - | - | candidata rejeitada na validação |
| 33 | S8 | orcarouter:z-ai/glm-5.3-flash-free | rejeitada | - | - | - | - | candidata rejeitada na validação |
| 34 | S1 | tokenharbor:deepseek-v4-flash:free | rejeitada | - | - | - | - | candidata rejeitada na validação |
| 35 | S2 | tokenharbor:deepseek-v4-flash:free | rejeitada | - | - | - | - | candidata rejeitada na validação |
| 36 | S3 | orcarouter:deepseek/deepseek-v4.1-flash-1214-free | rejeitada | - | - | - | - | candidata rejeitada na validação |
| 37 | S4 | zai:glm-4.7-flash | c037_S4 | 9 | 8,42 | 8,48 | 0,06 | vigente mantida (pares insuficientes) (encerrada com os pares validos; pendentes sem cota) |
| 38 | S5 | orcarouter:deepseek/deepseek-v4.1-flash-1214-free | rejeitada | - | - | - | - | candidata rejeitada na validação |
| 39 | S6 | tokenharbor:deepseek-v4-flash:free | rejeitada | - | - | - | - | candidata rejeitada na validação |
| 40 | S7 | orcarouter:deepseek/deepseek-v4.1-flash-1214-free | rejeitada | - | - | - | - | candidata rejeitada na validação |
| 41 | S8 | orcarouter:deepseek/deepseek-v4.1-flash-1214-free | rejeitada | - | - | - | - | candidata rejeitada na validação |
| 42 | S1 | mistral:ministral-14b-latest | rejeitada | - | - | - | - | candidata rejeitada na validação |
| 43 | S2 | vaaya:openai/gpt-oss-120b:free | rejeitada | - | - | - | - | candidata rejeitada na validação |
| 44 | S3 | mistral:ministral-14b-latest | rejeitada | - | - | - | - | candidata rejeitada na validação |
| 45 | S4 | vaaya:deepseek/deepseek-v4.1-flash:free | rejeitada | - | - | - | - | candidata rejeitada na validação |
| 46 | S5 | vaaya:openai/gpt-oss-120b:free | rejeitada | - | - | - | - | candidata rejeitada na validação |
| 47 | S6 | requesty:google/gemma-4-31b-it | c047_S6 | 14 | 8,51 | 8,53 | 0,02 | vigente mantida (encerrada com os pares validos; pendentes sem cota) |
| 48 | S7 | tokenharbor:deepseek-v4.1-flash:free | rejeitada | - | - | - | - | candidata rejeitada na validação |
| 49 | S8 | vaaya:deepseek/deepseek-v4.1-flash:free | rejeitada | - | - | - | - | candidata rejeitada na validação |
| 50 | S1 | orcarouter:z-ai/glm-5.3-flash-free | rejeitada | - | - | - | - | candidata rejeitada na validação |
| 51 | S2 | vaaya:deepseek/deepseek-v4.1-flash:free | rejeitada | - | - | - | - | candidata rejeitada na validação |
| 52 | S3 | orcarouter:z-ai/glm-5.3-flash-free | rejeitada | - | - | - | - | candidata rejeitada na validação |
| 53 | S4 | vaaya:deepseek/deepseek-v4.1-flash:free | rejeitada | - | - | - | - | candidata rejeitada na validação |
| 54 | S5 | orcarouter:z-ai/glm-5.3-flash-free | rejeitada | - | - | - | - | candidata rejeitada na validação |
| 55 | S6 | vaaya:deepseek/deepseek-v4.1-flash:free | rejeitada | - | - | - | - | candidata rejeitada na validação |
| 56 | S7 | orcarouter:z-ai/glm-5.3-flash-free | rejeitada | - | - | - | - | candidata rejeitada na validação |
| 57 | S8 | tokenharbor:deepseek-v4-flash:free | c057_S8 | 12 | 8,48 | 8,29 | -0,19 | vigente mantida (encerrada com os pares validos; pendentes sem cota) |
| 58 | S1 | orcarouter:deepseek/deepseek-v4.1-flash-1214-free | rejeitada | - | - | - | - | candidata rejeitada na validação |
| 59 | S2 | tokenharbor:deepseek-v4.1-flash:free | c059_S2 | 9 | 8,42 | 8,17 | -0,24 | vigente mantida (pares insuficientes) (encerrada com os pares validos; pendentes sem cota) |
| 60 | S3 | tokenharbor:deepseek-v4-flash:free | rejeitada | - | - | - | - | candidata rejeitada na validação |
| 61 | S4 | tokenharbor:deepseek-v4-flash:free | rejeitada | - | - | - | - | candidata rejeitada na validação |
| 62 | S5 | orcarouter:deepseek/deepseek-v4.1-flash-1214-free | rejeitada | - | - | - | - | candidata rejeitada na validação |
| 63 | S6 | zai:glm-4.7-flash | c063_S6 | 9 | 7,93 | 8,26 | 0,32 | vigente mantida (pares insuficientes) (encerrada com os pares validos; pendentes sem cota) |
| 64 | S7 | orcarouter:deepseek/deepseek-v4.1-flash-1214-free | c064_S7 | 9 | 8,41 | 8,34 | -0,07 | vigente mantida (pares insuficientes) (encerrada com os pares validos; pendentes sem cota) |
| 65 | S8 | tokenharbor:deepseek-v4-flash:free | rejeitada | - | - | - | - | candidata rejeitada na validação |
| 66 | S1 | regolo:glm5.3 | rejeitada | - | - | - | - | candidata rejeitada na validação |
| 67 | S2 | orcarouter:z-ai/glm-5.3-flash-free | rejeitada | - | - | - | - | candidata rejeitada na validação |
| 68 | S3 | mistral:ministral-14b-latest | rejeitada | - | - | - | - | candidata rejeitada na validação |
| 69 | S4 | sealion:aisingapore/Nemotron-SEA-LION-v4.8-120B-A12B | c069_S4 | 16 | 8,69 | 8,49 | -0,20 | vigente mantida (encerrada pelo limite de tempo da comparacao) |
| 70 | S5 | regolo:gpt-oss-120b | c070_S5 | 16 | 8,68 | 8,21 | -0,47 | vigente mantida (encerrada pelo limite de tempo da comparacao) |
| 71 | S6 | requesty:google/gemma-4-31b-it | c071_S6 | 16 | 8,26 | 8,26 | -0,00 | vigente mantida (encerrada com os pares validos; pendentes sem cota) |
| 72 | S7 | regolo:qwen3.5-122b | c072_S7 | 13 | 8,58 | 8,41 | -0,17 | vigente mantida (encerrada pelo limite de tempo da comparacao) |
| 73 | S8 | sealion:aisingapore/Nemotron-SEA-LION-v4.8-120B-A12B | c073_S8 | 13 | 8,45 | 8,49 | 0,04 | vigente mantida (encerrada com os pares validos; pendentes sem cota) |
| 74 | c063_S6 | reavaliacao | c063_S6 | 56 | 8,81 | 8,85 | 0,03 | reavaliacao de c063_S6: vigente mantida |
| 75 | S1 | regolo:gpt-oss-120b | c075_S1 | 11 | 8,85 | 8,77 | -0,08 | vigente mantida (pares insuficientes) (encerrada pelo limite de tempo da comparacao) |
| 76 | S2 | requesty:google/gemma-4-31b-it | rejeitada | - | - | - | - | candidata rejeitada na validação |
| 77 | S3 | regolo:glm5.3 | rejeitada | - | - | - | - | candidata rejeitada na validação |
| 78 | S4 | tokenharbor:deepseek-v4.1-flash:free | c078_S4 | 11 | 8,93 | 8,82 | -0,10 | vigente mantida (pares insuficientes) (encerrada com os pares validos; pendentes sem cota) |
| 79 | S5 | orcarouter:z-ai/glm-5.3-flash-free | c079_S5 | 8 | 8,87 | 8,80 | -0,07 | vigente mantida (pares insuficientes) (encerrada pelo limite de tempo da comparacao) |
| 80 | S6 | vaaya:openai/gpt-oss-120b:free | c080_S6 | 16 | 8,74 | 8,79 | 0,05 | vigente mantida (encerrada pelo limite de tempo da comparacao) |
| 81 | S7 | nvidia:nvidia/nemotron-3.5-super-vl-120b-a12b | c081_S7 | 49 | 8,70 | 8,48 | -0,21 | vigente mantida apos votos acumulados (49 pares, ganho -0.211, limiar 0.364; alvo de pares atingido) |
| 82 | MATRIZ | cohere:command-a-03-2025 | c082_MATRIZ | 38 | 8,62 | 8,84 | 0,21 | candidata venceu com votos acumulados (38 pares, ganho 0.211, limiar 0.17) e virou vigente |
| 83 | S1 | regolo:glm5.3 | rejeitada | - | - | - | - | candidata rejeitada na validação |
| 84 | S2 | zai:glm-4.7-flash | c084_S2 | 30 | 8,94 | 8,88 | -0,05 | vigente mantida apos votos acumulados (30 pares, ganho -0.053, limiar 0.17; alvo de pares atingido) |
| 85 | S3 | regolo:qwen3.5-122b | rejeitada | - | - | - | - | candidata rejeitada na validação |
| 86 | S4 | sealion:aisingapore/Nemotron-SEA-LION-v4.8-120B-A12B | c086_S4 | 51 | 8,94 | 8,98 | 0,04 | vigente mantida apos votos acumulados (51 pares, ganho 0.039, limiar 0.17; alvo de pares atingido) |
| 87 | S5 | gemini:gemini-3.5-flash | rejeitada | - | - | - | - | candidata rejeitada na validação |
| 88 | S6 | gemini:gemini-3.8-flash | c088_S6 | 52 | 8,88 | 8,87 | -0,01 | vigente mantida apos votos acumulados (52 pares, ganho -0.008, limiar 0.17; alvo de pares atingido) |
| 89 | S7 | sealion:aisingapore/Qwen-SEA-LION-v5-397B-A17B-Plus-NVFP4 | rejeitada | - | - | - | - | candidata rejeitada na validação |
| 90 | S8 | mistral:ministral-14b-latest | rejeitada | - | - | - | - | candidata rejeitada na validação |
| 91 | PACOTE_10 | requesty:google/gemma-4-31b-it | c091_PACOTE_10 | 31 | 8,94 | 8,87 | -0,07 | vigente mantida apos votos acumulados (31 pares, ganho -0.073, limiar 0.177; alvo de pares atingido) |
| 92 | PACOTE_10 | requesty:google/gemma-4-31b-it | c092_PACOTE_10 | 33 | 8,95 | 8,91 | -0,04 | vigente mantida apos votos acumulados (33 pares, ganho -0.042, limiar 0.195; alvo de pares atingido) |

Candidatas rejeitadas na validação:

- ciclo 1 (tokenharbor:deepseek-v4-flash:free, S1): cohere:command-a-03-2025: truncada: falta o marcador final FIM_PROMPT>>>; truncada: nao termina com o fechamento esperado (consolidado ... lacunas); numeros novos (possivelmente inventados): 2024; orcarouter:z-ai/glm-5.3-flash-free: truncada: nao termina com o fechamento esperado (consolidado ... lacunas); perdeu secao obrigatoria: casos sem crise; perdeu secao obrigatoria: metodos e validacao; pe
- ciclo 2 (cohere:command-a-03-2025, S2): orcarouter:deepseek/deepseek-v4.1-flash-1214-free: URL nova: https://doi.org/”);; cohere:command-a-reasoning-08-2025: truncada: nao termina com o fechamento esperado (consolidado ... lacunas); perdeu secao obrigatoria: definicao dos eventos; perdeu secao obrigatoria: meta e cotas; perdeu secao obrigatoria: tabela de extracao; perdeu secao obrigatoria: integridade; perdeu secao obrigatoria: execuca
- ciclo 4 (gemini:gemini-3-flash-preview, S4): gemini:gemini-3-flash-preview: truncada: nao termina com o fechamento esperado (consolidado ... lacunas); perdeu secao obrigatoria: casos sem crise; perdeu secao obrigatoria: deduplicacao; perdeu secao obrigatoria: integridade; perdeu secao obrigatoria: execucao em lotes; perdeu secao obrigatoria: portugues; perdeu secao obrigatoria: ingles; perdeu secao obrigatoria: espanhol; perdeu colunas da ta
- ciclo 5 (requesty:google/gemma-4-31b-it, S5): gemini:gemini-3.5-flash: truncada: nao termina com o fechamento esperado (consolidado ... lacunas); perdeu secao obrigatoria: integridade; URL nova: https://doi.org/").; numeros novos (possivelmente inventados): 33; orcarouter:deepseek/deepseek-v4.1-flash-1214-free: truncada: falta o marcador final FIM_PROMPT>>>; truncada: nao termina com o fechamento esperado (consolidado ... lacunas); perdeu sec
- ciclo 8 (requesty:google/gemma-4-31b-it, S7): gemini:gemini-3.5-flash: truncada: nao termina com o fechamento esperado (consolidado ... lacunas); longa demais (4897 palavras); DOI novo: 10.1016/j.jinteco.2018.01.002").; numeros novos (possivelmente inventados): 002, 01, 10.1016, 2018.01, 2022, 2024, 32, 80; orcarouter:deepseek/deepseek-v4.1-flash-1214-free: truncada: falta o marcador final FIM_PROMPT>>>; truncada: nao termina com o fechamento
- ciclo 9 (mistral:ministral-14b-latest, S8): nvidia:nvidia/nemotron-3.5-super-vl-120b-a12b: truncada: falta o marcador final FIM_PROMPT>>>; truncada: nao termina com o fechamento esperado (consolidado ... lacunas); perdeu secao obrigatoria: deduplicacao; perdeu secao obrigatoria: tabela de extracao; perdeu secao obrigatoria: integridade; perdeu secao obrigatoria: execucao em lotes; perdeu colunas da tabela: id_lote, bloco_principal, blocos_s
- ciclo 11 (tokenharbor:deepseek-v4-flash:free, S2): gemini:gemini-3-flash-preview: truncada: nao termina com o fechamento esperado (consolidado ... lacunas); perdeu secao obrigatoria: definicao dos eventos; perdeu secao obrigatoria: paises comparaveis; perdeu secao obrigatoria: deduplicacao; perdeu secao obrigatoria: integridade; perdeu secao obrigatoria: execucao em lotes; perdeu secao obrigatoria: portugues; perdeu secao obrigatoria: ingles; perd
- ciclo 12 (orcarouter:z-ai/glm-5.3-flash-free, S3): orcarouter:z-ai/glm-5.3-flash-free: truncada: nao termina com o fechamento esperado (consolidado ... lacunas); longa demais (5052 palavras); numeros novos (possivelmente inventados): 0.0, 100, 120, 191, 196, 202, 250, 28
- ciclo 13 (requesty:google/gemma-4-31b-it, S4): gemini:gemini-3.5-flash: truncada: nao termina com o fechamento esperado (consolidado ... lacunas); numeros novos (possivelmente inventados): 33; requesty:google/gemma-4-31b-it: truncada: nao termina com o fechamento esperado (consolidado ... lacunas)
- ciclo 14 (gemini:gemini-3-flash-preview, S5): gemini:gemini-3-flash-preview: truncada: nao termina com o fechamento esperado (consolidado ... lacunas); perdeu secao obrigatoria: integridade; perdeu secao obrigatoria: execucao em lotes; curta demais (1115 palavras contra 2706); numeros novos (possivelmente inventados): 35, 80
- ciclo 16 (tokenharbor:deepseek-v4-flash:free, S7): gemini:gemini-4-hydrogen: truncada: falta o marcador final FIM_PROMPT>>>; truncada: nao termina com o fechamento esperado (consolidado ... lacunas); perdeu secao obrigatoria: titulo; perdeu secao obrigatoria: casos sem crise; perdeu secao obrigatoria: separacao por horizonte; perdeu secao obrigatoria: metodos e validacao; perdeu secao obrigatoria: meta e cotas; perdeu secao obrigatoria: deduplicac
- ciclo 17 (orcarouter:z-ai/glm-5.3-flash-free, S8): gemini:gemini-3.8-flash: truncada: nao termina com o fechamento esperado (consolidado ... lacunas); numeros novos (possivelmente inventados): 01, 14; orcarouter:z-ai/glm-5.3-flash-free: truncada: nao termina com o fechamento esperado (consolidado ... lacunas); perdeu secao obrigatoria: metodos e validacao; perdeu secao obrigatoria: integridade; perdeu secao obrigatoria: ingles; perdeu secao obriga
- ciclo 20 (nvidia:nvidia/nemotron-3.5-super-vl-120b-a12b, S3): regolo:deepseek-v4.1-flash: truncada: falta o marcador final FIM_PROMPT>>>; truncada: nao termina com o fechamento esperado (consolidado ... lacunas); orcarouter:z-ai/glm-5.3-flash-free: truncada: nao termina com o fechamento esperado (consolidado ... lacunas); perdeu secao obrigatoria: tabela de extracao; perdeu secao obrigatoria: portugues; perdeu secao obrigatoria: ingles; perdeu secao obrigato
- ciclo 23 (vaaya:deepseek/deepseek-v4.1-flash:free, S6): orcarouter:deepseek/deepseek-v4.1-flash-1214-free: truncada: nao termina com o fechamento esperado (consolidado ... lacunas); longa demais (4920 palavras); cohere:command-a-reasoning-08-2025: truncada: nao termina com o fechamento esperado (consolidado ... lacunas); perdeu secao obrigatoria: metodos e validacao; perdeu secao obrigatoria: deduplicacao; perdeu secao obrigatoria: tabela de extracao; 
- ciclo 24 (tokenharbor:deepseek-v4-flash:free, S7): cohere:command-a-03-2025: truncada: falta o marcador final FIM_PROMPT>>>; truncada: nao termina com o fechamento esperado (consolidado ... lacunas); perdeu secao obrigatoria: execucao em lotes; orcarouter:z-ai/glm-5.3-flash-free: truncada: nao termina com o fechamento esperado (consolidado ... lacunas); perdeu secao obrigatoria: metodos e validacao; perdeu secao obrigatoria: ingles; perdeu secao o
- ciclo 25 (vaaya:deepseek/deepseek-v4.1-flash:free, S8): orcarouter:deepseek/deepseek-v4.1-flash-1214-free: truncada: falta o marcador final FIM_PROMPT>>>; truncada: nao termina com o fechamento esperado (consolidado ... lacunas); perdeu secao obrigatoria: deduplicacao; perdeu secao obrigatoria: tabela de extracao; perdeu secao obrigatoria: integridade; perdeu secao obrigatoria: execucao em lotes; perdeu colunas da tabela: id_lote, bloco_principal, bloc
- ciclo 26 (tokenharbor:deepseek-v4-flash:free, S1): cohere:command-a-03-2025: truncada: nao termina com o fechamento esperado (consolidado ... lacunas); perdeu secao obrigatoria: deduplicacao; perdeu secao obrigatoria: tabela de extracao; perdeu secao obrigatoria: integridade; perdeu bloco B0; perdeu bloco B1; perdeu bloco B2; perdeu bloco B3; perdeu bloco B4; perdeu bloco B5; perdeu bloco B8; perdeu bloco B9; perdeu bloco B11; perdeu colunas da ta
- ciclo 27 (vaaya:deepseek/deepseek-v4.1-flash:free, S2): orcarouter:deepseek/deepseek-v4.1-flash-1214-free: truncada: falta o marcador final FIM_PROMPT>>>; truncada: nao termina com o fechamento esperado (consolidado ... lacunas); perdeu secao obrigatoria: integridade; perdeu secao obrigatoria: execucao em lotes; cohere:command-a-reasoning-08-2025: truncada: nao termina com o fechamento esperado (consolidado ... lacunas); perdeu secao obrigatoria: defin
- ciclo 29 (vaaya:openai/gpt-oss-120b:free, S4): tokenharbor:deepseek-v4.1-flash:free: truncada: falta o marcador final FIM_PROMPT>>>; truncada: nao termina com o fechamento esperado (consolidado ... lacunas); perdeu secao obrigatoria: execucao em lotes; vaaya:openai/gpt-oss-120b:free: truncada: nao termina com o fechamento esperado (consolidado ... lacunas); perdeu secao obrigatoria: separacao por horizonte; perdeu secao obrigatoria: metodos e 
- ciclo 31 (tokenharbor:deepseek-v4.1-flash:free, S6): mistral:ministral-14b-latest: truncada: nao termina com o fechamento esperado (consolidado ... lacunas); perdeu secao obrigatoria: ponto de partida; perdeu secao obrigatoria: tabela de extracao; perdeu secao obrigatoria: integridade; perdeu bloco B0; perdeu bloco B3; perdeu bloco B4; perdeu bloco B5; perdeu bloco B8; perdeu bloco B9; perdeu bloco B11; perdeu horizonte H1; perdeu colunas da tabela:
- ciclo 32 (vaaya:deepseek/deepseek-v4.1-flash:free, S7): orcarouter:z-ai/glm-5.3-flash-free: truncada: falta o marcador final FIM_PROMPT>>>; truncada: nao termina com o fechamento esperado (consolidado ... lacunas); perdeu secao obrigatoria: separacao por horizonte; perdeu secao obrigatoria: metodos e validacao; perdeu secao obrigatoria: estrategia de busca; perdeu secao obrigatoria: meta e cotas; perdeu secao obrigatoria: deduplicacao; perdeu secao obr
- ciclo 33 (orcarouter:z-ai/glm-5.3-flash-free, S8): orcarouter:z-ai/glm-5.3-flash-free: truncada: nao termina com o fechamento esperado (consolidado ... lacunas); perdeu secao obrigatoria: deduplicacao; perdeu secao obrigatoria: integridade; perdeu secao obrigatoria: ingles; perdeu secao obrigatoria: espanhol; perdeu horizonte H1; perdeu colunas da tabela: bloco_principal, blocos_secundarios, titulo, autores, veiculo, URL; numeros novos (possivelme
- ciclo 34 (tokenharbor:deepseek-v4-flash:free, S1): tokenharbor:deepseek-v4-flash:free: truncada: falta o marcador final FIM_PROMPT>>>; truncada: nao termina com o fechamento esperado (consolidado ... lacunas); perdeu secao obrigatoria: separacao por horizonte; perdeu secao obrigatoria: metodos e validacao; perdeu secao obrigatoria: estrategia de busca; perdeu secao obrigatoria: meta e cotas; perdeu secao obrigatoria: deduplicacao; perdeu secao obr
- ciclo 35 (tokenharbor:deepseek-v4-flash:free, S2): orcarouter:z-ai/glm-5.3-flash-free: truncada: nao termina com o fechamento esperado (consolidado ... lacunas); perdeu secao obrigatoria: integridade; longa demais (6540 palavras); numeros novos (possivelmente inventados): 100, 110, 115, 120, 160, 180, 230, 280; tokenharbor:deepseek-v4-flash:free: truncada: falta o marcador final FIM_PROMPT>>>; truncada: nao termina com o fechamento esperado (conso
- ciclo 36 (orcarouter:deepseek/deepseek-v4.1-flash-1214-free, S3): orcarouter:deepseek/deepseek-v4.1-flash-1214-free: truncada: nao termina com o fechamento esperado (consolidado ... lacunas); perdeu secao obrigatoria: execucao em lotes; perdeu secao obrigatoria: portugues; perdeu secao obrigatoria: ingles; perdeu secao obrigatoria: espanhol
- ciclo 38 (orcarouter:deepseek/deepseek-v4.1-flash-1214-free, S5): tokenharbor:deepseek-v4.1-flash:free: truncada: falta o marcador final FIM_PROMPT>>>; truncada: nao termina com o fechamento esperado (consolidado ... lacunas); perdeu secao obrigatoria: integridade; perdeu secao obrigatoria: execucao em lotes; orcarouter:deepseek/deepseek-v4.1-flash-1214-free: truncada: falta o marcador final FIM_PROMPT>>>; truncada: nao termina com o fechamento esperado (consoli
- ciclo 39 (tokenharbor:deepseek-v4-flash:free, S6): orcarouter:z-ai/glm-5.3-flash-free: truncada: nao termina com o fechamento esperado (consolidado ... lacunas); perdeu secao obrigatoria: deduplicacao; perdeu secao obrigatoria: tabela de extracao; perdeu secao obrigatoria: integridade; perdeu secao obrigatoria: ingles; perdeu secao obrigatoria: espanhol; perdeu horizonte H1; perdeu colunas da tabela: id_lote, bloco_principal, blocos_secundarios, t
- ciclo 40 (orcarouter:deepseek/deepseek-v4.1-flash-1214-free, S7): orcarouter:deepseek/deepseek-v4.1-flash-1214-free: truncada: falta o marcador final FIM_PROMPT>>>; truncada: nao termina com o fechamento esperado (consolidado ... lacunas); perdeu secao obrigatoria: integridade; perdeu secao obrigatoria: execucao em lotes; perdeu colunas da tabela: limitacoes, nivel_leitura, grau_evidencia, verificacao_DOI_URL, observacoes
- ciclo 41 (orcarouter:deepseek/deepseek-v4.1-flash-1214-free, S8): zai:glm-4.7-flash: igual a vigente; tokenharbor:deepseek-v4.1-flash:free: truncada: falta o marcador final FIM_PROMPT>>>; truncada: nao termina com o fechamento esperado (consolidado ... lacunas); perdeu secao obrigatoria: meta e cotas; perdeu secao obrigatoria: deduplicacao; perdeu secao obrigatoria: tabela de extracao; perdeu secao obrigatoria: integridade; perdeu secao obrigatoria: execucao em 
- ciclo 42 (mistral:ministral-14b-latest, S1): nvidia:nvidia/nemotron-3.5-super-vl-120b-a12b: truncada: falta o marcador final FIM_PROMPT>>>; truncada: nao termina com o fechamento esperado (consolidado ... lacunas); perdeu secao obrigatoria: separacao por horizonte; perdeu secao obrigatoria: metodos e validacao; perdeu secao obrigatoria: meta e cotas; perdeu secao obrigatoria: deduplicacao; perdeu secao obrigatoria: tabela de extracao; perdeu
- ciclo 43 (vaaya:openai/gpt-oss-120b:free, S2): regolo:deepseek-v4.1-flash: truncada: falta o marcador final FIM_PROMPT>>>; truncada: nao termina com o fechamento esperado (consolidado ... lacunas); perdeu secao obrigatoria: casos sem crise; perdeu secao obrigatoria: metodos e validacao; perdeu secao obrigatoria: meta e cotas; perdeu secao obrigatoria: deduplicacao; perdeu secao obrigatoria: execucao em lotes; perdeu secao obrigatoria: portugue
- ciclo 44 (mistral:ministral-14b-latest, S3): regolo:gpt-oss-120b: truncada: nao termina com o fechamento esperado (consolidado ... lacunas); numeros novos (possivelmente inventados): 11.1, 11.2, 13, 14, 7.1, 7.2, 7.3, 7.4; nvidia:nvidia/nemotron-3.5-super-vl-120b-a12b: truncada: falta o marcador final FIM_PROMPT>>>; truncada: nao termina com o fechamento esperado (consolidado ... lacunas); perdeu secao obrigatoria: meta e cotas; perdeu secao
- ciclo 45 (vaaya:deepseek/deepseek-v4.1-flash:free, S4): vaaya:deepseek/deepseek-v4.1-flash:free: truncada: falta o marcador final FIM_PROMPT>>>; truncada: nao termina com o fechamento esperado (consolidado ... lacunas); perdeu secao obrigatoria: meta e cotas; perdeu secao obrigatoria: deduplicacao; perdeu secao obrigatoria: tabela de extracao; perdeu secao obrigatoria: integridade; perdeu secao obrigatoria: execucao em lotes; perdeu secao obrigatoria: 
- ciclo 46 (vaaya:openai/gpt-oss-120b:free, S5): zai:glm-4.7-flash: igual a vigente; tokenharbor:deepseek-v4.1-flash:free: truncada: nao termina com o fechamento esperado (consolidado ... lacunas); longa demais (5146 palavras); vaaya:openai/gpt-oss-120b:free: truncada: falta o marcador final FIM_PROMPT>>>; truncada: nao termina com o fechamento esperado (consolidado ... lacunas); numeros novos (possivelmente inventados): 100
- ciclo 48 (tokenharbor:deepseek-v4.1-flash:free, S7): mistral:ministral-14b-latest: truncada: nao termina com o fechamento esperado (consolidado ... lacunas); perdeu secao obrigatoria: busca real; perdeu secao obrigatoria: ponto de partida; perdeu secao obrigatoria: deduplicacao; perdeu secao obrigatoria: execucao em lotes; perdeu secao obrigatoria: ingles; perdeu secao obrigatoria: espanhol; perdeu bloco B1; perdeu bloco B2; perdeu bloco B3; perdeu 
- ciclo 49 (vaaya:deepseek/deepseek-v4.1-flash:free, S8): orcarouter:z-ai/glm-5.3-flash-free: truncada: nao termina com o fechamento esperado (consolidado ... lacunas); perdeu secao obrigatoria: tabela de extracao; perdeu secao obrigatoria: ingles; perdeu secao obrigatoria: espanhol; perdeu horizonte H1; perdeu horizonte H2; perdeu colunas da tabela: id_lote, bloco_principal, blocos_secundarios, titulo, autores, veiculo; longa demais (5377 palavras); num
- ciclo 50 (orcarouter:z-ai/glm-5.3-flash-free, S1): orcarouter:z-ai/glm-5.3-flash-free: truncada: nao termina com o fechamento esperado (consolidado ... lacunas); perdeu secao obrigatoria: metodos e validacao; perdeu secao obrigatoria: deduplicacao; perdeu secao obrigatoria: integridade; perdeu horizonte H0; perdeu horizonte H1; perdeu horizonte H2; perdeu horizonte H3; perdeu horizonte HX; perdeu colunas da tabela: blocos_secundarios, titulo, auto
- ciclo 51 (vaaya:deepseek/deepseek-v4.1-flash:free, S2): vaaya:openai/gpt-oss-120b:free: truncada: falta o marcador final FIM_PROMPT>>>; truncada: nao termina com o fechamento esperado (consolidado ... lacunas); perdeu secao obrigatoria: portugues; perdeu secao obrigatoria: ingles; perdeu secao obrigatoria: espanhol; curta demais (2481 palavras contra 4573); numeros novos (possivelmente inventados): 100; tokenharbor:deepseek-v4-flash:free: truncada: fal
- ciclo 52 (orcarouter:z-ai/glm-5.3-flash-free, S3): orcarouter:z-ai/glm-5.3-flash-free: truncada: nao termina com o fechamento esperado (consolidado ... lacunas); perdeu secao obrigatoria: integridade; numeros novos (possivelmente inventados): 100, 120, 1500, 1800, 3500, 4000, 4200
- ciclo 53 (vaaya:deepseek/deepseek-v4.1-flash:free, S4): vaaya:openai/gpt-oss-120b:free: truncada: falta o marcador final FIM_PROMPT>>>; truncada: nao termina com o fechamento esperado (consolidado ... lacunas); perdeu secao obrigatoria: execucao em lotes; numeros novos (possivelmente inventados): 1,2, 1,5, 2,5, 6.1, 6.2, 6.3, 6.4, 80; tokenharbor:deepseek-v4-flash:free: truncada: falta o marcador final FIM_PROMPT>>>; truncada: nao termina com o fechame
- ciclo 54 (orcarouter:z-ai/glm-5.3-flash-free, S5): orcarouter:z-ai/glm-5.3-flash-free: truncada: nao termina com o fechamento esperado (consolidado ... lacunas); perdeu secao obrigatoria: titulo; perdeu secao obrigatoria: papel; perdeu secao obrigatoria: busca real; perdeu secao obrigatoria: ponto de partida; perdeu secao obrigatoria: definicao dos eventos; perdeu secao obrigatoria: paises comparaveis; perdeu secao obrigatoria: casos sem crise; pe
- ciclo 55 (vaaya:deepseek/deepseek-v4.1-flash:free, S6): vaaya:openai/gpt-oss-120b:free: truncada: falta o marcador final FIM_PROMPT>>>; truncada: nao termina com o fechamento esperado (consolidado ... lacunas); perdeu secao obrigatoria: execucao em lotes; numeros novos (possivelmente inventados): 21, 6.1, 6.2, 6.3, 6.4; tokenharbor:deepseek-v4-flash:free: truncada: falta o marcador final FIM_PROMPT>>>; truncada: nao termina com o fechamento esperado (c
- ciclo 56 (orcarouter:z-ai/glm-5.3-flash-free, S7): orcarouter:z-ai/glm-5.3-flash-free: truncada: nao termina com o fechamento esperado (consolidado ... lacunas); perdeu secao obrigatoria: ponto de partida; perdeu secao obrigatoria: metodos e validacao; perdeu secao obrigatoria: tabela de extracao; perdeu secao obrigatoria: integridade; perdeu secao obrigatoria: portugues; perdeu secao obrigatoria: ingles; perdeu secao obrigatoria: espanhol; perdeu
- ciclo 58 (orcarouter:deepseek/deepseek-v4.1-flash-1214-free, S1): orcarouter:deepseek/deepseek-v4.1-flash-1214-free: truncada: nao termina com o fechamento esperado (consolidado ... lacunas)
- ciclo 60 (tokenharbor:deepseek-v4-flash:free, S3): orcarouter:z-ai/glm-5.3-flash-free: truncada: nao termina com o fechamento esperado (consolidado ... lacunas); tokenharbor:deepseek-v4-flash:free: truncada: falta o marcador final FIM_PROMPT>>>; truncada: nao termina com o fechamento esperado (consolidado ... lacunas)
- ciclo 61 (tokenharbor:deepseek-v4-flash:free, S4): nvidia:z-ai/glm-5.3-flash: truncada: falta o marcador final FIM_PROMPT>>>; truncada: nao termina com o fechamento esperado (consolidado ... lacunas); perdeu secao obrigatoria: separacao por horizonte; perdeu secao obrigatoria: metodos e validacao; perdeu secao obrigatoria: meta e cotas; perdeu secao obrigatoria: deduplicacao; perdeu secao obrigatoria: tabela de extracao; perdeu secao obrigatoria: 
- ciclo 62 (orcarouter:deepseek/deepseek-v4.1-flash-1214-free, S5): orcarouter:deepseek/deepseek-v4.1-flash-1214-free: truncada: falta o marcador final FIM_PROMPT>>>; truncada: nao termina com o fechamento esperado (consolidado ... lacunas); perdeu secao obrigatoria: separacao por horizonte; perdeu secao obrigatoria: metodos e validacao; perdeu secao obrigatoria: estrategia de busca; perdeu secao obrigatoria: meta e cotas; perdeu secao obrigatoria: deduplicacao; p
- ciclo 65 (tokenharbor:deepseek-v4-flash:free, S8): nvidia:nvidia/nemotron-3.5-super-vl-120b-a12b: sem prompt na resposta; tokenharbor:deepseek-v4-flash:free: truncada: falta o marcador final FIM_PROMPT>>>; truncada: nao termina com o fechamento esperado (consolidado ... lacunas); perdeu secao obrigatoria: separacao por horizonte; perdeu secao obrigatoria: estrategia de busca; perdeu secao obrigatoria: meta e cotas; perdeu secao obrigatoria: dedupl
- ciclo 66 (regolo:glm5.3, S1): orcarouter:deepseek/deepseek-v4.1-flash-1214-free: truncada: falta o marcador final FIM_PROMPT>>>; truncada: nao termina com o fechamento esperado (consolidado ... lacunas); perdeu secao obrigatoria: integridade; perdeu secao obrigatoria: execucao em lotes; vaaya:deepseek/deepseek-v4.1-flash:free: truncada: falta o marcador final FIM_PROMPT>>>; truncada: nao termina com o fechamento esperado (cons
- ciclo 67 (orcarouter:z-ai/glm-5.3-flash-free, S2): sealion:aisingapore/Nemotron-SEA-LION-v4.8-120B-A12B: igual a vigente; zai:glm-4.7-flash: igual a vigente; orcarouter:z-ai/glm-5.3-flash-free: truncada: nao termina com o fechamento esperado (consolidado ... lacunas); numeros novos (possivelmente inventados): 110, 120, 130, 1410, 150, 230, 245, 260
- ciclo 68 (mistral:ministral-14b-latest, S3): mistral:ministral-14b-latest: truncada: nao termina com o fechamento esperado (consolidado ... lacunas); perdeu secao obrigatoria: busca real; perdeu secao obrigatoria: definicao dos eventos; perdeu secao obrigatoria: deduplicacao; perdeu secao obrigatoria: tabela de extracao; perdeu secao obrigatoria: integridade; perdeu bloco B1; perdeu bloco B2; perdeu bloco B3; perdeu bloco B4; perdeu bloco B5
- ciclo 76 (requesty:google/gemma-4-31b-it, S2): sealion:aisingapore/Qwen-SEA-LION-v5-397B-A17B-Plus-NVFP4: numeros novos (possivelmente inventados): 0,2, 0,25, 0,3, 0,5, 50; tokenharbor:deepseek-v4-flash:free: numeros novos (possivelmente inventados): 0,2, 0,25, 0,3, 0,5, 50; requesty:google/gemma-4-31b-it: numeros novos (possivelmente inventados): 0,2, 0,25, 0,3, 0,5, 50
- ciclo 77 (regolo:glm5.3, S3): mistral:ministral-14b-latest: numeros novos (possivelmente inventados): 100, 50, 80; regolo:qwen3.5-122b: sem prompt na resposta; regolo:glm5.3: sem prompt na resposta
- ciclo 83 (regolo:glm5.3, S1): regolo:glm5.3: sem prompt na resposta
- ciclo 85 (regolo:qwen3.5-122b, S3): regolo:deepseek-v4.1-flash: sem prompt na resposta; regolo:gpt-oss-120b: numeros novos (possivelmente inventados): 11,5, 150, 180, 300, 6,2; regolo:qwen3.5-122b: numeros novos (possivelmente inventados): 10,9, 150, 180, 3,5, 5,3, 50
- ciclo 87 (gemini:gemini-3.5-flash, S5): regolo:gpt-oss-120b: numeros novos (possivelmente inventados): 0,5, 1,5, 1600, 50; gemini:gemini-3.5-flash: numeros novos (possivelmente inventados): 100, 1600, 25000, 300
- ciclo 89 (sealion:aisingapore/Qwen-SEA-LION-v5-397B-A17B-Plus-NVFP4, S7): sealion:aisingapore/Qwen-SEA-LION-v5-397B-A17B-Plus-NVFP4: numeros novos (possivelmente inventados): 100
- ciclo 90 (mistral:ministral-14b-latest, S8): mistral:ministral-14b-latest: longa demais (6572 palavras); numeros novos (possivelmente inventados): 0.05, 0.10, 0.3, 0.4, 0.5, 1.1, 1.2, 1.5

Estratégias já tentadas: ciclo 72: S7 por regolo:qwen3.5-122b; ciclo 73: S8 por sealion:aisingapore/Nemotron-SEA-LION-v4.8-120B-A12B; ciclo 75: S1 por regolo:gpt-oss-120b; ciclo 76: S2 por requesty:google/gemma-4-31b-it; ciclo 77: S3 por regolo:glm5.3; ciclo 78: S4 por tokenharbor:deepseek-v4.1-flash:free; ciclo 79: S5 por orcarouter:z-ai/glm-5.3-flash-free; ciclo 80: S6 por vaaya:openai/gpt-oss-120b:free; ciclo 81: S7 por nvidia:nvidia/nemotron-3.5-super-vl-120b-a12b; ciclo 82: MATRIZ por cohere:command-a-03-2025; ciclo 83: S1 por regolo:glm5.3; ciclo 84: S2 por zai:glm-4.7-flash; ciclo 85: S3 por regolo:qwen3.5-122b; ciclo 86: S4 por sealion:aisingapore/Nemotron-SEA-LION-v4.8-120B-A12B; ciclo 87: S5 por gemini:gemini-3.5-flash; ciclo 88: S6 por gemini:gemini-3.8-flash; ciclo 89: S7 por sealion:aisingapore/Qwen-SEA-LION-v5-397B-A17B-Plus-NVFP4; ciclo 90: S8 por mistral:ministral-14b-latest; ciclo 91: PACOTE_10 por requesty:google/gemma-4-31b-it; ciclo 92: PACOTE_10 por requesty:google/gemma-4-31b-it

## Participantes da vigente (94)

gemini:gemini-3.5-flash-lite, gemini:gemini-flash-lite-latest, openrouter:nvidia/nemotron-3.5-lightning:free, openrouter:openrouter/free, openrouter:liquid/lfm-3-1.7b:free, openrouter:recursive/flint-v1.1:free, openrouter:~recursive/flint-latest:free, openrouter:nvidia/nemotron-3.5-super-vl:free, openrouter:nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free, mistral:ministral-3b-latest, mistral:ministral-8b-latest, mistral:ministral-14b-latest, mistral:codestral-latest, mistral:voxtral-small-latest, mistral:mistral-code-fim-latest, nvidia:poolside/laguna-xs-2.1, nvidia:nvidia/nemotron-3-nano-omni-30b-a3b-reasoning, nvidia:nvidia/nemotron-3.5-lightning-30b-a3b, nvidia:nvidia/nemotron-3.5-super-vl-120b-a12b, zai:glm-4.5-flash, zai:glm-4.7-flash, zai:glm-4.6v-flash, cohere:command-a-03-2025, cohere:command-r7b-12-2024, kilo:upstage/solar-mini-4-5-free, kilo:stealth/glyph-cluster, kilo:kilo-auto/free, kilo:nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free, kilo:nvidia/nemotron-3.5-super-vl:free, kilo:nvidia/nemotron-3.5-lightning:free, kilo:openrouter/free, kilo:liquid/lfm-3-1.7b:free, kilo:particle-ai/particle-1:free, kilo:reflection/beam-contributor, requesty:nvidia/nemotron-3.5-lightning-30b-a3b, requesty:nvidia/nemotron-3-nano-omni-30b-a3b-reasoning, requesty:google/gemma-4-31b-it, meganova:meganova-ai/manta-mini-1.0, meganova:meganova-ai/manta-flash-1.0, meganova:mistralai/Mistral-Small-3.2-24B-Instruct-2506, meganova:BruhzWater/Sapphira-L3.3-70b-0.1, meganova:Steelskull/L3.3-MS-Nevoria-70b, meganova:FallenMerick/MN-Violet-Lotus-12B, tokenharbor:deepseek-v4.1-flash:free, tokenharbor:deepseek-v4-flash:free, tokenharbor:mimo-v2.5:free, tokenharbor:mimo-v2.6-flash:free, vaaya:google/gemma-4-26b-a4b-it:free, typhoon:typhoon-v2.5-30b-a3b-instruct, sealion:aisingapore/Qwen-SEA-LION-v5-27B, sealion:aisingapore/Qwen-SEA-LION-v5-397B-A17B-Plus-NVFP4, sealion:aisingapore/Nemotron-SEA-LION-v4.8-120B-A12B, sealion:aisingapore/Qwen-SEA-LION-v4.5-27B-IT, sealion:aisingapore/Gemma-SEA-LION-v4-27B-IT, regolo:deepseek-v4.1-flash, regolo:gpt-oss-20b, regolo:apertus-70b, regolo:gpt-oss-120b, regolo:mistral-small-4-119b, regolo:gemma4-31b, regolo:qwen3.8-27b, regolo:qwen3.5-122b, regolo:qwen3.5-9b, regolo:glm5.3, crowllm:laguna-xs-2.1:free, crowllm:nemotron-3.5-super-vl-120b-a12b:free, crowllm:glm-5.3-flash:free, crowllm:typhoon-v2.5-30b-a3b-instruct, crowllm:nemotron-3.5-super-vl:free, kado:kado, kenari:glm-4-6v-flash:free, kenari:glm-4-7-flash:free, kenari:laguna-xs-2-1:free, kenari:lfm-3-1-7b:free, grexlabs:deepseek/deepseek-r2:free, dlnew:deepseek/deepseek-v4.1-flash-1214, agnes:agnes-3.0-flash, inferway:qwen/qwen4-35b-a3b-uncensored, inferall:thinkingmachines/inkling-2-mini, inferall:nvidia/nemotron-3.5-super-vl-120b-a12b, inferall:nvidia/nemotron-3-nano-omni-30b-a3b-reasoning, inferall:poolside/laguna-xs-2.1, flopmesh:qwen/qwen2.5-14b-instruct, flopmesh:qwen/qwen3-14b, flopmesh:qwen/qwen3-4b, supertoken:supertoken/DeepSeek-V4-Flash-0731, supertoken:supertoken/MiniMax-M2.7, supertoken:supertoken/deepseek-v4.1-flash, vireonix:auto, flm:auto, apisfreellm:free-ai, blockrun:nvidia/nemotron-3-nano-omni-30b-a3b-reasoning, blockrun:nvidia/nemotron-3.5-lightning, vlmrun:qwen/qwen3.5-0.8b

## Ausentes e motivos (226)

- groq:openai/gpt-oss-120b: contexto pequeno
- groq:qwen/qwen3.8-27b: contexto pequeno
- groq:openai/gpt-oss-20b: contexto pequeno
- groq:openai/gpt-oss-safeguard-20b: incapaz de ler o prompt inteiro: groq gpt-oss-safeguard-20b: limite de 2.000 tokens por minuto; o pedido tem ~5.500
- groq:allam-2-7b: incapaz de ler o prompt inteiro: groq allam-2-7b: contexto de 4.096 tokens; recusa o pedido (reduce the length of the messages)
- gemini:gemini-3.8-flash: outro erro
- gemini:gemini-3.5-flash: ainda nao chamado
- gemini:gemma-4-31b-it: ainda nao chamado
- gemini:gemini-3.1-flash-lite: ainda nao chamado
- gemini:gemini-3-flash-preview: ainda nao chamado
- gemini:gemini-flash-latest: ainda nao chamado
- gemini:gemini-3.1-flash-lite-preview: ainda nao chamado
- gemini:gemini-3.6-flash: ainda nao chamado
- gemini:gemini-3.7-flash: ainda nao chamado
- gemini:gemini-4-hydrogen: ainda nao chamado
- gemini:gemma-4-26b-a4b-it: ainda nao chamado
- gemini:gemini-4-helium: ainda nao chamado
- gemini:gemini-robotics-er-2-preview: ainda nao chamado
- gemini:gemini-helium: ainda nao chamado
- openrouter:google/gemma-4-26b-a4b-it:free: limite de taxa (429)
- openrouter:google/gemma-4-31b-it:free: limite de taxa (429)
- openrouter:z-ai/glm-5.3:free: limite de taxa (429)
- openrouter:~z-ai/glm-latest:free: limite de taxa (429)
- cloudflare:@cf/ibm-granite/granite-4.0-h-micro: ainda nao chamado
- cloudflare:@cf/meta/llama-3.1-8b-instruct-fp8-fast: ainda nao chamado
- cloudflare:@cf/mistral/mistral-7b-instruct-v0.2-lora: ainda nao chamado
- cloudflare:@cf/zai-org/glm-4.7-flash: ainda nao chamado
- cloudflare:@cf/mistralai/mistral-small-3.1-24b-instruct: ainda nao chamado
- cloudflare:@cf/aisingapore/gemma-sea-lion-v4-27b-it: ainda nao chamado
- cloudflare:@cf/google/gemma-4-26b-a4b-it: ainda nao chamado
- cloudflare:@cf/openai/gpt-oss-120b: ainda nao chamado
- cloudflare:@cf/openai/gpt-oss-20b: ainda nao chamado
- cloudflare:@cf/meta/llama-3.3-70b-instruct-fp8-fast: ainda nao chamado
- cloudflare:@cf/meta/llama-4-scout-17b-16e-instruct: ainda nao chamado
- cloudflare:@cf/qwen/qwen3.8-27b: ainda nao chamado
- cloudflare:@cf/qwen/qwen2.5-coder-32b-instruct: ainda nao chamado
- cloudflare:@cf/daily-co/phonellm-mini-alpha-2: ainda nao chamado
- nvidia:nvidia/nemotron-3.5-bolt-e4b: outro erro
- nvidia:stepfun-ai/step-5-preview: outro erro
- nvidia:minimaxai/minimax-m3.1-flash: outro erro
- nvidia:moonshotai/kimi-k3.1-pro: outro erro
- nvidia:thinkingmachines/inkling-2-mini: ainda nao chamado
- nvidia:thinkingmachines/inkling-2-small: ainda nao chamado
- nvidia:qwen/qwen4-35b-a3b: ainda nao chamado
- nvidia:z-ai/glm-5.3-flash: ainda nao chamado
- cohere:c4ai-aya-expanse-32b: limite de taxa (429)
- cohere:command-r-08-2024: limite de taxa (429)
- cohere:command-r-plus-08-2024: limite de taxa (429)
- cohere:command-a-plus-05-2026: limite de taxa (429)
- cohere:command-a-reasoning-08-2025: limite de taxa (429)
- cohere:command-r7b-arabic-02-2025: limite de taxa (429)
- cohere:north-mini-code-1.0: limite de taxa (429)
- cohere:tiny-aya-global: limite de taxa (429)
- cohere:tiny-aya-earth: limite de taxa (429)
- cohere:tiny-aya-fire: limite de taxa (429)
- cohere:tiny-aya-water: limite de taxa (429)
- kilo:recursive/flint-v1.1:free: outro erro
- kilo:~recursive/flint-latest:free: outro erro
- aihorde:koboldcpp/gemma-4-31B-it-heretic: incapaz de ler o prompt inteiro: AI Horde: o pool envia max_context_length=1024; nao le o prompt inteiro (~2.700 palavras)
- aihorde:koboldcpp/gemma-4-E4B-it-Q4_K_M: incapaz de ler o prompt inteiro: AI Horde: o pool envia max_context_length=1024; nao le o prompt inteiro (~2.700 palavras)
- aihorde:koboldcpp/gemma-4-E4B-it: incapaz de ler o prompt inteiro: AI Horde: o pool envia max_context_length=1024; nao le o prompt inteiro (~2.700 palavras)
- aihorde:koboldcpp/Gemma-4-E4B-it-Ultra-Uncensored-Heretic: incapaz de ler o prompt inteiro: AI Horde: o pool envia max_context_length=1024; nao le o prompt inteiro (~2.700 palavras)
- aihorde:koboldcpp/gemma-4-12B-it: incapaz de ler o prompt inteiro: AI Horde: o pool envia max_context_length=1024; nao le o prompt inteiro (~2.700 palavras)
- aihorde:koboldcpp/RPBizkit-Gemma4-v2-26B-A4B: incapaz de ler o prompt inteiro: AI Horde: o pool envia max_context_length=1024; nao le o prompt inteiro (~2.700 palavras)
- aihorde:koboldcpp/Apertus-v1.5-8B: incapaz de ler o prompt inteiro: AI Horde: o pool envia max_context_length=1024; nao le o prompt inteiro (~2.700 palavras)
- aihorde:koboldcpp/Mistral-Nemo-Instruct-2407: incapaz de ler o prompt inteiro: AI Horde: o pool envia max_context_length=1024; nao le o prompt inteiro (~2.700 palavras)
- aihorde:koboldcpp/Llama-3.2-3B-Instruct: incapaz de ler o prompt inteiro: AI Horde: o pool envia max_context_length=1024; nao le o prompt inteiro (~2.700 palavras)
- aihorde:koboldcpp/Qwen 3.5-4B: incapaz de ler o prompt inteiro: AI Horde: o pool envia max_context_length=1024; nao le o prompt inteiro (~2.700 palavras)
- aihorde:koboldcpp/Qwen3-Coder-Next: incapaz de ler o prompt inteiro: AI Horde: o pool envia max_context_length=1024; nao le o prompt inteiro (~2.700 palavras)
- aihorde:Qwen/Qwen3.8-Flash-Next: incapaz de ler o prompt inteiro: AI Horde: o pool envia max_context_length=1024; nao le o prompt inteiro (~2.700 palavras)
- aihorde:koboldcpp/Rocinante-X-12B: incapaz de ler o prompt inteiro: AI Horde: o pool envia max_context_length=1024; nao le o prompt inteiro (~2.700 palavras)
- aihorde:koboldcpp/mini-magnum-12b-v1.1: incapaz de ler o prompt inteiro: AI Horde: o pool envia max_context_length=1024; nao le o prompt inteiro (~2.700 palavras)
- aihorde:koboldcpp/L3-8B-Lunaris-v1.i1-IQ4_XS: incapaz de ler o prompt inteiro: AI Horde: o pool envia max_context_length=1024; nao le o prompt inteiro (~2.700 palavras)
- aihorde:koboldcpp/L3-8B-Stheno-v3.2: incapaz de ler o prompt inteiro: AI Horde: o pool envia max_context_length=1024; nao le o prompt inteiro (~2.700 palavras)
- aihorde:koboldcpp/L3-8B-Stheno-v3.2-Q8_0: incapaz de ler o prompt inteiro: AI Horde: o pool envia max_context_length=1024; nao le o prompt inteiro (~2.700 palavras)
- aihorde:koboldcpp/L3-8B-Stheno-v3.2-SynthRP-r1_Q5_K_M-650: incapaz de ler o prompt inteiro: AI Horde: o pool envia max_context_length=1024; nao le o prompt inteiro (~2.700 palavras)
- aihorde:koboldcpp/Llama-3-Lumimaid-8B-v0.1: incapaz de ler o prompt inteiro: AI Horde: o pool envia max_context_length=1024; nao le o prompt inteiro (~2.700 palavras)
- aihorde:aphrodite/TheDrummer/Skyfall-31B-v4.2: incapaz de ler o prompt inteiro: AI Horde: o pool envia max_context_length=1024; nao le o prompt inteiro (~2.700 palavras)
- aihorde:koboldcpp/Qwen2.5-1.5B-Instruct: incapaz de ler o prompt inteiro: AI Horde: o pool envia max_context_length=1024; nao le o prompt inteiro (~2.700 palavras)
- aihorde:koboldcpp/Inkling-2-Mini: incapaz de ler o prompt inteiro: AI Horde: o pool envia max_context_length=1024; nao le o prompt inteiro (~2.700 palavras)
- aihorde:koboldcpp/debug-Gemma-4-E2B-it-ARA-Abliterated.i1: incapaz de ler o prompt inteiro: AI Horde: o pool envia max_context_length=1024; nao le o prompt inteiro (~2.700 palavras)
- aihorde:koboldcpp/Gemma-3-1B-it-GLM-4.7-Flash-Heretic-Uncensored-Thinking_Q8_0: incapaz de ler o prompt inteiro: AI Horde: o pool envia max_context_length=1024; nao le o prompt inteiro (~2.700 palavras)
- aihorde:koboldcpp/gemma-3-270m-it-F16: incapaz de ler o prompt inteiro: AI Horde: o pool envia max_context_length=1024; nao le o prompt inteiro (~2.700 palavras)
- aihorde:koboldcpp/Impish_LLAMA_3B: incapaz de ler o prompt inteiro: AI Horde: o pool envia max_context_length=1024; nao le o prompt inteiro (~2.700 palavras)
- aihorde:google/gemma-4-26B-A4B: incapaz de ler o prompt inteiro: AI Horde: o pool envia max_context_length=1024; nao le o prompt inteiro (~2.700 palavras)
- aihorde:koboldcpp/Qwen4-35B-A3B: incapaz de ler o prompt inteiro: AI Horde: o pool envia max_context_length=1024; nao le o prompt inteiro (~2.700 palavras)
- aihorde:koboldcpp/Qwen3.5-9B-Uncensored-HauhauCS-Aggressive-Q4_K_M: incapaz de ler o prompt inteiro: AI Horde: o pool envia max_context_length=1024; nao le o prompt inteiro (~2.700 palavras)
- aihorde:koboldcpp/Amuse-Glummer-30B-Q6K: incapaz de ler o prompt inteiro: AI Horde: o pool envia max_context_length=1024; nao le o prompt inteiro (~2.700 palavras)
- aihorde:koboldcpp/L3-8B-Lunaris-v1.i1-Q4_K_M: incapaz de ler o prompt inteiro: AI Horde: o pool envia max_context_length=1024; nao le o prompt inteiro (~2.700 palavras)
- aihorde:koboldcpp/G4-MeroMero-26B-A4B-it-uncensored-heretic-Q3_K_M.gguf: incapaz de ler o prompt inteiro: AI Horde: o pool envia max_context_length=1024; nao le o prompt inteiro (~2.700 palavras)
- aihorde:koboldcpp/demigod-goliath-120b: incapaz de ler o prompt inteiro: AI Horde: o pool envia max_context_length=1024; nao le o prompt inteiro (~2.700 palavras)
- aihorde:koboldcpp/L3-Super-Nova-RP-8B: incapaz de ler o prompt inteiro: AI Horde: o pool envia max_context_length=1024; nao le o prompt inteiro (~2.700 palavras)
- aihorde:lmstudio/devstral-small-2-24b-instruct-2512: incapaz de ler o prompt inteiro: AI Horde: o pool envia max_context_length=1024; nao le o prompt inteiro (~2.700 palavras)
- aihorde:koboldcpp/NVIDIA-Nemotron-3-Nano-4B: incapaz de ler o prompt inteiro: AI Horde: o pool envia max_context_length=1024; nao le o prompt inteiro (~2.700 palavras)
- aihorde:koboldcpp/Angelic_Eclipse_12B: incapaz de ler o prompt inteiro: AI Horde: o pool envia max_context_length=1024; nao le o prompt inteiro (~2.700 palavras)
- aihorde:MiMo-V2.6-Distill-Qwen-9B: incapaz de ler o prompt inteiro: AI Horde: o pool envia max_context_length=1024; nao le o prompt inteiro (~2.700 palavras)
- aihorde:koboldcpp/Qwen3-8B: incapaz de ler o prompt inteiro: AI Horde: o pool envia max_context_length=1024; nao le o prompt inteiro (~2.700 palavras)
- aihorde:koboldcpp/Llama-3.2-3B-Instruct-Q4_K_M: incapaz de ler o prompt inteiro: AI Horde: o pool envia max_context_length=1024; nao le o prompt inteiro (~2.700 palavras)
- aihorde:Qwen/Qwen4-35B-A3B: incapaz de ler o prompt inteiro: AI Horde: o pool envia max_context_length=1024; nao le o prompt inteiro (~2.700 palavras)
- aihorde:koboldcpp/Qwen3.5-4B: incapaz de ler o prompt inteiro: AI Horde: o pool envia max_context_length=1024; nao le o prompt inteiro (~2.700 palavras)
- aihorde:koboldcpp/Qwen4-35B-A3B-Uncensored: incapaz de ler o prompt inteiro: AI Horde: o pool envia max_context_length=1024; nao le o prompt inteiro (~2.700 palavras)
- aihorde:koboldcpp/Qwen3.5-35B-A3B-heretic-v2: incapaz de ler o prompt inteiro: AI Horde: o pool envia max_context_length=1024; nao le o prompt inteiro (~2.700 palavras)
- aihorde:koboldcpp/debug-gemma-4-E4B-it-ultra-uncensored-heretic-Q5_K_M: incapaz de ler o prompt inteiro: AI Horde: o pool envia max_context_length=1024; nao le o prompt inteiro (~2.700 palavras)
- meganova:Sao10K/L3-70B-Euryale-v2.1: incapaz de ler o prompt inteiro: contexto excedido: o provedor recusa o pedido inteiro (janela de 8.192 tokens)
- meganova:Sao10K/L3-8B-Stheno-v3.2: incapaz de ler o prompt inteiro: contexto excedido: o provedor recusa o pedido inteiro (janela de 8.192 tokens)
- synap:qwen3-coder-30b: ainda nao chamado
- bazaarlink:nvidia/nemotron-3.5-lightning-free:free: ainda nao chamado
- bazaarlink:reflection/beam-contributor:free: ainda nao chamado
- bazaarlink:qwen/qwen3.7-flash:free: ainda nao chamado
- bazaarlink:deepseek/deepseek-flash-free:free: ainda nao chamado
- bazaarlink:stealth/glyph-cluster:free: ainda nao chamado
- kiosapi:zai/glm-4.7-flash: ainda nao chamado
- kiosapi:google/gemma-4-26b: ainda nao chamado
- kiosapi:aisingapore/sea-lion-27b: ainda nao chamado
- unorouter:gpt-6:free: limite de taxa (429)
- unorouter:gemini-3.1-flash-lite:free: limite de taxa (429)
- unorouter:qwen3.8-27b:free: contexto pequeno
- unorouter:gemini-flash-lite-latest:free: limite de taxa (429)
- unorouter:gemini-3.6-flash:free: limite de taxa (429)
- unorouter:gemini-3.5-flash-lite:free: limite de taxa (429)
- orcarouter:deepseek/deepseek-v4.1-flash-1214-free: ainda nao chamado
- orcarouter:z-ai/glm-5.3-flash-free: ainda nao chamado
- llmkiwi:auto: outro erro
- cheapllm:qwen4-35b-a3b: ainda nao chamado
- aethercomputee:mimo-2.6-flash: ainda nao chamado
- aethercomputee:deepseek-v4.1-flash: ainda nao chamado
- aethercomputee:glm-5.4: ainda nao chamado
- aethercomputee:claude-fable-5.2: ainda nao chamado
- aethercomputee:glm-5.3-flash: ainda nao chamado
- vaaya:openai/gpt-oss-120b:free: cota diaria esgotada
- vaaya:deepseek/deepseek-v4.1-flash:free: cota diaria esgotada
- vaaya:openai/gpt-oss-20b:free: cota diaria esgotada
- inferaft:deepseek-v4.1-flash: ainda nao chamado
- plugsky:plugsky-lite: limite de taxa (429)
- plugsky:plugsky-micro: limite de taxa (429)
- crowllm:deepseek-v4-flash-0731:free: outro erro
- crowllm:minimax-m2.7:free: descontinuado ou 404
- crowllm:nemotron-3.5-lightning-30b-a3b-uncensored:free: outro erro
- crowllm:nemotron-3.5-lightning-30b-a3b:free: outro erro
- crowllm:solar-mini4:free: fora do ar ou instavel
- crowllm:glm-4.6v-flash:free: outro erro
- crowllm:particle-1-uncensored:free: fora do ar ou instavel
- crowllm:particle-1:free: fora do ar ou instavel
- xkiro:qwen/qwen3.8-omni-flash:free: ainda nao chamado
- xkiro:qwen/qwen3.8-max:free: ainda nao chamado
- xkiro:qwen/qwen3.8-max-preview:free: ainda nao chamado
- xkiro:qwen/qwen3.7-max:free: ainda nao chamado
- xkiro:qwen/qwen3.7-plus:free: ainda nao chamado
- xkiro:qwen/qwen3.7-flash:free: ainda nao chamado
- xkiro:qwen/qwen3.6-plus:free: ainda nao chamado
- xkiro:qwen/qwen3.6-max-preview:free: ainda nao chamado
- xkiro:qwen/qwen3.6-27b:free: ainda nao chamado
- xkiro:qwen/qwen3.5-plus:free: ainda nao chamado
- xkiro:qwen/qwen3.5-omni-plus:free: ainda nao chamado
- xkiro:qwen/qwen3.6-35b-a3b:free: ainda nao chamado
- xkiro:qwen/qwen3.5-flash:free: ainda nao chamado
- xkiro:qwen/qwen3.5-397b-a17b:free: ainda nao chamado
- xkiro:qwen/qwen3.5-omni-flash:free: ainda nao chamado
- xkiro:qwen/qwen3-max:free: ainda nao chamado
- xkiro:qwen/qwen-plus-2025-07-28:free: ainda nao chamado
- xkiro:qwen/qwen3-coder-plus:free: ainda nao chamado
- xkiro:qwen/qwen3-vl-plus:free: ainda nao chamado
- xkiro:qwen/qwen3-omni-flash:free: ainda nao chamado
- xkiro:stealth/crux-alpha:free: ainda nao chamado
- xkiro:stealth/glyph-cluster:free: ainda nao chamado
- xkiro:stealth/iceman:free: ainda nao chamado
- xkiro:reflection/beam-contributor:free: ainda nao chamado
- xkiro:recursive/flint-v1.1:free: ainda nao chamado
- xkiro:sensenova/sensenova-6.8-flash-lite: ainda nao chamado
- xkiro:cohere/command-a-plus: ainda nao chamado
- xkiro:cohere/north-mini-code: ainda nao chamado
- xkiro:cohere/command-a-reasoning: ainda nao chamado
- xkiro:cohere/command-a-vision: ainda nao chamado
- xkiro:cohere/command-a: ainda nao chamado
- xkiro:cohere/command-a-translate: ainda nao chamado
- xkiro:cohere/north-small-translate: ainda nao chamado
- xkiro:cohere/command-r-plus-08-2024: ainda nao chamado
- xkiro:cohere/command-r-08-2024: ainda nao chamado
- xkiro:cohere/command-r7b-12-2024: ainda nao chamado
- xkiro:cohere/aya-expanse-32b: ainda nao chamado
- xkiro:cohere/aya-vision-32b: ainda nao chamado
- xkiro:cohere/tiny-aya-global: ainda nao chamado
- xkiro:cohere/tiny-aya-earth: ainda nao chamado
- xkiro:cohere/tiny-aya-fire: ainda nao chamado
- xkiro:cohere/tiny-aya-water: ainda nao chamado
- opper:gemini/gemma-4-26b-moe: limite de taxa (429)
- opper:gemini/gemma-4-31b: limite de taxa (429)
- kenari:nemotron-3-5-lightning:free: sem JSON final (resposta truncada ou fora do formato)
- kenari:nemotron-3-5-super-vl:free: ainda nao chamado
- kenari:nemotron-3-nano-omni-30b-a3b-reasoning:free: ainda nao chamado
- kenari:solar-mini-4-5:free: ainda nao chamado
- clod:clod/qwen3p5-9b: contexto pequeno
- clod:clod/gemma-4-31b-it: contexto pequeno
- clod:clod/trinity-mini: contexto pequeno
- grexlabs:auto:free: outro erro
- grexlabs:deepseek/deepseek-v4:free: contexto pequeno
- grexlabs:nvidia/nemotron-3-ultra-550b:free: descontinuado ou 404
- grexlabs:meta/llama-3.2-3b:free: sem JSON final (resposta truncada ou fora do formato)
- grexlabs:google/gemma-3-4b:free: sem JSON final (resposta truncada ou fora do formato)
- grexlabs:meta/llama-3-70b:free: sem JSON final (resposta truncada ou fora do formato)
- grexlabs:mistralai/mistral-small-2409:free: sem JSON final (resposta truncada ou fora do formato)
- grexlabs:meta/llama-4-maverick:free: sem JSON final (resposta truncada ou fora do formato)
- grexlabs:moonshotai/kimi-k4:free: sem JSON final (resposta truncada ou fora do formato)
- grexlabs:zhipu/glm-5.3:free: contexto pequeno
- grexlabs:nvidia/nemotron-3-ultra-550b-a55b:free: contexto pequeno
- grexlabs:baidu/ernie-5.5-flash-preview:free: sem JSON final (resposta truncada ou fora do formato)
- grexlabs:nvidia/nemotron-3.5-super-vl:free: outro erro
- grexlabs:nvidia/nemotron-3.5-lightning:free: contexto pequeno
- grexlabs:particle-ai/particle-1:free: contexto pequeno
- grexlabs:inclusionai/ling-3.2-flash:free: sem JSON final (resposta truncada ou fora do formato)
- grexlabs:recursive/flint-v1.0:free: sem JSON final (resposta truncada ou fora do formato)
- grexlabs:nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free: sem JSON final (resposta truncada ou fora do formato)
- grexlabs:google/gemma-4-31b-it:free: sem JSON final (resposta truncada ou fora do formato)
- grexlabs:google/gemma-4-26b-a4b-it:free: limite de taxa (429)
- malibu:glm-5.3-flash-uncensored: limite de taxa (429)
- tensornet:qwen/qwen3-14b: contexto pequeno
- supertoken:supertoken/GLM-5.3-Flash: outro erro
- mixlayer:qwen/qwen3.5-4b-free: limite de taxa (429)
- pollinations:openai-fast: contexto pequeno
- freeai:auto: ainda nao chamado
- openrouter:nvidia/nemotron-3-ultra-550b-a55b:free: fora do cadastro atual do pool (descontinuado ou removido)
- cloudflare:@cf/meta/llama-3.2-3b-instruct: fora do cadastro atual do pool (descontinuado ou removido)
- nvidia:nvidia/nemotron-3-ultra-550b-a55b: fora do cadastro atual do pool (descontinuado ou removido)
- nvidia:mistralai/mistral-large-4-1t-a52b: fora do cadastro atual do pool (descontinuado ou removido)
- kilo:nvidia/nemotron-3-ultra-550b-a55b:free: fora do cadastro atual do pool (descontinuado ou removido)
- requesty:nvidia/nemotron-3-ultra-550b-a55b: fora do cadastro atual do pool (descontinuado ou removido)

Modelos no pool atual: 314. Capazes de ler o prompt inteiro: 265. Incapazes: 49.

Rodada de fundo da versão vigente (incorporada a este processo): em andamento; ultima fatia em 28/12 11:31.

Minutos do GitHub usados (acumulado, com preparo, arredondado para cima): 3103 de 1000000.

Provedores com cota diária esgotada agora: aethercomputee, bazaarlink, cheapllm, cloudflare, freeai, gemini, inferaft, inferall, kenari, kiosapi, malibu, orcarouter, regolo, supertoken, synap, vaaya, xkiro
