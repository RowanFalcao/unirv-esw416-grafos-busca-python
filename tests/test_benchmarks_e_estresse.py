"""Testes automatizados para cenários de benchmark, estresse e nomes compostos."""

import unittest

from benchmarks.run_benchmarks import (
    executar_bateria,
    gerar_grafo_cadeia_longa,
    medir_algoritmo,
)
from src import carregar_grafo_de_linhas, dfs


class TestBenchmarksEEstresse(unittest.TestCase):
    """Valida geradores de benchmark, comportamento sob estresse e leitura composta."""

    def test_leitor_nomes_compostos_multiplos_comentarios_e_espacos(self) -> None:
        linhas = [
            "# Cabeçalho inicial",
            "   ",
            "4 3 ND",
            "# Arestas com nomes compostos",
            '"Bloco Administrativo" "Biblioteca Central" 2.5',
            "Biblioteca Central\tLaboratório de Redes\t3.0",
            '"Laboratório de Redes" "Hospital Escola" 4.5',
        ]
        grafo = carregar_grafo_de_linhas(linhas)

        self.assertFalse(grafo.eh_direcionado())
        self.assertEqual(grafo.total_vertices(), 4)
        self.assertEqual(grafo.total_arestas(), 3)

        res = grafo.dijkstra("Bloco Administrativo", "Hospital Escola")
        self.assertTrue(res.encontrado)
        self.assertEqual(res.custo_total, 10.0)
        self.assertEqual(
            res.caminho,
            [
                "Bloco Administrativo",
                "Biblioteca Central",
                "Laboratório de Redes",
                "Hospital Escola",
            ],
        )

    def test_bateria_benchmark_volume_reduzido_valida_cenarios(self) -> None:
        registros = executar_bateria(volumes=(50,), pasta_saida=None)
        por_chave = {(r.cenario, r.algoritmo): r for r in registros}

        bfs_uni = por_chave[("pesos_uniformes", "BFS")]
        dij_uni = por_chave[("pesos_uniformes", "Dijkstra")]
        self.assertEqual(bfs_uni.custo_total, dij_uni.custo_total)  # Equivalência w=1

        bfs_var = por_chave[("pesos_variados", "BFS")]
        dij_var = por_chave[("pesos_variados", "Dijkstra")]
        self.assertEqual(bfs_var.saltos, 2)  # Menor número de saltos
        self.assertEqual(dij_var.custo_total, 4.0)  # Menor custo acumulado

    def test_estresse_cadeia_longa_dfs_iterativo_vs_recursivo(self) -> None:
        grafo = gerar_grafo_cadeia_longa(1500)

        reg_iter = medir_algoritmo(
            "cadeia_longa_estresse",
            grafo,
            "DFS_Iterativo",
            lambda g, o, d: dfs(g, o, d, recursivo=False),
            "v0",
            "v1499",
        )
        reg_rec = medir_algoritmo(
            "cadeia_longa_estresse",
            grafo,
            "DFS_Recursivo",
            lambda g, o, d: dfs(g, o, d, recursivo=True),
            "v0",
            "v1499",
        )

        self.assertEqual(reg_iter.status, "OK")
        self.assertTrue(reg_iter.encontrado)
        self.assertEqual(reg_iter.saltos, 1499)

        self.assertEqual(reg_rec.status, "RecursionError")
        self.assertFalse(reg_rec.encontrado)


if __name__ == "__main__":
    unittest.main()
