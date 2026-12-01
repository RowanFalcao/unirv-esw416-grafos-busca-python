"""Testes unitários para a classe Grafo."""

import math
import unittest

from src.grafo import Grafo


class TestGrafo(unittest.TestCase):
    """Valida construção, inserção, consultas e regras de integridade de Grafo."""

    def test_grafo_nao_direcionado_espelha_arestas(self) -> None:
        grafo = Grafo(direcionado=False)
        grafo.adicionar_aresta("A", "B", 5)

        self.assertFalse(grafo.eh_direcionado())
        self.assertEqual(grafo.total_vertices(), 2)
        self.assertEqual(grafo.total_arestas(), 1)
        self.assertEqual(grafo.vizinhos("A"), [("B", 5.0)])
        self.assertEqual(grafo.vizinhos("B"), [("A", 5.0)])

    def test_grafo_direcionado_mantem_sentido_unico(self) -> None:
        grafo = Grafo(direcionado=True)
        grafo.adicionar_aresta("A", "B", 3.5)

        self.assertTrue(grafo.eh_direcionado())
        self.assertEqual(grafo.vizinhos("A"), [("B", 3.5)])
        self.assertEqual(grafo.vizinhos("B"), [])
        self.assertEqual(grafo.total_arestas(), 1)

    def test_laco_em_grafo_nao_direcionado_nao_duplica_entrada(self) -> None:
        grafo = Grafo(direcionado=False)
        grafo.adicionar_aresta("A", "A", 2.0)

        self.assertEqual(grafo.vizinhos("A"), [("A", 2.0)])
        self.assertEqual(grafo.total_arestas(), 1)

    def test_rejeita_pesos_invalidos(self) -> None:
        grafo = Grafo()
        for peso_invalido in (0, 0.0, -1, -0.5, math.nan, math.inf, "3", True):
            with self.subTest(peso=peso_invalido):
                with self.assertRaises(ValueError):
                    grafo.adicionar_aresta("A", "B", peso_invalido)  # type: ignore[arg-type]

    def test_rejeita_vertice_vazio_ou_nao_string(self) -> None:
        grafo = Grafo()
        for vertice_invalido in ("", "   ", 123, None):
            with self.subTest(vertice=vertice_invalido):
                with self.assertRaises(ValueError):
                    grafo.adicionar_vertice(vertice_invalido)  # type: ignore[arg-type]

    def test_vizinhos_retorna_copia_e_falha_para_vertice_inexistente(self) -> None:
        grafo = Grafo()
        grafo.adicionar_aresta("A", "B", 1)

        vizinhos_a = grafo.vizinhos("A")
        vizinhos_a.append(("C", 9.0))
        self.assertEqual(grafo.vizinhos("A"), [("B", 1.0)])  # Lista interna preservada

        with self.assertRaises(KeyError):
            grafo.vizinhos("Z")


if __name__ == "__main__":
    unittest.main()
