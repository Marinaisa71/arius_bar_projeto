
import pandas as pd

# 1. Carregar a base original
arquivo = "dados/base_arius_original.csv"
df = pd.read_csv(arquivo, sep=";", dtype=str)

# 2. Converter valores monetários e quantidades
def converter_numero(coluna):
    return pd.to_numeric(
        df[coluna]
        .str.replace(".", "", regex=False)
        .str.replace(",", ".", regex=False),
        errors="coerce"
    )

colunas_numericas = [
    "Quantidade",
    "Val. Unit",
    "Val. Total",
    "Cust. Unit",
    "Cust. Tot",
    "Vendas_Restaurante_R$"
]

for coluna in colunas_numericas:
    df[coluna] = converter_numero(coluna)

# 3. Converter datas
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

# 4. Converter indicadores
colunas_booleanas = [
    "EhDomingo",
    "EhRepasseClube",
    "Elegivel_Ranking_Individual"
]

for coluna in colunas_booleanas:
    df[coluna] = df[coluna].map({
        "VERDADEIRO": True,
        "FALSO": False
    })

# 5. Apresentar auditoria
print("=" * 50)
print("AUDITORIA INICIAL - ARIÚS")
print("=" * 50)

print("Dimensões:", df.shape)
print("Período:", df["Data"].min(), "até", df["Data"].max())

print("\nValores inválidos:")
print(df[colunas_numericas].isna().sum())

print("\nIndicadores booleanos:")
for coluna in colunas_booleanas:
    print(coluna, df[coluna].value_counts(dropna=False).to_dict())

print("\nSomas financeiras:")
for coluna in ["Val. Total", "Cust. Tot", "Vendas_Restaurante_R$"]:
    print(coluna, "R$", round(df[coluna].sum(), 2))

print("\nQuantidade de registros duplicados:", df.duplicated().sum())

print("\nAuditoria concluída!")
