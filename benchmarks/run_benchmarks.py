"""Script reproduzível de benchmarks para BFS, DFS e Dijkstra em escala crescente."""

from __future__ import annotations

import csv
from dataclasses import asdict, dataclass
import json
from pathlib import Path
import platform
import random
import sys
import time
import tracemalloc
from typing import Callable

RAIZ_PROJETO = Path(__file__).resolve().parent.parent
if str(RAIZ_PROJETO) not in sys.path:
    sys.path.insert(0, str(RAIZ_PROJETO))

from src.algoritmos import bfs, dfs, dijkstra  # noqa: E402
from src.grafo import Grafo  # noqa: E402
from src.resultado import ResultadoCaminho  # noqa: E402

VOLUMES_PADRAO = (1_000, 10_000, 50_000)


@dataclass(frozen=True, slots=True)
class RegistroBenchmark:
    """Armazena métricas coletadas em uma execução individual de benchmark."""

    cenario: str
    vertices: int
    arestas: int
    algoritmo: str
    status: str
    encontrado: bool
    custo_total: float | None
    saltos: int | None
    nos_visitados: int
    tamanho_max_estrutura: int
    passos: int
    tempo_execucao_s: float
    tempo_cpu_s: float
    memoria_pico_kb: float


def gerar_grafo_pesos_uniformes(num_vertices: int, seed: int = 42) -> Grafo:
    """Gera grafo esparso conectado com pesos uniformes (w = 1)."""
    rng = random.Random(seed)
    grafo = Grafo(direcionado=False)
    for i in range(num_vertices):
        grafo.adicionar_vertice(f"v{i}")

    for i in range(1, num_vertices):
        pai = rng.randrange(0, i)
        grafo.adicionar_aresta(f"v{pai}", f"v{i}", 1)  # Garante conectividade

    arestas_extras = num_vertices * 2
    for _ in range(arestas_extras):
        u = rng.randrange(0, num_vertices)
        v = rng.randrange(0, num_vertices)
        if u != v:
            grafo.adicionar_aresta(f"v{u}", f"v{v}", 1)

    return grafo


