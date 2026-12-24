# Relatório do ciclo de melhoria do prompt de coleta de estudos

Atualizado em 24/12/2026 13:54 (horário de Brasília). Em andamento; o ciclo segue até a meta ou até o teto de minutos do GitHub.

Meta pedida: nota mínima 9,5 e média 9,9 em cada área. A meta não é informada aos avaliadores.

## Versão vigente: v2

Nenhuma versão candidata superou a v2 até agora: a melhor versão continua sendo a v2 (prompt enviado anteriormente).

Arquivos da melhor versão: resultado/melhor_versao.txt e resultado/melhor_versao.docx.

Notas da vigente: 101 avaliadores válidos capazes de ler o texto inteiro (fronteira: 32); fonte: rodada1_v2.

| Área | Descrição | n | média | mediana | mínima | n fronteira | média fronteira | mínima fronteira |
|---|---|---|---|---|---|---|---|---|
| A1 | definicao do evento e horizontes 24-48 meses | 101 | 8,88 | 9,20 | 0,00 | 32 | 9,12 | 8,00 |
| A2 | macro e ciclos | 101 | 8,35 | 8,50 | 0,00 | 32 | 8,47 | 6,50 |
| A3 | monetaria, credito e financeiro | 101 | 8,59 | 9,00 | 0,00 | 32 | 8,76 | 7,10 |
| A4 | fiscal e divida | 101 | 8,51 | 8,60 | 0,00 | 32 | 8,67 | 7,10 |
| A5 | externo, cambio e commodities | 101 | 8,56 | 9,00 | 0,00 | 32 | 8,65 | 7,00 |
| A6 | empresas, familias e emprego | 101 | 7,84 | 8,00 | 0,00 | 32 | 7,84 | 5,40 |
| A7 | politica e instituicoes | 101 | 7,54 | 7,90 | 0,00 | 32 | 7,50 | 5,10 |
| A8 | econometria e validacao | 101 | 8,90 | 9,30 | 0,00 | 32 | 9,18 | 7,90 |
| A9 | estrategia de busca e cobertura 200+ | 101 | 8,49 | 9,00 | 0,00 | 32 | 8,68 | 6,20 |
| A10 | integridade das fontes e clareza de execucao | 101 | 8,80 | 9,10 | 0,00 | 32 | 9,15 | 7,60 |
| Todas | todas as notas | 101 | 8,44 | 8,90 | 0,00 | 32 | | |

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

Estratégias já tentadas: rodada anterior: arvore de classificacao e fichas por area (tokenharbor deepseek); rodada anterior: proposta ministral-14b; rodada anterior: v4 = SEA-LION + ajustes manuais; ciclo 1: S1 por tokenharbor:deepseek-v4-flash:free; ciclo 2: S2 por cohere:command-a-03-2025; ciclo 3: S3 por zai:glm-4.7-flash; ciclo 4: S4 por gemini:gemini-3-flash-preview; ciclo 5: S5 por requesty:google/gemma-4-31b-it; ciclo 6: S6 por cohere:command-a-plus-05-2026; ciclo 8: S7 por requesty:google/gemma-4-31b-it; ciclo 9: S8 por mistral:ministral-14b-latest; ciclo 10: S1 por tokenharbor:deepseek-v4.1-flash:free; ciclo 11: S2 por tokenharbor:deepseek-v4-flash:free; ciclo 12: S3 por orcarouter:z-ai/glm-5.3-flash-free; ciclo 13: S4 por requesty:google/gemma-4-31b-it; ciclo 14: S5 por gemini:gemini-3-flash-preview; ciclo 15: S6 por sealion:aisingapore/Qwen-SEA-LION-v5-397B-A17B-Plus-NVFP4; ciclo 16: S7 por tokenharbor:deepseek-v4-flash:free; ciclo 17: S8 por orcarouter:z-ai/glm-5.3-flash-free; ciclo 18: S1 por requesty:google/gemma-4-31b-it

## Participantes da vigente (101)

