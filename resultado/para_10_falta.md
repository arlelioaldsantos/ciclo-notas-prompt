# Para dar 10, falta

Atualizado em 28/12 03:53 (horario de Brasilia). Versao vigente: v082_MATRIZ.
Avaliadores com linha "para dar 10 falta": 77. Complemento pelo defeito registrado na pior area: 7.

## Itens mais repetidos (agrupados por semelhanca)

- A1 | 2 avaliadores (2 respostas diretas) | uma linha concreta dizendo o que falta no texto para a area A1 chegar a 10: Incluir exemplos numéricos concretos de como aplicar os limiares de definição de eventos (ex.: queda de 3% do PIB real em 6 trimestres consecutivos) para tornar a operacionalização mais imediata.
- A2 | 2 avaliadores (2 respostas diretas) | Exigir que cada estudo extraído registre a fase do ciclo de crédito e do ciclo de negócios no momento do sinal, com métrica operacional de defasagem entre fases, para permitir testar a hipótese de desacoplamento entre ciclos.
- A8 | 2 avaliadores (2 respostas diretas) | Especificar testes formais de quebra estrutural (ex.: Chow, Quandt-Andrews) para mudanças de regime cambial e monetário.
- A8 | 2 avaliadores (2 respostas diretas) | Incluir métodos de aprendizado de máquina como Random Forest, Gradient Boosting, XGBoost e Redes Neurais, e discutir sua aplicação em previsão de recessões e crises financeiras.
- A1 | 1 avaliadores (1 respostas diretas) | A definição do horizonte 24-48 meses precisa de mais detalhamento sobre a defasagem de publicação e transformação dos indicadores.
- A1 | 1 avaliadores (1 respostas diretas) | o texto já atinge o nível 10
- A1 | 1 avaliadores (1 respostas diretas) | O texto não especifica os limiares numéricos (ex.: % queda PIB, trimestres) para definir recessão, grande recessão e colapso, apenas menciona que serão escolhidos.
- A1 | 1 avaliadores (0 respostas diretas) | Definição clara dos eventos e horizontes 24-48 meses.
- A1 | 1 avaliadores (1 respostas diretas) | Especificar critérios operacionais para a datação de eventos em economias emergentes, como o Brasil, incluindo regras de datação específicas para recessões e crises sistêmicas.
- A1 | 1 avaliadores (1 respostas diretas) | Incluir critérios operacionais para datação de eventos em países comparáveis, considerando diferenças institucionais e contextos econômicos específicos.
- A1 | 1 avaliadores (1 respostas diretas) | Nenhum, a área já atinge a nota máxima.
- A1 | 1 avaliadores (1 respostas diretas) | Critério explícito: janela acumulada classifica pelo limite superior; estudos com múltiplos horizontes precisam de linha separada para cada horizonte testado com métrica própria.
- A1 | 1 avaliadores (1 respostas diretas) | O texto define com rigor o evento de grande recessão ou colapso e os horizontes de 24 a 48 meses, mas não especifica claramente como será operacionalizada a distinção entre "grande recessão" e "colapso sistêmico" em termos de dados empíricos, especialmente em economias emergentes com instituições frágeis, o que pode gerar ambiguidade na classificação dos eventos.
- A1 | 1 avaliadores (1 respostas diretas) | Definir critérios de datação de recessão que sejam aplicáveis a economias emergentes sem comitês de datação oficial (ex: regras algorítmicas Harding-Pagan) para evitar exclusão de estudos relevantes.
- A10 | 1 avaliadores (1 respostas diretas) | Detalhar melhor o plano de execução em lotes, incluindo critérios de avaliação e revisão contínua para garantir a qualidade e integridade dos estudos coletados.

## Consolidacao por modelo de fronteira gratuito

**Consolidação das demandas (do mais citado ao menos citado)**  

