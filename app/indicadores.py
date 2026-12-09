
import pandas as pd


def resumo_geral(df):
    receita = df["Vendas_Restaurante_R$"].sum()
    registros = len(df)
    produtos = df["Produto"].nunique()
    domingos = df.loc[df["EhDomingo"] == True, "Data"].nunique()

    return {
        "receita": receita,
        "registros": registros,
        "produtos": produtos,
        "domingos": domingos
    }


def receita_por_domingo(df):
    base = df[
        (df["EhDomingo"] == True) &
        (df["EhRepasseClube"] == False)
    ].copy()

    resultado = (
        base.groupby("Data", as_index=False)["Vendas_Restaurante_R$"]
        .sum()
        .rename(columns={"Vendas_Restaurante_R$": "Receita"})
        .sort_values("Data")
    )

    return resultado


def indicador_meta_domingo(df, meta=10000):

    meta = float(meta)

    if meta < 0:
        raise ValueError("A meta não pode ser negativa.")

    domingos = receita_por_domingo(df).copy()

    domingos["Receita"] = pd.to_numeric(
        domingos["Receita"],
        errors="coerce"
    )

    domingos = domingos.dropna(subset=["Data", "Receita"])

    domingos["Receita"] = domingos["Receita"].round(2)
    meta = round(meta, 2)

    total = len(domingos)

    acima = domingos[domingos["Receita"] > meta]
    iguais = domingos[domingos["Receita"] == meta]
    abaixo = domingos[domingos["Receita"] < meta]

    quantidade_acima = len(acima)

    percentual_acima = (
        quantidade_acima / total * 100
        if total > 0 else None
    )

    datas_acima = [
        data.strftime("%d/%m/%Y")
        for data in acima["Data"]
    ]

    return {
        "meta": meta,
        "total_domingos": total,
        "acima": quantidade_acima,
        "iguais": len(iguais),
        "abaixo": len(abaixo),
        "percentual_acima": percentual_acima,
        "datas_acima": datas_acima
    }


def comparacao_produtos_historica(df):
    """
    Compara os produtos mais e menos vendidos
    considerando todo o histórico disponível.
    """

    base = df.copy()

    base = base[
        (base["Elegivel_Ranking_Individual"] == True) &
        (base["EhRepasseClube"] == False)
    ].copy()

    base = base.dropna(subset=["Produto", "Quantidade"])

    ranking = (
        base.groupby("Produto", as_index=False)["Quantidade"]
        .sum()
        .sort_values("Quantidade", ascending=False)
        .reset_index(drop=True)
    )

    if ranking.empty:
        return {
            "mais_vendido": None,
            "menos_vendido": None,
            "ranking": ranking
        }

    maior_quantidade = ranking["Quantidade"].max()
    menor_quantidade = ranking["Quantidade"].min()

    mais_vendidos = ranking[
        ranking["Quantidade"] == maior_quantidade
    ]

    menos_vendidos = ranking[
        ranking["Quantidade"] == menor_quantidade
    ]

    return {
        "mais_vendido": mais_vendidos.to_dict("records"),
        "menos_vendido": menos_vendidos.to_dict("records"),
        "ranking": ranking
    }


