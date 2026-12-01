# Análise Comparativa de Algoritmos de Busca em Grafos Ponderados (ESW416)

Repositório do trabalho final da disciplina **Estrutura de Dados II (ESW416)** — Faculdade de Engenharia de Software (FASOFT), Universidade de Rio Verde (UniRV), 5° período, ministrada pelo Prof. Me. Sandro Silva Moreira.

## 1. Escopo Técnico

- **Modelagem:** representação de grafos ponderados positivos ($w > 0$) por lista de adjacência (`Grafo`), com suporte a grafos direcionados (`D`) e não direcionados (`ND`).
- **Leitor Estruturado:** interpretação de arquivos no formato `# Metadados: V E TIPO` e `# Arestas: u v peso`, ignorando comentários e linhas vazias e aceitando vértices com nomes simples ou compostos (aspas ou tabulação).
- **Algoritmos:**
  - `bfs(origem, destino)`: busca em largura com fila FIFO (`collections.deque`), minimizando saltos.
  - `dfs(origem, destino, recursivo=False)`: busca em profundidade com pilha LIFO (iterativa por padrão, com variante recursiva opcional para análise de estresse).
  - `dijkstra(origem, destino)`: menor caminho ponderado via heap de mínimo (`heapq`).
- **Métricas (`ResultadoCaminho`):** `caminho`, `custo_total`, `nos_visitados`, `tamanho_max_estrutura` e `passos`.

## 2. Estrutura do Repositório

```text
├── .github/workflows/ci.yml        # Pipeline de integração contínua (CI)
├── benchmarks/
│   ├── run_benchmarks.py           # Bateria para V = 1.000, 10.000 e 50.000
│   └── gerar_graficos.py           # Geração de gráficos Tempo x Vértices x Memória
├── data/
│   └── campus_exemplo.txt          # Grafo de exemplo (8 vértices, 11 arestas, ND)
├── docs/
│   ├── figuras/                    # Gráficos comparativos gerados em PNG
│   └── relatorio_tecnico.md        # Base estruturada do relatório técnico (até 4 páginas)
├── resultados/
│   ├── benchmarks_resultados.csv   # Dados brutos das execuções
│   └── benchmarks_resumo.json      # Resumo com especificações do ambiente
├── src/
│   ├── grafo.py                    # Classe Grafo e validações de integridade
│   ├── leitor.py                   # Parser de arquivos estruturados
│   ├── resultado.py                # Dataclass ResultadoCaminho
│   └── algoritmos.py               # Implementações de BFS, DFS e Dijkstra
├── tests/                          # Suíte de testes unitários (unittest)
└── pyproject.toml                  # Metadados PEP 621 e dependências opcionais
```

## 3. Instruções de Reprodução

O núcleo do projeto e os testes utilizam exclusivamente a **biblioteca padrão do Python ($\ge 3.10$)**. Dependências externas (`matplotlib` e `numpy`) são opcionais e restritas ao grupo `viz` para geração de gráficos.

### Opção A — Python nativo (sem ferramentas extras)

```bash
# 1. Executar suíte completa de testes unitários
python -m unittest discover -s tests -v

# 2. Executar bateria de benchmarks (V = 1.000, 10.000 e 50.000)
python benchmarks/run_benchmarks.py

# 3. Opcional: instalar dependências de visualização e gerar gráficos
pip install -e ".[viz]"
python benchmarks/gerar_graficos.py
```

### Opção B — `uv`

```bash
uv run python -m unittest discover -s tests -v
uv run python benchmarks/run_benchmarks.py
uv sync --extra viz
uv run python benchmarks/gerar_graficos.py
```

### Opção C — Poetry (v2.x)

```bash
poetry install
poetry run python -m unittest discover -s tests -v
poetry run python benchmarks/run_benchmarks.py

# Com grupo opcional de visualização
poetry install --extras viz
poetry run python benchmarks/gerar_graficos.py
```

## 4. Resumo dos Resultados Empíricos

| Cenário | Volume ($V$) | BFS (tempo / mem) | DFS Iterativo (tempo / mem) | Dijkstra (tempo / mem) |
| :--- | :---: | :---: | :---: | :---: |
| Pesos uniformes ($w=1$) | $1.000$ | $0{,}0082\text{ s}$ / $79{,}8\text{ KB}$ | $0{,}0085\text{ s}$ / $81{,}6\text{ KB}$ | $0{,}0091\text{ s}$ / $147{,}4\text{ KB}$ |
| Pesos uniformes ($w=1$) | $10.000$ | $0{,}0599\text{ s}$ / $851{,}2\text{ KB}$ | $0{,}0831\text{ s}$ / $993{,}1\text{ KB}$ | $0{,}1028\text{ s}$ / $1509{,}7\text{ KB}$ |
| Pesos uniformes ($w=1$) | $50.000$ | $0{,}3977\text{ s}$ / $5083{,}0\text{ KB}$ | $0{,}5174\text{ s}$ / $5110{,}5\text{ KB}$ | $0{,}6559\text{ s}$ / $8976{,}4\text{ KB}$ |
| Cadeia longa (estresse) | $50.000$ | $0{,}1545\text{ s}$ / $4865{,}3\text{ KB}$ | $0{,}1942\text{ s}$ / $4864{,}5\text{ KB}$ | $0{,}2316\text{ s}$ / $7764{,}0\text{ KB}$ |

- **Pesos uniformes ($w = 1$):** BFS e Dijkstra convergem para o mesmo custo ótimo ($6$, $5$ e $6$ saltos para $1.000$, $10.000$ e $50.000$ vértices).
- **Pesos variados ($1 \le w \le 100$):** BFS prioriza o menor número de saltos ($2$ saltos, custo $200$), enquanto Dijkstra encontra o trajeto de menor custo acumulado ($6{,}0$ em $V=1.000$ e $9{,}0$ em $V=10.000$ e $50.000$).
- **Cadeia longa:** `DFS_Recursivo` sofre `RecursionError` a partir de $V = 1.000$ (limite padrão de $1.000$ quadros), enquanto `DFS_Iterativo`, `BFS` e `Dijkstra` concluem os $50.000$ vértices sem falhas.

A análise detalhada e os gráficos completos encontram-se em [docs/relatorio_tecnico.md](docs/relatorio_tecnico.md).