| # | Área | Nº de avaliadores | Correção concreta e cirúrgica a ser inserida no prompt |
|---|------|-------------------|--------------------------------------------------------|
| 1 | **A2** | **7** | Inserir um **modelo quantitativo explícito** que descreva como os quatro ciclos (negócios, crédito, commodities e político‑orçamentário) interagem. O modelo deve conter: <br>• Definições operacionais de pico/vale para cada ciclo;<br>• Métricas de sobreposição (ex.: % de tempo em que ciclo de crédito está em fase de expansão enquanto o ciclo de negócios está em contração);<br>• Regras de decisão que classifiquem a combinação como “condição necessária” ou “suficiente” para a ocorrência de recessão/crise. |
| 2 | **A1** | **3** | Acrescentar **limiares numéricos** para a definição dos eventos: <br>– *Recessão*: queda acumulada ≥ 3 % do PIB real em **6 trimestres consecutivos**;<br>– *Grande recessão*: queda ≥ 5 % em 6 trimestres;<br>– *Colapso sistêmico*: queda ≥ 8 % em 6 trimestres **ou** queda ≥ 4 % em **12 trimestres**. Esses valores devem aparecer explicitamente no texto. |
| 3 | **A1** | **3** | Definir **critérios operacionais de datação** para economias emergentes (ex.: Brasil, México, África do Sul): <br>– Utilizar algoritmo de datação automática (Harding‑Pagan) quando não houver comitê oficial;<br>– Aplicar regra de “primeiro trimestre em que o PIB real cai abaixo do limiar definido” como data de início da recessão;<br>– Documentar a regra de ajuste para países com calendário fiscal diferente. |
| 4 | **A2** | **2** | Exigir que **cada estudo extraído registre**: <br>– Fase corrente do **ciclo de crédito** (expansão, contração) e do **ciclo de negócios** (expansão, pico, contração, vale); <br>– **Defasagem temporal** entre as duas fases (ex.: número de trimestres de atraso). Essa informação deve ser apresentada em tabela padronizada. |
| 5 | **A8** | **2** | Incluir no protocolo **testes formais de quebra estrutural** para detectar mudanças de regime cambial e monetário, especificando: <br>– Teste de **Chow** (ponto de quebra pré‑definido); <br>– Teste **Quandt‑Andrews** (busca de ponto de quebra desconhecido). Os resultados desses testes devem ser reportados com p‑valor e data estimada da mudança. |
| 6 | **A8** | **2** | Acrescentar ao escopo **métodos de aprendizado de máquina** para previsão de recessões/crises: <br>– **Random Forest**, **Gradient Boosting**, **XGBoost** e **Redes Neurais** (MLP ou LSTM); <br>– Descrever, para cada método, a variável‑alvo, as variáveis preditoras, a métrica de avaliação (ex.: AUC) e a estratégia de validação cruzada. |
| 7 | **A2** | **2** | Definir **filtros estatísticos** e procedimento de datação unificado: <br>– Aplicar filtro **Baxter‑King** (ou **Christiano‑Fitzgerald**) para extrair ciclos de longo prazo de cada série;<br>– Utilizar algoritmo de detecção de picos/vales (ex.: método de Hodrick‑Prescott com janela adaptativa) para ciclos de commodities e político‑orçamentário;<br>– Medir a **sobreposição** entre ciclos por meio de correlação de fase (ex.: coeficiente de sincronização). |
| 8 | **A2** | **1** | Inserir um **bloco de indicadores de atividade real** que deve ser coletado em todos os estudos: <br>– Produção industrial (índice), vendas no varejo (variação %), PMI manufatureiro, consumo de energia, hiato do produto e crescimento potencial; <br>– Para cada indicador especificar transformação (log, diferença trimestral) e sinal esperado (ex.: queda > 1 % sinaliza contração). |
| 9 | **A10** | **1** | Detalhar o **plano de execução em lotes**: <br>– Dividir a coleta em **batches** de 50 estudos; <br>– Após cada lote, aplicar checklist de
