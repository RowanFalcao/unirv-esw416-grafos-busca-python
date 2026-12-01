# Relatório Técnico: Análise Comparativa de BFS, DFS e Dijkstra em Grafos Ponderados

**Disciplina:** Estrutura de Dados II (ESW416) — FASOFT / UniRV (5° Período)  
**Docente:** Prof. Me. Sandro Silva Moreira  
**Discente:** Rowan Falcão  

---

## 1. Introdução e Modelagem

Este relatório analisa o comportamento empírico dos algoritmos de busca em largura (**BFS**), busca em profundidade (**DFS**) e menor caminho de **Dijkstra** aplicados a grafos esparsos com pesos estritamente positivos ($w > 0$). A modelagem adotou **lista de adjacência** sobre dicionários Python (`dict[str, list[tuple[str, float]]]`), assegurando consumo de memória $O(V + E)$ adequado a grafos esparsos de grande porte, com suporte a grafos direcionados (`D`) e não direcionados (`ND`).

Todas as buscas retornam a estrutura imutável `ResultadoCaminho`, padronizando: caminho encontrado, custo total (número de saltos em BFS/DFS; soma dos pesos em Dijkstra), total de nós visitados, tamanho máximo da estrutura de controle (fila FIFO, pilha LIFO ou heap de mínimo) e contagem de passos.

## 2. Metodologia e Ambiente Experimental

Os experimentos foram executados em ambiente controlado: **Dell G15 5530**, processador **Intel Core i5-13450HX**, **16 GB RAM**, **Windows (build 26300)** e **Python 3.13.9** (limite padrão de recursão de $1.000$ quadros). Avaliaram-se volumes crescentes ($V \in \{1.000, 10.000, 50.000\}$) em três cenários determinísticos (`seed = 42`):

1. **Pesos uniformes ($w = 1$):** grafo não direcionado conectado com $E \approx 3V$ arestas.
2. **Pesos variados ($1 \le w \le 100$):** grafo direcionado contendo atalho de 2 saltos com peso elevado ($200$) e rota alternativa de múltiplos saltos com peso unitário.
3. **Estresse em cadeia longa:** grafo direcionado linear $v_0 \to v_1 \to \dots \to v_{V-1}$ ($E = V - 1$).

As medições utilizaram `time.perf_counter()`, `time.process_time()` e `tracemalloc` (pico de alocação em KB).

## 3. Análise Crítica dos Resultados Empíricos

### 3.1 Equivalência em Pesos Uniformes ($w = 1$)
No Cenário 1, BFS e Dijkstra produziram trajetos de exatamente mesmo custo ótimo ($6$, $5$ e $6$ saltos para $V = 1.000$, $10.000$ e $50.000$). Contudo, o BFS apresentou menor tempo e menor consumo de memória em todos os volumes (em $V = 50.000$: $0{,}3977\text{ s}$ e $5083{,}0\text{ KB}$ no BFS contra $0{,}6559\text{ s}$ e $8976{,}4\text{ KB}$ no Dijkstra), pois a fila FIFO opera em $O(1)$ amortizado por inserção/remoção, evitando o custo logarítmico $O(\log V)$ e o dicionário de distâncias da heap de mínimo. O DFS iterativo encontrou caminhos subótimos ($691$, $6.687$ e $36.131$ saltos), confirmando sua inadequação para minimização de distância.

### 3.2 Saltos versus Custo Ponderado ($1 \le w \le 100$)
No Cenário 2, o BFS manteve a seleção pelo menor número de arestas ($2$ saltos, custo acumulado $200$), independentemente dos pesos atribuídos. O algoritmo de Dijkstra, por outro lado, expandiu vértices em ordem crescente de custo acumulado, identificando as rotas ótimas de menor peso ($6{,}0$ em $V = 1.000$ e $9{,}0$ em $V = 10.000$ e $50.000$), mesmo exigindo mais saltos ($6$ a $9$ arestas).

### 3.3 Estresse em Cadeia Longa: Recursão e Retenção de Fronteira
No Cenário 3, o `DFS_Recursivo` falhou com `RecursionError` nos três volumes ($1.000$, $10.000$ e $50.000$), pois a profundidade linear excede o limite de pilha de chamadas do interpretador Python ($1.000$). Em contrapartida, o `DFS_Iterativo` (pilha explícita em lista) concluiu todos os volumes sem estouro ($0{,}1942\text{ s}$ e $4864{,}5\text{ KB}$ em $V = 50.000$). Quanto à retenção de fronteira, em uma cadeia linear cada vértice possui grau de saída $1$, mantendo o tamanho máximo da fila do BFS e da heap do Dijkstra em $O(1)$, enquanto a memória total cresce linearmente com $V$ devido aos conjuntos de visitados e predecessores ($4865{,}3\text{ KB}$ no BFS e $7764{,}0\text{ KB}$ no Dijkstra em $V = 50.000$).

### 3.4 Comparativo Gráfico (Tempo × Vértices × Memória)

![Tempo de Execução x Vértices](figuras/tempo_vs_vertices.png)

![Consumo de Memória x Vértices](figuras/memoria_vs_vertices.png)

![Contagem de Passos x Vértices](figuras/passos_vs_vertices.png)

## 4. Aplicações Práticas em Engenharia de Software

- **Roteamento de pacotes em redes (Dijkstra):** protocolos de estado de enlace como o OSPF modelam roteadores e enlaces com métricas ponderadas (latência, perda ou banda), empregando Dijkstra para calcular árvores de menor custo acumulado.
- **Web Crawlers (BFS):** indexadores web exploram páginas por níveis de distância a partir de URLs semente utilizando filas FIFO, priorizando cobertura ampla de domínios próximos antes de aprofundar em caminhos extensos.
- **Garbage Collection — Mark-and-Sweep (DFS / BFS):** coletores de lixo percorrem o grafo de referências de objetos a partir de raízes (*GC roots*) para marcar objetos alcançáveis; implementações iterativas com pilha explícita são essenciais para evitar estouro de pilha em estruturas profundamente encadeadas.
- **Recomendação de conexões sociais (BFS / Dijkstra):** redes sociais utilizam BFS para calcular graus de separação (conexões de 2° e 3° grau em grafos não ponderados) e variantes ponderadas por afinidade ou frequência de interação para ranquear sugestões.

## 5. Conclusão

Os resultados confirmam o compromisso clássico entre simplicidade operacional e otimalidade ponderada: o BFS é a escolha mais eficiente em grafos não ponderados ou de peso uniforme ($O(V + E)$), o Dijkstra é indispensável quando pesos heterogêneos definem o custo real do trajeto ($O((V + E)\log V)$), e o DFS exige implementação iterativa em sistemas sujeitos a grafos profundos para garantir robustez contra limites de pilha de execução.
