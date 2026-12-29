# Ciclo de notas do prompt de coleta

Este repositório privado continua o ciclo automático de melhoria do prompt de coleta de estudos. Ele usa somente as IAs gratuitas do pool (src/free_pool.py), sem nenhum serviço pago. As chaves ficam nos secrets do repositório e são lidas apenas como variáveis de ambiente.

## Como funciona

O workflow .github/workflows/ciclo.yml roda por agendamento (01:23 e 09:23 UTC, isto é, 22:23 e 06:23 no horário de Brasília) ou manualmente em Actions. Só um job roda por vez. Cada job retoma o estado gravado em ciclo/estado.json, gera candidatas com modelos gratuitos de fronteira, valida a candidata e faz a comparação pareada às cegas contra a versão vigente. A candidata só substitui a vigente com ganho acima de 0,17 e pelo menos 12 pares válidos. Notas válidas baixas, inclusive zero, nunca são descartadas, e modelo que falhou fica como ausente, sem nota. A rodada de fundo, que completa as avaliações da versão vigente, roda dentro do mesmo job.

O job grava o estado e envia commits a cada 5 minutos e ao terminar. Se o job for interrompido, o próximo continua do último commit. Cada comparação tem limite de 45 minutos, e avaliador travado fica como ausente. Quando os provedores necessários estão sem cota diária, o job salva e sai em vez de esperar.

## Limite de minutos

O estado soma os minutos de cada job, incluindo o preparo e arredondando para cima. Ao chegar perto de 1.700 minutos, ou quando a meta (desde 28/12/2026: média de pelo menos 9,5 em cada área, somente entre os avaliadores de fronteira; antes era mínima 9,5 e média 9,9 em cada área) for atingida, o ciclo consolida os resultados e as execuções seguintes saem em poucos segundos.

## Resultados

A pasta resultado/ tem relatorio_final.md, avaliacao_por_area.xlsx e melhor_versao.txt/.docx. Enquanto nenhuma candidata superar a v2, o relatório diz que a melhor versão continua sendo a v2.

## Comandos locais

- python3 ciclo_melhoria.py roda o ciclo.
- python3 ciclo_melhoria.py --guarda informa se o ciclo já encerrou.
- python3 ciclo_melhoria.py --consolidar refaz a consolidação.
- python3 verificar_sem_chaves.py confere que nenhuma chave aparece nos arquivos.


## Régua objetiva (29/12/2026)

Por decisão do usuário, a avaliação passou a usar uma lista fixa e congelada de 100 exigências (10 por área), em regua/exigencias_v1.json. Cada avaliador de fronteira marca cada exigência como ATENDIDA, PARCIAL ou AUSENTE, com citação literal conferida pelo código. A nota da área é 10 x (atendidas + 0,5 x parciais) / total. As notas da régua nova não são comparáveis com as da régua antiga. O estado da régua nova fica em ciclo/regua/estado_regua.json e as avaliações em regua/avaliacoes/. A primeira tarefa é a calibração com v082_MATRIZ, v022_S5 e v2. Se o código da régua nova falhar, o ciclo registra a falha e não volta para a régua antiga.
