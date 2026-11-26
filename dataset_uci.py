from pathlib import Path
import pandas as pd
from ucimlrepo import fetch_ucirepo
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler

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

def projetar_pca_uci(amostra=500):
    """Mesmo processo do PCA.ipynb, aplicado ao dataset Adult."""
    df = carregar_dataset().sample(n=amostra, random_state=42)  # amostra fixa: gráfico leve e sempre igual

    X_scaled = StandardScaler().fit_transform(df[COLUNAS])
    pca = PCA(n_components=2)
    X_pca = pca.fit_transform(X_scaled)

    return {
        "variancia": [round(float(v), 4) for v in pca.explained_variance_ratio_],
        "pontos": [
            {"x": float(x), "y": float(y), "classe": classe}
            for (x, y), classe in zip(X_pca, df["income"])
        ],
    }