groq:openai/gpt-oss-120b, groq:qwen/qwen3.8-27b, groq:openai/gpt-oss-20b, gemini:gemini-3.5-flash-lite, gemini:gemini-flash-lite-latest, gemini:gemini-3.8-flash, gemini:gemini-3.5-flash, gemini:gemini-3.1-flash-lite, gemini:gemini-3-flash-preview, gemini:gemini-flash-latest, gemini:gemini-3.1-flash-lite-preview, gemini:gemini-3.6-flash, gemini:gemini-3.7-flash, gemini:gemini-4-hydrogen, gemini:gemma-4-26b-a4b-it, gemini:gemini-4-helium, gemini:gemini-robotics-er-2-preview, gemini:gemini-helium, openrouter:nvidia/nemotron-3.5-lightning:free, openrouter:openrouter/free, openrouter:liquid/lfm-3-1.7b:free, openrouter:nvidia/nemotron-3.5-super-vl:free, openrouter:nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free, mistral:ministral-3b-latest, mistral:ministral-8b-latest, mistral:ministral-14b-latest, mistral:codestral-latest, mistral:voxtral-small-latest, mistral:mistral-code-fim-latest, cloudflare:@cf/qwen/qwen3.8-27b, cloudflare:@cf/qwen/qwen2.5-coder-32b-instruct, cloudflare:@cf/daily-co/phonellm-mini-alpha-2, nvidia:poolside/laguna-xs-2.1, nvidia:nvidia/nemotron-3-nano-omni-30b-a3b-reasoning, nvidia:nvidia/nemotron-3.5-lightning-30b-a3b, nvidia:nvidia/nemotron-3.5-super-vl-120b-a12b, nvidia:qwen/qwen4-35b-a3b, zai:glm-4.5-flash, zai:glm-4.7-flash, zai:glm-4.6v-flash, cohere:command-a-03-2025, cohere:command-r7b-12-2024, cohere:c4ai-aya-expanse-32b, cohere:command-r-08-2024, cohere:command-r-plus-08-2024, cohere:command-a-plus-05-2026, cohere:command-a-reasoning-08-2025, cohere:command-r7b-arabic-02-2025, cohere:north-mini-code-1.0, cohere:tiny-aya-global, cohere:tiny-aya-earth, cohere:tiny-aya-fire, cohere:tiny-aya-water, kilo:upstage/solar-mini-4-5-free, kilo:stealth/glyph-cluster, kilo:kilo-auto/free, kilo:recursive/flint-v1.1:free, kilo:~recursive/flint-latest:free, kilo:nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free, kilo:nvidia/nemotron-3.5-super-vl:free, kilo:nvidia/nemotron-3.5-lightning:free, kilo:openrouter/free, kilo:liquid/lfm-3-1.7b:free, kilo:reflection/beam-contributor, requesty:nvidia/nemotron-3.5-lightning-30b-a3b, requesty:nvidia/nemotron-3-nano-omni-30b-a3b-reasoning, requesty:google/gemma-4-31b-it, meganova:meganova-ai/manta-mini-1.0, meganova:meganova-ai/manta-flash-1.0, meganova:mistralai/Mistral-Small-3.2-24B-Instruct-2506, meganova:BruhzWater/Sapphira-L3.3-70b-0.1, meganova:Steelskull/L3.3-MS-Nevoria-70b, meganova:FallenMerick/MN-Violet-Lotus-12B, synap:qwen3-coder-30b, tokenharbor:deepseek-v4.1-flash:free, tokenharbor:deepseek-v4-flash:free, tokenharbor:mimo-v2.5:free, tokenharbor:mimo-v2.6-flash:free, orcarouter:deepseek/deepseek-v4.1-flash-1214-free, orcarouter:z-ai/glm-5.3-flash-free, vaaya:google/gemma-4-26b-a4b-it:free, vaaya:openai/gpt-oss-120b:free, vaaya:deepseek/deepseek-v4.1-flash:free, inferaft:deepseek-v4.1-flash, typhoon:typhoon-v2.5-30b-a3b-instruct, sealion:aisingapore/Qwen-SEA-LION-v5-27B, sealion:aisingapore/Qwen-SEA-LION-v5-397B-A17B-Plus-NVFP4, sealion:aisingapore/Nemotron-SEA-LION-v4.8-120B-A12B, sealion:aisingapore/Qwen-SEA-LION-v4.5-27B-IT, sealion:aisingapore/Gemma-SEA-LION-v4-27B-IT, plugsky:plugsky-lite, plugsky:plugsky-micro, regolo:deepseek-v4.1-flash, regolo:gpt-oss-20b, regolo:apertus-70b, regolo:gpt-oss-120b, regolo:mistral-small-4-119b, regolo:gemma4-31b, regolo:qwen3.8-27b, regolo:qwen3.5-122b, regolo:qwen3.5-9b

## Ausentes e motivos (91)

