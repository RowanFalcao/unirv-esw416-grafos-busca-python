"""Estrutura padronizada de retorno e métricas dos algoritmos de busca."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ResultadoCaminho:
    """Agrupa o caminho encontrado e as métricas de execução de uma busca."""

    caminho: list[str] | None  # Sequência de vértices ou None se inalcançável
    custo_total: int | float  # Saltos (BFS/DFS) ou soma dos pesos (Dijkstra)
    nos_visitados: int  # Total de vértices efetivamente visitados
    tamanho_max_estrutura: int  # Pico da fila, pilha ou heap durante a busca
    passos: int  # Quantidade de operações/iterações contabilizadas

    @property
    def encontrado(self) -> bool:
        """Indica se existe caminho válido entre origem e destino."""
        return self.caminho is not None
