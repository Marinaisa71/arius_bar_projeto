import pandas as pd
from pathlib import Path


# Localização da base original
PASTA_PROJETO = Path(__file__).resolve().parent.parent
ARQUIVO_BASE = PASTA_PROJETO / "dados" / "base_arius_original.csv"


def carregar_base():

    # Leitura da base
    df = pd.read_csv(
        ARQUIVO_BASE,
        sep=";",
        dtype=str
    )

    # Conversão dos valores monetários e quantitativos
    colunas_numericas = [
        "Quantidade",
        "Val. Unit",
        "Val. Total",
        "Cust. Unit",
        "Cust. Tot",
        "Vendas_Restaurante_R$"
    ]

    for coluna in colunas_numericas:
        df[coluna] = pd.to_numeric(
            df[coluna]
            .astype("string")
            .str.replace(".", "", regex=False)
            .str.replace(",", ".", regex=False),
            errors="coerce"
        )

    # Conversão das datas
    df["Data"] = pd.to_datetime(
        df["Data"],
        format="%d/%m/%Y",
        errors="coerce"
    )

    df["Data/Hora"] = pd.to_datetime(
        df["Data/Hora"],
        format="%d/%m/%Y %H:%M:%S",
        errors="coerce"
    )

    # Conversão dos campos booleanos
    colunas_booleanas = [
        "EhDomingo",
        "EhRepasseClube",
        "Elegivel_Ranking_Individual"
    ]

    for coluna in colunas_booleanas:
        df[coluna] = (
            df[coluna]
            .str.strip()
            .str.upper()
            .map({
                "VERDADEIRO": True,
                "FALSO": False
            })
        )

    return df
