"""Módulo de modelagem de grafos ponderados positivos por lista de adjacência."""

from __future__ import annotations

import math
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from src.resultado import ResultadoCaminho


class Grafo:
    """Representa um grafo ponderado positivo por meio de lista de adjacência."""

    def __init__(self, direcionado: bool = True) -> None:
        """Inicializa o grafo vazio.

        Args:
            direcionado: Indica se as arestas possuem orientação única.
        """
        self._direcionado = bool(direcionado)  # Define orientação das arestas
        self._adjacencias: dict[str, list[tuple[str, float]]] = {}  # Lista de adjacência
        self._total_arestas = 0  # Contador lógico de arestas inseridas

    def eh_direcionado(self) -> bool:
        """Retorna True se o grafo for direcionado e False caso contrário."""
        return self._direcionado

    def adicionar_vertice(self, vertice: str) -> None:
        """Adiciona um vértice ao grafo caso ainda não exista.

        Args:
            vertice: Identificador textual não vazio do vértice.

        Raises:
            ValueError: Quando o identificador do vértice é inválido.
        """
        nome = self._validar_vertice(vertice)
        if nome not in self._adjacencias:
            self._adjacencias[nome] = []  # Inicializa lista de vizinhos vazia

    def adicionar_aresta(self, origem: str, destino: str, peso: float) -> None:
        """Adiciona uma aresta ponderada positiva entre origem e destino.

        Args:
            origem: Vértice de partida da aresta.
            destino: Vértice de chegada da aresta.
            peso: Valor numérico estritamente positivo (w > 0).

        Raises:
            ValueError: Quando vértices ou peso são inválidos.
        """
        u = self._validar_vertice(origem)
        v = self._validar_vertice(destino)
        w = self._validar_peso(peso)

        self.adicionar_vertice(u)
        self.adicionar_vertice(v)

        self._adjacencias[u].append((v, w))  # Registra aresta de u para v
        if not self._direcionado and u != v:
            self._adjacencias[v].append((u, w))  # Espelha aresta em grafos ND

        self._total_arestas += 1

    def contem_vertice(self, vertice: str) -> bool:
        """Verifica se o vértice pertence ao grafo."""
        return isinstance(vertice, str) and vertice.strip() in self._adjacencias

    def vizinhos(self, vertice: str) -> list[tuple[str, float]]:
        """Retorna cópia da lista de adjacências (vizinho, peso) do vértice.

        Args:
            vertice: Identificador do vértice consultado.

        Raises:
            KeyError: Quando o vértice não existe no grafo.
        """
        nome = self._validar_vertice(vertice)
        if nome not in self._adjacencias:
            raise KeyError(f"Vértice '{nome}' não encontrado no grafo.")
        return list(self._adjacencias[nome])  # Evita mutação externa da lista interna

    def vertices(self) -> list[str]:
        """Retorna a lista de identificadores de todos os vértices do grafo."""
        return list(self._adjacencias.keys())

    def total_vertices(self) -> int:
        """Retorna a quantidade total de vértices cadastrados."""
        return len(self._adjacencias)

    def total_arestas(self) -> int:
        """Retorna a quantidade lógica total de arestas inseridas."""
        return self._total_arestas

    def bfs(self, origem: str, destino: str) -> ResultadoCaminho:
        """Executa busca em largura (FIFO) entre origem e destino."""
        from src.algoritmos import bfs

        return bfs(self, origem, destino)

    def dfs(
        self,
        origem: str,
        destino: str,
        recursivo: bool = False,
    ) -> ResultadoCaminho:
        """Executa busca em profundidade (LIFO) entre origem e destino."""
        from src.algoritmos import dfs

        return dfs(self, origem, destino, recursivo=recursivo)

    def dijkstra(self, origem: str, destino: str) -> ResultadoCaminho:
        """Executa o algoritmo de Dijkstra entre origem e destino."""
        from src.algoritmos import dijkstra

        return dijkstra(self, origem, destino)

    @staticmethod
    def _validar_vertice(vertice: str) -> str:
        """Valida e normaliza o identificador de um vértice."""
        if not isinstance(vertice, str):
            raise ValueError("O identificador do vértice deve ser uma string.")
        nome = vertice.strip()
        if not nome:
            raise ValueError("O identificador do vértice não pode ser vazio.")
        return nome

    @staticmethod
    def _validar_peso(peso: float) -> float:
        """Valida se o peso é numérico, finito e estritamente positivo (w > 0)."""
        if isinstance(peso, bool) or not isinstance(peso, (int, float)):
            raise ValueError(f"Peso inválido '{peso}': deve ser um valor numérico.")
        valor = float(peso)
        if not math.isfinite(valor) or valor <= 0:
            raise ValueError(f"Peso inválido '{peso}': deve ser finito e maior que zero.")
        return valor

    def __repr__(self) -> str:
        """Retorna representação resumida da instância do grafo."""
        tipo = "D" if self._direcionado else "ND"
        return f"Grafo(tipo={tipo!r}, vertices={self.total_vertices()}, arestas={self._total_arestas})"
