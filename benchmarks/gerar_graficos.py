"""Gera gráficos comparativos (Tempo x Vértices x Memória) a partir do CSV de benchmarks."""

from __future__ import annotations

import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

RAIZ = Path(__file__).resolve().parent.parent
ARQUIVO_CSV = RAIZ / "resultados" / "benchmarks_resultados.csv"
PASTA_FIGURAS = RAIZ / "docs" / "figuras"

CENARIOS_TITULOS = {
    "pesos_uniformes": "Cenário 1: Pesos Uniformes (w = 1)",
    "pesos_variados": "Cenário 2: Pesos Variados (1 ≤ w ≤ 100)",
    "cadeia_longa_estresse": "Cenário 3: Estresse (Cadeia Longa)",
}

CORES = {
    "BFS": "#1f77b4",
    "DFS_Iterativo": "#ff7f0e",
    "Dijkstra": "#2ca02c",
    "DFS_Recursivo": "#d62728",
}


def carregar_registros(caminho: Path) -> list[dict[str, str]]:
    """Lê os registros de benchmark do arquivo CSV."""
    with caminho.open("r", encoding="utf-8") as arquivo:
        return list(csv.DictReader(arquivo))


def plotar_metrica_por_cenario(
    registros: list[dict[str, str]],
    campo_y: str,
    rotulo_y: str,
    titulo_geral: str,
    arquivo_saida: Path,
) -> None:
    """Gera figura comparativa com um subplot para cada cenário de benchmark."""
    fig, eixos = plt.subplots(1, 3, figsize=(15, 4.6), constrained_layout=True)
    fig.suptitle(titulo_geral, fontsize=13, fontweight="bold")

    for eixo, (cenario, titulo) in zip(eixos, CENARIOS_TITULOS.items()):
        dados_cenario = [r for r in registros if r["cenario"] == cenario and r["status"] == "OK"]
        algoritmos = sorted({r["algoritmo"] for r in dados_cenario})

        for algoritmo in algoritmos:
            serie = sorted(
                (r for r in dados_cenario if r["algoritmo"] == algoritmo),
                key=lambda item: int(item["vertices"]),
            )
            xs = np.array([int(r["vertices"]) for r in serie])
            ys = np.array([float(r[campo_y]) for r in serie])
            eixo.plot(
                xs,
                ys,
                marker="o",
                linewidth=2,
                label=algoritmo,
                color=CORES.get(algoritmo, "#333333"),
            )

        eixo.set_title(titulo, fontsize=10.5)
        eixo.set_xlabel("Vértices (V)")
        eixo.set_ylabel(rotulo_y)
        eixo.set_xticks([1000, 10000, 50000])
        eixo.grid(True, linestyle="--", alpha=0.4)
        eixo.legend(fontsize=8.5)

    arquivo_saida.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(arquivo_saida, dpi=200)
    plt.close(fig)


def main() -> None:
    """Executa a geração de todas as figuras comparativas."""
    registros = carregar_registros(ARQUIVO_CSV)
    plotar_metrica_por_cenario(
        registros,
        campo_y="tempo_execucao_s",
        rotulo_y="Tempo de Execução (s)",
        titulo_geral="Tempo de Execução × Volume de Vértices (BFS, DFS e Dijkstra)",
        arquivo_saida=PASTA_FIGURAS / "tempo_vs_vertices.png",
    )
    plotar_metrica_por_cenario(
        registros,
        campo_y="memoria_pico_kb",
        rotulo_y="Pico de Memória (KB)",
        titulo_geral="Consumo de Memória × Volume de Vértices (BFS, DFS e Dijkstra)",
        arquivo_saida=PASTA_FIGURAS / "memoria_vs_vertices.png",
    )
    plotar_metrica_por_cenario(
        registros,
        campo_y="passos",
        rotulo_y="Contagem de Passos",
        titulo_geral="Contagem de Passos × Volume de Vértices (BFS, DFS e Dijkstra)",
        arquivo_saida=PASTA_FIGURAS / "passos_vs_vertices.png",
    )
    print(f"Gráficos gerados com sucesso em '{PASTA_FIGURAS}'.")


if __name__ == "__main__":
    main()