def gerar_grafo_pesos_variados(num_vertices: int, seed: int = 42) -> Grafo:
    """Gera grafo esparso com pesos variados (1 <= w <= 100).

    Inclui rota direta de poucos saltos com custo alto e rota alternativa mais
    longa em saltos com custo baixo para evidenciar a divergência BFS vs. Dijkstra.
    """
    rng = random.Random(seed)
    grafo = Grafo(direcionado=True)
    for i in range(num_vertices):
        grafo.adicionar_vertice(f"v{i}")

    origem = "v0"
    destino = f"v{num_vertices - 1}"
    intermediario_caro = "v1"

    grafo.adicionar_aresta(origem, intermediario_caro, 100)  # 2 saltos, custo 200
    grafo.adicionar_aresta(intermediario_caro, destino, 100)

    passos_baratos = min(8, max(3, num_vertices // 200))
    anterior = origem
    for idx in range(2, passos_baratos + 2):
        atual = f"v{idx}"
        grafo.adicionar_aresta(anterior, atual, 1)
        anterior = atual
    grafo.adicionar_aresta(anterior, destino, 1)  # Mais saltos, custo muito menor

    for i in range(num_vertices - 1):
        if i in (0, 1):
            continue
        grafo.adicionar_aresta(f"v{i}", f"v{i + 1}", rng.randint(10, 100))

    for _ in range(num_vertices * 2):
        u = rng.randrange(0, num_vertices)
        v = rng.randrange(0, num_vertices)
        if u != v and not (u == 0 and v == num_vertices - 1):
            grafo.adicionar_aresta(f"v{u}", f"v{v}", rng.randint(10, 100))

    return grafo


def gerar_grafo_cadeia_longa(num_vertices: int) -> Grafo:
    """Gera grafo esparso em cadeia linear (v0 -> v1 -> ... -> v_{n-1})."""
    grafo = Grafo(direcionado=True)
    for i in range(num_vertices):
        grafo.adicionar_vertice(f"v{i}")
    for i in range(num_vertices - 1):
        grafo.adicionar_aresta(f"v{i}", f"v{i + 1}", 1)
    return grafo


def medir_algoritmo(
    cenario: str,
    grafo: Grafo,
    nome_algoritmo: str,
    funcao: Callable[[Grafo, str, str], ResultadoCaminho],
    origem: str,
    destino: str,
) -> RegistroBenchmark:
    """Executa um algoritmo sob medição de tempo de CPU, parede e pico de memória."""
    tracemalloc.start()
    inicio_cpu = time.process_time()
    inicio_wall = time.perf_counter()

    try:
        resultado = funcao(grafo, origem, destino)
        status = "OK"
    except RecursionError:
        resultado = None
        status = "RecursionError"

    fim_wall = time.perf_counter()
    fim_cpu = time.process_time()
    _, pico_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    if resultado is None:
        return RegistroBenchmark(
            cenario=cenario,
            vertices=grafo.total_vertices(),
            arestas=grafo.total_arestas(),
            algoritmo=nome_algoritmo,
            status=status,
            encontrado=False,
            custo_total=None,
            saltos=None,
            nos_visitados=0,
            tamanho_max_estrutura=sys.getrecursionlimit(),
            passos=0,
            tempo_execucao_s=round(fim_wall - inicio_wall, 6),
            tempo_cpu_s=round(fim_cpu - inicio_cpu, 6),
            memoria_pico_kb=round(pico_bytes / 1024, 2),
        )

    custo = None if resultado.caminho is None else float(resultado.custo_total)
    saltos = None if resultado.caminho is None else len(resultado.caminho) - 1
    return RegistroBenchmark(
        cenario=cenario,
        vertices=grafo.total_vertices(),
        arestas=grafo.total_arestas(),
        algoritmo=nome_algoritmo,
        status=status,
        encontrado=resultado.encontrado,
        custo_total=custo,
        saltos=saltos,
        nos_visitados=resultado.nos_visitados,
        tamanho_max_estrutura=resultado.tamanho_max_estrutura,
        passos=resultado.passos,
        tempo_execucao_s=round(fim_wall - inicio_wall, 6),
        tempo_cpu_s=round(fim_cpu - inicio_cpu, 6),
        memoria_pico_kb=round(pico_bytes / 1024, 2),
    )


def executar_bateria(
    volumes: tuple[int, ...] = VOLUMES_PADRAO,
    pasta_saida: Path | None = None,
) -> list[RegistroBenchmark]:
    """Executa todos os cenários para os volumes especificados e exporta resultados."""
    registros: list[RegistroBenchmark] = []

    for volume in volumes:
        origem = "v0"
        destino = f"v{volume - 1}"

        grafo_uniforme = gerar_grafo_pesos_uniformes(volume)
        for nome, fn in (
            ("BFS", bfs),
            ("DFS_Iterativo", lambda g, o, d: dfs(g, o, d, recursivo=False)),
            ("Dijkstra", dijkstra),
        ):
            registros.append(
                medir_algoritmo("pesos_uniformes", grafo_uniforme, nome, fn, origem, destino)
            )

        grafo_variado = gerar_grafo_pesos_variados(volume)
        for nome, fn in (
            ("BFS", bfs),
            ("DFS_Iterativo", lambda g, o, d: dfs(g, o, d, recursivo=False)),
            ("Dijkstra", dijkstra),
        ):
            registros.append(
                medir_algoritmo("pesos_variados", grafo_variado, nome, fn, origem, destino)
            )

        grafo_cadeia = gerar_grafo_cadeia_longa(volume)
        for nome, fn in (
            ("BFS", bfs),
            ("DFS_Iterativo", lambda g, o, d: dfs(g, o, d, recursivo=False)),
            ("DFS_Recursivo", lambda g, o, d: dfs(g, o, d, recursivo=True)),
            ("Dijkstra", dijkstra),
        ):
            registros.append(
                medir_algoritmo("cadeia_longa_estresse", grafo_cadeia, nome, fn, origem, destino)
            )

    if pasta_saida is not None:
        exportar_resultados(registros, pasta_saida)

    return registros


def exportar_resultados(registros: list[RegistroBenchmark], pasta_saida: Path) -> None:
    """Persiste os resultados em CSV e JSON com metadados do ambiente."""
    pasta_saida.mkdir(parents=True, exist_ok=True)
    caminho_csv = pasta_saida / "benchmarks_resultados.csv"
    caminho_json = pasta_saida / "benchmarks_resumo.json"

    campos = list(RegistroBenchmark.__dataclass_fields__.keys())
    with caminho_csv.open("w", newline="", encoding="utf-8") as arquivo_csv:
        escritor = csv.DictWriter(arquivo_csv, fieldnames=campos)
        escritor.writeheader()
        for reg in registros:
            escritor.writerow(asdict(reg))

    payload = {
        "ambiente": {
            "sistema_operacional": f"{platform.system()} {platform.release()} ({platform.version()})",
            "arquitetura": platform.machine(),
            "python": platform.python_version(),
            "limite_recursao_padrao": sys.getrecursionlimit(),
            "hardware_referencia": "Dell G15 5530 | Intel Core i5-13450HX | 16 GB RAM",
        },
        "registros": [asdict(reg) for reg in registros],
    }
    with caminho_json.open("w", encoding="utf-8") as arquivo_json:
        json.dump(payload, arquivo_json, indent=2, ensure_ascii=False)


def main() -> None:
    """Ponto de entrada CLI para execução completa dos benchmarks."""
    pasta_saida = RAIZ_PROJETO / "resultados"
    registros = executar_bateria(VOLUMES_PADRAO, pasta_saida=pasta_saida)
    print(f"Benchmarks concluídos: {len(registros)} execuções registradas em '{pasta_saida}'.")
    for reg in registros:
        print(
            f"[{reg.cenario}] V={reg.vertices} | {reg.algoritmo} | "
            f"status={reg.status} | custo={reg.custo_total} | saltos={reg.saltos} | "
            f"t_wall={reg.tempo_execucao_s}s | mem_pico={reg.memoria_pico_kb}KB | "
            f"passos={reg.passos}"
        )


if __name__ == "__main__":
    main()
