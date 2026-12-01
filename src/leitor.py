"""Módulo de leitura e validação de arquivos estruturados de grafos."""

from __future__ import annotations

from pathlib import Path
import shlex
from typing import Iterable

from src.grafo import Grafo

_TIPOS_VALIDOS = {
    "ND": False,
    "D": True,
    "DIR": True,
    "DIRECIONADO": True,
}


def carregar_grafo_de_arquivo(caminho: str | Path, encoding: str = "utf-8") -> Grafo:
    """Lê um arquivo de texto estruturado e constrói uma instância de Grafo.

    Formato esperado:
        # Metadados: V E TIPO
        <V> <E> <TIPO>
        # Arestas: u v peso
        <origem> <destino> <peso>

    Args:
        caminho: Caminho para o arquivo de entrada.
        encoding: Codificação de leitura do arquivo.

    Returns:
        Instância de Grafo preenchida com os dados do arquivo.

    Raises:
        FileNotFoundError: Quando o arquivo especificado não existe.
        ValueError: Quando há erro de sintaxe, tipo ou inconsistência de metadados.
    """
    arquivo = Path(caminho)
    if not arquivo.is_file():
        raise FileNotFoundError(f"Arquivo de grafo não encontrado: '{arquivo}'.")

    with arquivo.open("r", encoding=encoding) as fluxo:
        return carregar_grafo_de_linhas(fluxo)


def carregar_grafo_de_linhas(linhas: Iterable[str]) -> Grafo:
    """Processa um iterável de linhas estruturadas e retorna um Grafo.

    Linhas vazias e comentários iniciados por '#' são ignorados.
    Nomes de vértices com espaços são suportados via aspas ou separação por tabulação.
    """
    linhas_uteis = _filtrar_linhas_uteis(linhas)
    if not linhas_uteis:
        raise ValueError("Arquivo vazio ou sem linha de metadados (<V> <E> <TIPO>).")

    num_linha_meta, linha_meta = linhas_uteis[0]
    v_esperado, e_esperado, direcionado = _interpretar_metadados(linha_meta, num_linha_meta)
    grafo = Grafo(direcionado=direcionado)

    arestas_lidas = 0
    for num_linha, conteudo in linhas_uteis[1:]:
        origem, destino, peso = _interpretar_aresta(conteudo, num_linha)
        grafo.adicionar_aresta(origem, destino, peso)
        arestas_lidas += 1

    if arestas_lidas != e_esperado:
        raise ValueError(
            f"Quantidade de arestas ({arestas_lidas}) diverge do metadado E ({e_esperado})."
        )
    if grafo.total_vertices() > v_esperado:
        raise ValueError(
            f"Quantidade de vértices ({grafo.total_vertices()}) excede o metadado V ({v_esperado})."
        )

    return grafo


def _filtrar_linhas_uteis(linhas: Iterable[str]) -> list[tuple[int, str]]:
    """Remove linhas em branco e comentários iniciados por '#', preservando o número da linha."""
    resultado: list[tuple[int, str]] = []
    for indice, linha in enumerate(linhas, start=1):
        texto = linha.strip()
        if not texto or texto.startswith("#"):
            continue
        resultado.append((indice, texto))
    return resultado


def _interpretar_metadados(linha: str, num_linha: int) -> tuple[int, int, bool]:
    """Extrai e valida V, E e TIPO da linha de cabeçalho."""
    partes = linha.split()
    if len(partes) != 3:
        raise ValueError(
            f"Linha {num_linha}: metadados inválidos '{linha}'. Esperado: <V> <E> <TIPO>."
        )

    try:
        v_esperado = int(partes[0])
        e_esperado = int(partes[1])
    except ValueError as erro:
        raise ValueError(
            f"Linha {num_linha}: V e E devem ser inteiros válidos em '{linha}'."
        ) from erro

    if v_esperado < 0 or e_esperado < 0:
        raise ValueError(f"Linha {num_linha}: V e E não podem ser negativos.")

    tipo = partes[2].upper()
    if tipo not in _TIPOS_VALIDOS:
        raise ValueError(
            f"Linha {num_linha}: tipo '{partes[2]}' inválido. Use 'ND' ou 'D'."
        )

    return v_esperado, e_esperado, _TIPOS_VALIDOS[tipo]


def _interpretar_aresta(linha: str, num_linha: int) -> tuple[str, str, float]:
    """Extrai origem, destino e peso de uma linha de aresta."""
    partes = _dividir_campos_aresta(linha, num_linha)
    if len(partes) != 3:
        raise ValueError(
            f"Linha {num_linha}: formato de aresta inválido '{linha}'. "
            "Esperado: <origem> <destino> <peso>."
        )

    origem, destino, peso_bruto = partes
    try:
        peso = float(peso_bruto)
    except ValueError as erro:
        raise ValueError(
            f"Linha {num_linha}: peso não numérico '{peso_bruto}'."
        ) from erro

    return origem, destino, peso


def _dividir_campos_aresta(linha: str, num_linha: int) -> list[str]:
    """Separa campos da aresta suportando nomes simples, tabulados ou entre aspas."""
    if "\t" in linha:
        return [campo.strip() for campo in linha.split("\t") if campo.strip()]
    if '"' in linha or "'" in linha:
        try:
            return shlex.split(linha)
        except ValueError as erro:
            raise ValueError(
                f"Linha {num_linha}: aspas não fechadas em '{linha}'."
            ) from erro
    return linha.split()
