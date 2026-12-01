# Agente Aspirador de Pó — Agente Reativo Simples vs. Agente Baseado em Modelos

Trabalho de Inteligência Computacional: implementação e comparação de dois agentes-programa para o ambiente de tarefas clássico do aspirador de pó.

## Objetivo

Implementar um programa de agente artificial reativo simples e outro baseado em modelos para o ambiente de tarefas de um aspirador de pó, que é determinístico e parcialmente observável. Os agentes não conhecem o padrão inicial de sujeira, nem a geografia (extensão, limites e obstáculos) do ambiente. Os sensores dos agentes percebem localmente o ambiente.

## Ambiente de tarefas

- **Determinístico**: a mesma ação, no mesmo estado, produz sempre o mesmo resultado.
- **Parcialmente observável**: nenhum agente tem acesso à extensão, aos limites ou aos obstáculos do ambiente, nem ao padrão de sujeira inicial.
- **Percepção local**: os sensores só informam o estado da célula atual e se a célula na frente está bloqueada — nunca o estado global do ambiente.

## Agentes-programa

1. **Agente Reativo Simples** — decide a ação apenas a partir da percepção atual, sem manter nenhum estado interno.
2. **Agente Baseado em Modelos** — mantém um modelo interno do ambiente (o que já observou) e da própria posição, para tomar decisões mais informadas ao longo do tempo.

## Medidas de desempenho

Duas medidas de avaliação são consideradas:

- **Medida A**: oferece o prêmio de um ponto para cada quadrado limpo, em cada período.
- **Medida B**: oferece o prêmio de um ponto para cada quadrado limpo e penaliza com um ponto a menos a cada movimento.

## Metodologia de experimentação

- Fixar o tamanho do ambiente.
- Executar cada agente para várias configurações iniciais possíveis de sujeira, obstáculos e posição do agente.
- Registrar a pontuação de desempenho de cada agente para cada configuração do ambiente, e a pontuação média global.

## Entregável final

Ao final do desenvolvimento, uma apresentação (máximo 10 minutos) deve descrever:

- os mecanismos de atualização de estado interno e de tomada de decisão de cada agente;
- uma breve descrição do comportamento de cada agente;
- tabelas e gráficos dos resultados dos experimentos;
- uma análise dos resultados a partir do ponto de vista da racionalidade de cada agente-programa.

## Como executar o projeto

Gerenciado via [`uv`](https://docs.astral.sh/uv/). A ordem de trabalho é:

1. **Curso (MkDocs)** — construído primeiro, com o código de cada etapa apresentado como tutorial:
   ```
   uv sync
   uv run mkdocs serve
   ```
   Acesse `http://127.0.0.1:8000` e siga o curso na mesma ordem das issues em `docs/issues/`.
2. **Implementação** — a partir do que o curso mostra, o código de cada etapa é implementado no projeto (em `src/`).
3. **Testes e experimentos**:
   ```
   uv run pytest                                 # todos os testes
   uv run pytest tests/test_environment.py -q    # um módulo específico
   uv run python src/experiment_runner.py        # lote de experimentos (CSV + gráficos em results/)
   uv run python src/gui_demo.py                 # demonstração visual Tkinter (grid 5x5)
   ```

## Checklist geral (ticket 08)

- [x] `uv run pytest` — suíte completa passa (22 testes)
- [x] `uv run python src/experiment_runner.py` — roda de ponta a ponta, gera CSVs, gráficos e `run_metadata.json` em `results/`
- [x] `uv run python src/gui_demo.py` — abre e roda visualmente sem erro (checagem manual)
- [x] `uv run mkdocs serve` — navega por todas as páginas do curso, ADRs, log de decisões e issues sem link quebrado (`mkdocs build --strict` limpo)

Tickets `01` a `09` (scaffolding, ambiente, os dois agentes, métricas, runner de experimentos, demonstração Tkinter, captura de resultados) estão implementados e validados. O ticket `10` (relatório e apresentação final) é o único item pendente do projeto.

## Status dos resultados

O lote oficial de experimentos já foi executado (ticket 09): 100 configurações aleatórias, grid 10×10, 500 passos por episódio. `ModelBasedAgent` pontua mais que `SimpleReflexAgent` nas duas métricas oficiais, com desvio-padrão bem menor entre configurações — números completos, gráficos e parâmetros de reprodução em [`docs/07-resultados.md`](docs/07-resultados.md) (via `uv run mkdocs serve`). A análise de racionalidade a partir desses números é o conteúdo do relatório/apresentação final (ticket `10`), ainda não escrito.
