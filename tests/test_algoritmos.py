"""Testes unitários para os algoritmos BFS, DFS e Dijkstra e ResultadoCaminho."""

import math
from pathlib import Path
import unittest

from src import Grafo, ResultadoCaminho, bfs, carregar_grafo_de_arquivo, dfs, dijkstra


class TestAlgoritmosBusca(unittest.TestCase):
    """Valida corretude, métricas e casos de borda de BFS, DFS e Dijkstra."""

    def test_campus_exemplo_bfs_dfs_dijkstra(self) -> None:
        caminho_arquivo = (
            Path(__file__).resolve().parent.parent / "data" / "campus_exemplo.txt"
        )
        grafo = carregar_grafo_de_arquivo(caminho_arquivo)

        res_bfs = grafo.bfs("CampusCentral", "HospitalEscola")
        res_dfs = grafo.dfs("CampusCentral", "HospitalEscola")
        res_dfs_rec = grafo.dfs("CampusCentral", "HospitalEscola", recursivo=True)
        res_dijkstra = grafo.dijkstra("CampusCentral", "HospitalEscola")

        for resultado in (res_bfs, res_dfs, res_dfs_rec, res_dijkstra):
            self.assertIsInstance(resultado, ResultadoCaminho)
            self.assertTrue(resultado.encontrado)
            self.assertIsNotNone(resultado.caminho)
            self.assertEqual(resultado.caminho[0], "CampusCentral")
            self.assertEqual(resultado.caminho[-1], "HospitalEscola")
            self.assertGreaterEqual(resultado.nos_visitados, 2)
            self.assertGreaterEqual(resultado.tamanho_max_estrutura, 1)
            self.assertGreaterEqual(resultado.passos, 2)

        self.assertEqual(res_bfs.custo_total, 3)  # Mínimo de saltos no grafo de exemplo
        self.assertEqual(
            res_dijkstra.caminho,
            ["CampusCentral", "BlocoEngenharia", "LaboratorioInfo", "HospitalEscola"],
        )
        self.assertEqual(res_dijkstra.custo_total, 11.0)

    def test_pesos_uniformes_equivalencia_bfs_e_dijkstra(self) -> None:
        grafo = Grafo(direcionado=False)
        for u, v in [("A", "B"), ("B", "D"), ("A", "C"), ("C", "E"), ("E", "D")]:
            grafo.adicionar_aresta(u, v, 1)

        res_bfs = bfs(grafo, "A", "D")
        res_dijkstra = dijkstra(grafo, "A", "D")

        self.assertEqual(res_bfs.caminho, ["A", "B", "D"])
        self.assertEqual(res_dijkstra.caminho, ["A", "B", "D"])
        self.assertEqual(res_bfs.custo_total, 2)
        self.assertEqual(res_dijkstra.custo_total, 2.0)

    def test_pesos_variados_bfs_min_saltos_vs_dijkstra_min_custo(self) -> None:
        grafo = Grafo(direcionado=True)
        grafo.adicionar_aresta("S", "T", 100)  # 1 salto, custo alto
        grafo.adicionar_aresta("S", "A", 1)
        grafo.adicionar_aresta("A", "B", 2)
        grafo.adicionar_aresta("B", "T", 3)  # 3 saltos, custo total 6

        res_bfs = grafo.bfs("S", "T")
        res_dijkstra = grafo.dijkstra("S", "T")

        self.assertEqual(res_bfs.caminho, ["S", "T"])
        self.assertEqual(res_bfs.custo_total, 1)

        self.assertEqual(res_dijkstra.caminho, ["S", "A", "B", "T"])
        self.assertEqual(res_dijkstra.custo_total, 6.0)

    def test_grafo_direcionado_respeita_orientacao(self) -> None:
        grafo = Grafo(direcionado=True)
        grafo.adicionar_aresta("A", "B", 2)
        grafo.adicionar_aresta("B", "C", 2)

        for algoritmo in (bfs, dfs, dijkstra):
            with self.subTest(algoritmo=algoritmo.__name__):
                res_ida = algoritmo(grafo, "A", "C")
                res_volta = algoritmo(grafo, "C", "A")
                self.assertEqual(res_ida.caminho, ["A", "B", "C"])
                self.assertIsNone(res_volta.caminho)
                self.assertFalse(res_volta.encontrado)
                self.assertTrue(math.isinf(res_volta.custo_total))

    def test_origem_igual_destino_retorna_resultado_trivial(self) -> None:
        grafo = Grafo(direcionado=False)
        grafo.adicionar_vertice("Unico")

        for algoritmo in (bfs, dfs, dijkstra):
            with self.subTest(algoritmo=algoritmo.__name__):
                resultado = algoritmo(grafo, "Unico", "Unico")
                self.assertEqual(resultado.caminho, ["Unico"])
                self.assertEqual(resultado.custo_total, 0)
                self.assertEqual(resultado.nos_visitados, 1)
                self.assertEqual(resultado.tamanho_max_estrutura, 1)
                self.assertEqual(resultado.passos, 1)

    def test_grafo_desconexo_retorna_caminho_none(self) -> None:
        grafo = Grafo(direcionado=False)
        grafo.adicionar_aresta("A", "B", 1)
        grafo.adicionar_aresta("C", "D", 1)

        for res in (
            grafo.bfs("A", "D"),
            grafo.dfs("A", "D"),
            grafo.dfs("A", "D", recursivo=True),
            grafo.dijkstra("A", "D"),
        ):
            self.assertIsNone(res.caminho)
            self.assertTrue(math.isinf(res.custo_total))
            self.assertEqual(res.nos_visitados, 2)

    def test_vertice_inexistente_lanca_key_error(self) -> None:
        grafo = Grafo()
        grafo.adicionar_aresta("A", "B", 1)

        for algoritmo in (bfs, dfs, dijkstra):
            with self.subTest(algoritmo=algoritmo.__name__):
                with self.assertRaises(KeyError):
                    algoritmo(grafo, "X", "B")
                with self.assertRaises(KeyError):
                    algoritmo(grafo, "A", "Y")


if __name__ == "__main__":
    unittest.main()
