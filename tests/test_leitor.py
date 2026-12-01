"""Testes unitários para o leitor de arquivos estruturados de grafos."""

from pathlib import Path
import tempfile
import unittest

from src.leitor import carregar_grafo_de_arquivo, carregar_grafo_de_linhas


class TestLeitorGrafo(unittest.TestCase):
    """Valida leitura de arquivos, tratamento de comentários, nomes e erros."""

    def test_carrega_arquivo_exemplo_campus(self) -> None:
        caminho = Path(__file__).resolve().parent.parent / "data" / "campus_exemplo.txt"
        grafo = carregar_grafo_de_arquivo(caminho)

        self.assertFalse(grafo.eh_direcionado())
        self.assertEqual(grafo.total_vertices(), 8)
        self.assertEqual(grafo.total_arestas(), 11)
        self.assertTrue(grafo.contem_vertice("CampusCentral"))
        self.assertTrue(grafo.contem_vertice("HospitalEscola"))

    def test_ignora_comentarios_linhas_vazias_e_suporta_espacos_com_aspas_ou_tab(self) -> None:
        linhas = [
            "",
            "# Metadados: V E TIPO",
            "3 2 D",
            "",
            "# Arestas: u v peso",
            '"Campus Central" "Servidor Borda" 4.5',
            "Servidor Borda\tHospital Escola\t7",
        ]
        grafo = carregar_grafo_de_linhas(linhas)

        self.assertTrue(grafo.eh_direcionado())
        self.assertEqual(grafo.total_vertices(), 3)
        self.assertEqual(grafo.total_arestas(), 2)
        self.assertEqual(grafo.vizinhos("Campus Central"), [("Servidor Borda", 4.5)])
        self.assertEqual(grafo.vizinhos("Servidor Borda"), [("Hospital Escola", 7.0)])

    def test_rejeita_peso_nao_positivo_no_arquivo(self) -> None:
        linhas = [
            "2 1 ND",
            "A B 0",
        ]
        with self.assertRaises(ValueError):
            carregar_grafo_de_linhas(linhas)

    def test_rejeita_divergencia_quantidade_arestas(self) -> None:
        linhas = [
            "3 2 ND",
            "A B 1",
        ]
        with self.assertRaises(ValueError):
            carregar_grafo_de_linhas(linhas)

    def test_rejeita_tipo_grafo_invalido(self) -> None:
        linhas = [
            "2 1 XYZ",
            "A B 1",
        ]
        with self.assertRaises(ValueError):
            carregar_grafo_de_linhas(linhas)

    def test_arquivo_inexistente_lanca_file_not_found(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            caminho_inexistente = Path(tmp) / "nao_existe.txt"
            with self.assertRaises(FileNotFoundError):
                carregar_grafo_de_arquivo(caminho_inexistente)


if __name__ == "__main__":
    unittest.main()
