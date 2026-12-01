"""Algoritmos de busca em grafos ponderados: BFS, DFS e Dijkstra."""

from __future__ import annotations

from collections import deque
import heapq
import math
from typing import TYPE_CHECKING

from src.resultado import ResultadoCaminho

if TYPE_CHECKING:
    from src.grafo import Grafo


def bfs(grafo: Grafo, origem: str, destino: str) -> ResultadoCaminho:
    """Executa busca em largura (FIFO) e retorna o caminho de menor número de saltos."""
    u_inicial, v_final = _validar_extremidades(grafo, origem, destino)
    if u_inicial == v_final:
        return _resultado_trivial(u_inicial)

    visitados: set[str] = {u_inicial}  # Marca vértices já enfileirados
    predecessores: dict[str, str | None] = {u_inicial: None}
    fila: deque[str] = deque([u_inicial])  # Fila FIFO para expansão por níveis
    tamanho_max = 1
    passos = 0

    while fila:
        atual = fila.popleft()
        passos += 1
        if atual == v_final:
            caminho = _reconstruir_caminho(predecessores, v_final)
            return ResultadoCaminho(
                caminho=caminho,
                custo_total=len(caminho) - 1,
                nos_visitados=len(visitados),
                tamanho_max_estrutura=tamanho_max,
                passos=passos,
            )

        for vizinho, _ in grafo.vizinhos(atual):
            passos += 1
            if vizinho not in visitados:
                visitados.add(vizinho)
                predecessores[vizinho] = atual
                fila.append(vizinho)
                if len(fila) > tamanho_max:
                    tamanho_max = len(fila)

    return ResultadoCaminho(
        caminho=None,
        custo_total=math.inf,
        nos_visitados=len(visitados),
        tamanho_max_estrutura=tamanho_max,
        passos=passos,
    )


def dfs(
    grafo: Grafo,
    origem: str,
    destino: str,
    recursivo: bool = False,
) -> ResultadoCaminho:
    """Executa busca em profundidade (LIFO) de forma iterativa ou recursiva.

    A versão iterativa (padrão) utiliza pilha explícita e evita estouro da pilha
    de chamadas do Python em cadeias longas; a versão recursiva permite observar
    esse limite no cenário de estresse.
    """
    u_inicial, v_final = _validar_extremidades(grafo, origem, destino)
    if u_inicial == v_final:
        return _resultado_trivial(u_inicial)

    if recursivo:
        return _dfs_recursiva(grafo, u_inicial, v_final)
    return _dfs_iterativa(grafo, u_inicial, v_final)


def _dfs_iterativa(grafo: Grafo, origem: str, destino: str) -> ResultadoCaminho:
    """Executa DFS com pilha explícita (LIFO)."""
    visitados: set[str] = set()
    predecessores: dict[str, str | None] = {origem: None}
    pilha: list[str] = [origem]  # Pilha LIFO explícita
    tamanho_max = 1
    passos = 0

    while pilha:
        atual = pilha.pop()
        passos += 1
        if atual in visitados:
            continue
        visitados.add(atual)

        if atual == destino:
            caminho = _reconstruir_caminho(predecessores, destino)
            return ResultadoCaminho(
                caminho=caminho,
                custo_total=len(caminho) - 1,
                nos_visitados=len(visitados),
                tamanho_max_estrutura=tamanho_max,
                passos=passos,
            )

        for vizinho, _ in reversed(grafo.vizinhos(atual)):  # Preserva ordem da lista
            passos += 1
            if vizinho not in visitados:
                predecessores[vizinho] = atual
                pilha.append(vizinho)
                if len(pilha) > tamanho_max:
                    tamanho_max = len(pilha)

    return ResultadoCaminho(
        caminho=None,
        custo_total=math.inf,
        nos_visitados=len(visitados),
        tamanho_max_estrutura=tamanho_max,
        passos=passos,
    )


