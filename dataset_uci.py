from pathlib import Path
import pandas as pd
from ucimlrepo import fetch_ucirepo

ARQUIVO = Path("dados_adult.csv")
COLUNAS = ["age", "education-num", "capital-gain", "capital-loss", "hours-per-week"]


def carregar_dataset():
    """Baixa o Adult (UCI id=2) na primeira vez, salva em CSV e depois lê do arquivo."""
    if ARQUIVO.exists():
        return pd.read_csv(ARQUIVO)

    adult = fetch_ucirepo(id=2)
    df = adult.data.features[COLUNAS].copy()
    df["income"] = adult.data.targets["income"].str.rstrip(".")  # remove pontos sobrando nos rótulos
    df.to_csv(ARQUIVO, index=False)
    return df