# Agente Aspirador de Pó — Agente Reativo Simples vs. Agente Baseado em Modelos

Trabalho de **Inteligência Computacional** (UECE — Centro de Ciências e Tecnologia): implementação e comparação experimental de dois agentes-programa no ambiente de tarefas clássico do aspirador de pó.

> **Tese central:** os dois agentes atuam no mesmo ambiente, com os mesmos sensores e as mesmas ações. A única diferença é a manutenção de estado interno — sob observabilidade parcial, isso basta para limpar mais, com maior consistência e menos esforço.

## Objetivo

Implementar e avaliar comparativamente um **Agente Reativo Simples** e um **Agente Baseado em Modelos** para o ambiente do aspirador de pó (determinístico e parcialmente observável), analisando os resultados experimentais sob a ótica da racionalidade de agentes (Russell & Norvig, *AIMA*, cap. 2).

## Especificação PEAS

- **Ambiente (*Environment*)**: grid bidimensional determinístico e parcialmente observável, com sujeira e obstáculos sorteados aleatoriamente e espaço livre garantidamente conectado (validado por BFS).
- **Sensores (*Sensors*)**: percepção estritamente local (`Percept`) — apenas `is_current_cell_dirty` (célula atual suja) e `is_front_blocked` (célula à frente bloqueada). Nenhum agente acessa posição real, orientação, limites ou mapa do ambiente; essa fronteira é verificada estaticamente via AST em `tests/test_boundary.py`.
- **Atuadores (*Actuators*)**: `SUCK`, `MOVE_FORWARD`, `TURN_LEFT` e `TURN_RIGHT`. Não há ação de desligar — todo episódio executa por um número fixo de passos.
- **Medidas de desempenho (*Performance*)**:
  - **Métrica A**: soma, a cada passo do episódio, o total de células limpas no grid (avalia o estado do ambiente ao longo do tempo).
  - **Métrica B**: `Métrica A − (quantidade de ações MOVE_FORWARD escolhidas)`, penalizando cada tentativa de avanço em 1 ponto (mesmo quando bloqueada; girar e aspirar não têm custo).

## Agentes-programa

1. **Agente Reativo Simples (`src/simple_reflex_agent.py`)** — sem estado interno; decide apenas pela percepção instantânea com prioridade fixa:
   1. célula atual suja → `SUCK`;
   2. frente livre → `MOVE_FORWARD`;
   3. frente bloqueada → `TURN_RIGHT`.
2. **Agente Baseado em Modelos (`src/model_based_agent.py`)** — constrói e atualiza um estado interno exclusivamente a partir do próprio histórico de percepções e ações:
   - **Mapa relativo**: registra células já observadas como limpas, sujas ou obstáculos;
   - ***Dead-reckoning***: rastreia posição e orientação relativas a partir de `(0, 0)` a cada ação bem-sucedida;
   - **Fronteira de exploração**: células livres detectadas à frente ainda não visitadas;
   - **Alvo fixo**: mantém o destino escolhido até deixar de ser válido, evitando oscilação entre alvos equidistantes.
   - **Fluxo de decisão**: registra percepção → aspira se suja → gira para sondar vizinhos desconhecidos (busca ativa de informação) → planeja menor rota via BFS até a sujeira conhecida mais próxima → explora fronteira via BFS → ao concluir tudo, permanece girando no lugar (sem custo de movimento na Métrica B).

## Resultados dos experimentos

### Configuração experimental (lote oficial)

Cada um dos 100 episódios sorteia um layout de grid e executa **ambos os agentes exatamente sobre a mesma configuração inicial** (experimento pareado):

| Parâmetro | Valor |
|---|---|
| Tamanho do grid | `10×10` |
| Episódios pareados | `100` |
| Passos por episódio (`max_steps`) | `500` |
| Probabilidade de sujeira | `0,30` |
| Probabilidade de obstáculo | `0,10` (espaço livre conectado) |
| Semente (`--seed`) | `0` |

### Pontuação nas métricas oficiais

| Agente | Métrica A (média ± desvio) | Métrica B (média ± desvio) |
|---|---|---|
| **Agente Reativo Simples** (`simple_reflex`) | `34.043,26 ± 2.657,39` | `33.669,51 ± 2.645,08` |
| **Agente Baseado em Modelos** (`model_based`) | `39.882,17 ± 1.604,04` | `39.772,12 ± 1.607,12` |
| **Vantagem do Baseado em Modelos** | **`+17%` na média (`−40%` no desvio)** | **`+18%` na média (`−39%` no desvio)** |