def _dfs_recursiva(grafo: Grafo, origem: str, destino: str) -> ResultadoCaminho:
    """Executa DFS utilizando a pilha de chamadas recursivas."""
    visitados: set[str] = set()
    predecessores: dict[str, str | None] = {origem: None}
    tamanho_max = 0
    passos = 0

    def _visitar(atual: str, profundidade: int) -> bool:
        nonlocal tamanho_max, passos
        if profundidade > tamanho_max:
            tamanho_max = profundidade
        visitados.add(atual)
        passos += 1
        if atual == destino:
            return True

        for vizinho, _ in grafo.vizinhos(atual):
            passos += 1
            if vizinho not in visitados:
                predecessores[vizinho] = atual
                if _visitar(vizinho, profundidade + 1):
                    return True
        return False

    encontrado = _visitar(origem, 1)
    if encontrado:
        caminho = _reconstruir_caminho(predecessores, destino)
        return ResultadoCaminho(
            caminho=caminho,
            custo_total=len(caminho) - 1,
            nos_visitados=len(visitados),
            tamanho_max_estrutura=tamanho_max,
            passos=passos,
        )

    return ResultadoCaminho(
        caminho=None,
        custo_total=math.inf,
        nos_visitados=len(visitados),
        tamanho_max_estrutura=tamanho_max,
        passos=passos,
    )


def dijkstra(grafo: Grafo, origem: str, destino: str) -> ResultadoCaminho:
    """Executa o algoritmo de Dijkstra com heap de mínimo para pesos positivos."""
    u_inicial, v_final = _validar_extremidades(grafo, origem, destino)
    if u_inicial == v_final:
        return _resultado_trivial(u_inicial, custo=0.0)

    distancias: dict[str, float] = {u_inicial: 0.0}
    predecessores: dict[str, str | None] = {u_inicial: None}
    visitados: set[str] = set()
    heap: list[tuple[float, str]] = [(0.0, u_inicial)]  # Fila de prioridade (custo, nó)
    tamanho_max = 1
    passos = 0

    while heap:
        custo_atual, atual = heapq.heappop(heap)
        passos += 1
        if atual in visitados:
            continue  # Descarta entrada obsoleta já relaxada com custo menor
        visitados.add(atual)

        if atual == v_final:
            caminho = _reconstruir_caminho(predecessores, v_final)
            return ResultadoCaminho(
                caminho=caminho,
                custo_total=custo_atual,
                nos_visitados=len(visitados),
                tamanho_max_estrutura=tamanho_max,
                passos=passos,
            )

        for vizinho, peso in grafo.vizinhos(atual):
            passos += 1
            if vizinho in visitados:
                continue
            novo_custo = custo_atual + peso
            if novo_custo < distancias.get(vizinho, math.inf):
                distancias[vizinho] = novo_custo
                predecessores[vizinho] = atual
                heapq.heappush(heap, (novo_custo, vizinho))
                if len(heap) > tamanho_max:
                    tamanho_max = len(heap)

    return ResultadoCaminho(
        caminho=None,
        custo_total=math.inf,
        nos_visitados=len(visitados),
        tamanho_max_estrutura=tamanho_max,
        passos=passos,
    )


def _validar_extremidades(grafo: Grafo, origem: str, destino: str) -> tuple[str, str]:
    """Valida se origem e destino existem no grafo e retorna nomes normalizados."""
    if not grafo.contem_vertice(origem):
        raise KeyError(f"Vértice de origem '{origem}' não encontrado no grafo.")
    if not grafo.contem_vertice(destino):
        raise KeyError(f"Vértice de destino '{destino}' não encontrado no grafo.")
    return origem.strip(), destino.strip()


def _resultado_trivial(vertice: str, custo: int | float = 0) -> ResultadoCaminho:
    """Retorna resultado imediato quando origem e destino são idênticos."""
    return ResultadoCaminho(
        caminho=[vertice],
        custo_total=custo,
        nos_visitados=1,
        tamanho_max_estrutura=1,
        passos=1,
    )


def _reconstruir_caminho(
    predecessores: dict[str, str | None],
    destino: str,
) -> list[str]:
    """Reconstrói a sequência de vértices da origem até o destino."""
    caminho: list[str] = []
    atual: str | None = destino
    while atual is not None:
        caminho.append(atual)
        atual = predecessores[atual]
    caminho.reverse()
    return caminho