- groq:openai/gpt-oss-safeguard-20b: incapaz de ler o prompt inteiro: groq gpt-oss-safeguard-20b: limite de 2.000 tokens por minuto; o pedido tem ~5.500
- groq:allam-2-7b: incapaz de ler o prompt inteiro: groq allam-2-7b: contexto de 4.096 tokens; recusa o pedido (reduce the length of the messages)
- gemini:gemma-4-31b-it: fora do ar ou instavel
- openrouter:google/gemma-4-26b-a4b-it:free: limite de taxa (429)
- openrouter:recursive/flint-v1.1:free: outro erro
- openrouter:~recursive/flint-latest:free: outro erro
- openrouter:google/gemma-4-31b-it:free: limite de taxa (429)
- openrouter:z-ai/glm-5.3:free: limite de taxa (429)
- openrouter:~z-ai/glm-latest:free: limite de taxa (429)
- cloudflare:@cf/ibm-granite/granite-4.0-h-micro: cota diaria esgotada
- cloudflare:@cf/meta/llama-3.1-8b-instruct-fp8-fast: cota diaria esgotada
- cloudflare:@cf/mistral/mistral-7b-instruct-v0.2-lora: cota diaria esgotada
- cloudflare:@cf/zai-org/glm-4.7-flash: cota diaria esgotada
- cloudflare:@cf/mistralai/mistral-small-3.1-24b-instruct: cota diaria esgotada
- cloudflare:@cf/aisingapore/gemma-sea-lion-v4-27b-it: cota diaria esgotada
- cloudflare:@cf/google/gemma-4-26b-a4b-it: cota diaria esgotada
- cloudflare:@cf/openai/gpt-oss-120b: cota diaria esgotada
- cloudflare:@cf/openai/gpt-oss-20b: cota diaria esgotada
- cloudflare:@cf/meta/llama-3.3-70b-instruct-fp8-fast: cota diaria esgotada
- cloudflare:@cf/meta/llama-4-scout-17b-16e-instruct: cota diaria esgotada
- nvidia:nvidia/nemotron-3.5-bolt-e4b: outro erro
- nvidia:stepfun-ai/step-5-preview: outro erro
- nvidia:minimaxai/minimax-m3.1-flash: outro erro
- nvidia:moonshotai/kimi-k3.1-pro: outro erro
- nvidia:thinkingmachines/inkling-2-mini: sem JSON completo
- nvidia:thinkingmachines/inkling-2-small: outro erro
- nvidia:z-ai/glm-5.3-flash: outro erro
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
- meganova:Sao10K/L3-70B-Euryale-v2.1: incapaz de ler o prompt inteiro: contexto excedido: o provedor recusa o pedido inteiro (janela de 8.192 tokens)
- meganova:Sao10K/L3-8B-Stheno-v3.2: incapaz de ler o prompt inteiro: contexto excedido: o provedor recusa o pedido inteiro (janela de 8.192 tokens)
- bazaarlink:nvidia/nemotron-3.5-lightning-free:free: resposta vazia
- bazaarlink:reflection/beam-contributor:free: cota diaria esgotada
- bazaarlink:qwen/qwen3.7-flash:free: cota diaria esgotada
- bazaarlink:deepseek/deepseek-flash-free:free: cota diaria esgotada
- bazaarlink:stealth/glyph-cluster:free: ainda nao chamado
- kiosapi:zai/glm-4.7-flash: cota diaria esgotada
- kiosapi:google/gemma-4-26b: cota diaria esgotada
- kiosapi:aisingapore/sea-lion-27b: cota diaria esgotada
- unorouter:gpt-6:free: limite de taxa (429)
- unorouter:gemini-3.1-flash-lite:free: limite de taxa (429)
- unorouter:qwen3.8-27b:free: contexto pequeno
- unorouter:gemini-flash-lite-latest:free: contexto pequeno
- unorouter:gemini-3.6-flash:free: contexto pequeno
- unorouter:gemini-3.5-flash-lite:free: contexto pequeno
- llmkiwi:auto: R2 nota uniforme 0.0 em tudo com defeitos genericos e sem comentario especifico
- cheapllm:qwen4-35b-a3b: outro erro
- aethercomputee:mimo-2.6-flash: cota diaria esgotada
- aethercomputee:deepseek-v4.1-flash: cota diaria esgotada
- aethercomputee:glm-5.4: cota diaria esgotada
- aethercomputee:claude-fable-5.2: cota diaria esgotada
- aethercomputee:glm-5.3-flash: cota diaria esgotada
- vaaya:openai/gpt-oss-20b:free: cota diaria esgotada
- regolo:glm5.3: sem JSON final (resposta truncada ou fora do formato)
- openrouter:nvidia/nemotron-3-ultra-550b-a55b:free: fora do cadastro atual do pool (descontinuado ou removido)
- cloudflare:@cf/meta/llama-3.2-3b-instruct: fora do cadastro atual do pool (descontinuado ou removido)
- nvidia:nvidia/nemotron-3-ultra-550b-a55b: fora do cadastro atual do pool (descontinuado ou removido)
- nvidia:mistralai/mistral-large-4-1t-a52b: fora do cadastro atual do pool (descontinuado ou removido)
- kilo:nvidia/nemotron-3-ultra-550b-a55b:free: fora do cadastro atual do pool (descontinuado ou removido)
- requesty:nvidia/nemotron-3-ultra-550b-a55b: fora do cadastro atual do pool (descontinuado ou removido)

Modelos no pool atual: 186. Capazes de ler o prompt inteiro: 149. Incapazes: 37.

Rodada de fundo da versão vigente (incorporada a este processo): em andamento; ultima fatia em 24/12 13:54.

Minutos do GitHub usados (acumulado, com preparo, arredondado para cima): 322 de 1700.

Provedores com cota diária esgotada agora: aethercomputee, bazaarlink, cloudflare, inferaft, kiosapi, meganova, plugsky, regolo, vaaya