### Comportamento comparado (100 episódios pareados)

| Indicador (média por episódio, exceto contagens) | Reativo Simples | Baseado em Modelos |
|---|---|---|
| Vitórias no pareamento (Métrica A e Métrica B) | `0 / 100` | `100 / 100` |
| Grids 100% limpos | `0 / 100` | `100 / 100` (passos `274–387`, média `331`) |
| Avanços (`MOVE_FORWARD` = `A − B`) | `~374` | `~110` |
| Giros por episódio | `~118` | `~361` |
| Células livres visitadas (de ~90) | `~23` (`26%`) | `~90` (`100%`) |
| Sujeiras aspiradas (de ~29,5) | `~7,8` | `~29,5` |
| Sujeiras restantes ao final | `~21,6` (mín. `10`, máx. `31`) | `0` |
| Última aspiração útil (passo médio) | `~34` | `~331` |
| Ganho capturado entre piso parado (~30.285) e teto (~45.025) | `25%` | `65%` |

### Análise de racionalidade

- **Limitação estrutural do Agente Reativo Simples:** a regra é racional para a arquitetura sem memória, mas sob observabilidade parcial a percepção *"limpo, frente livre"* é idêntica em células já visitadas e novas. Como há um conjunto finito de pares *(posição, direção)*, o agente converge para um ciclo de contorno (~23 células), realiza a última aspiração útil por volta do passo `34` e gasta os ~466 passos restantes repetindo o mesmo percurso (`~374` avanços/episódio), deixando em média `21,6` células sujas intactas. Seu desempenho varia fortemente conforme a sorte de a sujeira cair na borda ou no interior (correlação de `−0,84` entre Métrica A e sujeira remanescente).
- **Vantagem do Agente Baseado em Modelos:** ao manter mapa interno, *dead-reckoning*, fronteira e alvo fixo, o agente busca informação ativamente (girando para inspecionar vizinhos desconhecidos) e traça caminhos mínimos via BFS. Com isso, limpa **100 de 100 grids** em `274–387` passos usando menos de um terço dos avanços (`~110`, quase 1 por célula livre) e vence o reativo em **100% dos episódios pareados**, com desvio-padrão `40%` menor.
- **Confirmação pela Métrica B (`+17% → +18%`):** penalizar cada `MOVE_FORWARD` amplia a vantagem do agente com modelo, porque o custo de ação recai muito mais sobre o agente reativo que continua andando em círculos sem limpar nada novo — enquanto o agente baseado em modelos troca movimentos pagos por giros gratuitos durante a sondagem e após concluir a limpeza.

## Estrutura do projeto

```text
src/
├── environment.py          # Grid 2D determinístico, sensores locais (Percept) e ações (Action)
├── simple_reflex_agent.py  # Agente Reativo Simples (3 regras, sem estado)
├── model_based_agent.py    # Agente Baseado em Modelos (mapa, dead-reckoning, fronteira, BFS)
├── metrics.py              # Execução de episódios e cálculo das Métricas A e B
├── experiment_runner.py    # Runner em lote via CLI (gera CSVs, gráficos e run_metadata.json)
└── gui_demo.py             # Demonstração visual interativa em Tkinter (grid 5×5)

tests/
├── test_boundary.py            # Verifica via AST o isolamento estrito agente/ambiente
├── test_environment.py         # Testes do ambiente e conectividade do grid
├── test_metrics.py             # Testes das Métricas A e B
├── test_simple_reflex_agent.py # Testes do Agente Reativo Simples
└── test_model_based_agent.py   # Testes do Agente Baseado em Modelos
```

## Como executar o projeto

Gerenciado via [`uv`](https://docs.astral.sh/uv/) (Python `>= 3.12`):

```bash
uv sync                                        # instala dependências
uv run pytest                                  # executa a suíte completa (22 testes)
uv run python src/experiment_runner.py         # reproduz o lote oficial (salva CSVs, gráficos e metadata em results/)
uv run python src/gui_demo.py                  # abre a demonstração visual Tkinter (grid 5×5)
```