def rankings_produtos_historicos(df):
    """
    Gera rankings históricos Top 10 e Bottom 10
    por faturamento e quantidade registrada.

    Considera apenas produtos elegíveis para ranking individual
    e exclui o repasse do clube.
    """

    colunas_necessarias = [
        "Produto",
        "Quantidade",
        "Vendas_Restaurante_R$",
        "Elegivel_Ranking_Individual",
        "EhRepasseClube"
    ]

    faltantes = [
        coluna for coluna in colunas_necessarias
        if coluna not in df.columns
    ]

    if faltantes:
        raise ValueError(
            f"Colunas necessárias ausentes: {faltantes}"
        )

    base = df[
        (df["Elegivel_Ranking_Individual"] == True) &
        (df["EhRepasseClube"] == False)
    ].copy()

    base["Quantidade"] = pd.to_numeric(
        base["Quantidade"],
        errors="coerce"
    )

    base["Vendas_Restaurante_R$"] = pd.to_numeric(
        base["Vendas_Restaurante_R$"],
        errors="coerce"
    )

    base = base.dropna(
        subset=[
            "Produto",
            "Quantidade",
            "Vendas_Restaurante_R$"
        ]
    )

    ranking = (
        base.groupby("Produto", as_index=False)
        .agg({
            "Quantidade": "sum",
            "Vendas_Restaurante_R$": "sum"
        })
    )

    ranking_quantidade = ranking.sort_values(
        ["Quantidade", "Produto"],
        ascending=[False, True]
    ).reset_index(drop=True)

    ranking_faturamento = ranking.sort_values(
        ["Vendas_Restaurante_R$", "Produto"],
        ascending=[False, True]
    ).reset_index(drop=True)

    return {
        "top10_quantidade": ranking_quantidade.head(10),

        "bottom10_quantidade": ranking_quantidade.tail(10).sort_values(
            ["Quantidade", "Produto"],
            ascending=[True, True]
        ).reset_index(drop=True),

        "top10_faturamento": ranking_faturamento.head(10),

        "bottom10_faturamento": ranking_faturamento.tail(10).sort_values(
            ["Vendas_Restaurante_R$", "Produto"],
            ascending=[True, True]
        ).reset_index(drop=True),

        "ranking_completo": ranking
    }


def simulacao_cenarios_vendas(
    df,
    produtos_selecionados=None,
    percentual_alternativa_1=0.10,
    percentual_alternativa_2=0.15
):
    """
    Compara o faturamento atual com duas alternativas simuladas.

    Cenário-base:
        Faturamento atual do conjunto de dados recebido.

    Alternativa 1:
        Acréscimo de 10% na receita dos produtos selecionados.

    Alternativa 2:
        Acréscimo de 15% na receita dos produtos selecionados.

    A simulação considera somente produtos elegíveis para ranking
    individual e exclui repasses do clube.
    """

    colunas_necessarias = [
        "Produto",
        "Vendas_Restaurante_R$",
        "Elegivel_Ranking_Individual",
        "EhRepasseClube"
    ]

    faltantes = [
        coluna for coluna in colunas_necessarias
        if coluna not in df.columns
    ]

    if faltantes:
        raise ValueError(
            f"Colunas necessárias ausentes: {faltantes}"
        )

    if percentual_alternativa_1 < 0 or percentual_alternativa_2 < 0:
        raise ValueError("Os percentuais não podem ser negativos.")

    base = df.copy()

    base["Vendas_Restaurante_R$"] = pd.to_numeric(
        base["Vendas_Restaurante_R$"],
        errors="coerce"
    ).fillna(0)

    faturamento_atual = base["Vendas_Restaurante_R$"].sum()

    base_simulacao = base[
        (base["Elegivel_Ranking_Individual"] == True) &
        (base["EhRepasseClube"] == False)
    ].copy()

    if produtos_selecionados is not None:
        if isinstance(produtos_selecionados, str):
            produtos_selecionados = [produtos_selecionados]

        base_simulacao = base_simulacao[
            base_simulacao["Produto"].isin(produtos_selecionados)
        ]

    receita_produtos = base_simulacao[
        "Vendas_Restaurante_R$"
    ].sum()

    incremento_1 = receita_produtos * percentual_alternativa_1
    incremento_2 = receita_produtos * percentual_alternativa_2

    return {
        "cenario_base": {
            "nome": "Cenário-base",
            "percentual": 0,
            "faturamento": round(faturamento_atual, 2),
            "incremento": 0,
            "faturamento_simulado": round(faturamento_atual, 2)
        },

        "alternativa_1": {
            "nome": "Alternativa 1",
            "percentual": percentual_alternativa_1 * 100,
            "faturamento": round(faturamento_atual, 2),
            "incremento": round(incremento_1, 2),
            "faturamento_simulado": round(
                faturamento_atual + incremento_1, 2
            )
        },

        "alternativa_2": {
            "nome": "Alternativa 2",
            "percentual": percentual_alternativa_2 * 100,
            "faturamento": round(faturamento_atual, 2),
            "incremento": round(incremento_2, 2),
            "faturamento_simulado": round(
                faturamento_atual + incremento_2, 2
            )
        },

        "receita_produtos_selecionados": round(receita_produtos, 2),
        "quantidade_produtos": base_simulacao["Produto"].nunique()
    }
