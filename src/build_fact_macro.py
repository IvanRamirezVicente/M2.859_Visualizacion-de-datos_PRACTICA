import pandas as pd
from pathlib import Path

# ==========================================
# RUTAS
# ==========================================

IPC_FILE = (
    "data/macro/raw/"
    "Indice de Precios de Consumo. Base 2021.csv"
)

UNEMPLOYMENT_FILE = (
    "data/macro/raw/"
    "Tasas de paro por distintos grupos de edad, sexo y comunidad autónoma.csv"
)

OUTPUT_FILE = (
    "data/macro/gold/fact_macro.csv"
)

# ==========================================
# FUNCIONES AUXILIARES
# ==========================================

def clean_numeric(series):
    return pd.to_numeric(
        series.astype(str)
              .str.replace(",", ".", regex=False),
        errors="coerce"
    )

# ==========================================
# IPC
# ==========================================

ipc = pd.read_csv(
    IPC_FILE,
    sep=";"
)

ipc = ipc[
    (ipc["Grupos ECOICOP"] == "Índice general")
    &
    (ipc["Tipo de dato"] == "Variación anual")
].copy()

# Conversión a número
ipc["Total"] = clean_numeric(ipc["Total"])

ipc["year"] = (
    ipc["Periodo"]
    .astype(str)
    .str[:4]
    .astype(int)
)

ipc_year = (
    ipc
    .groupby("year", as_index=False)
    .agg(
        IPC=("Total", "mean")
    )
)

# ==========================================
# PARO
# ==========================================

paro = pd.read_csv(
    UNEMPLOYMENT_FILE,
    sep=";"
)

paro["Total"] = clean_numeric(paro["Total"])

paro = paro[
    (paro["Sexo"] == "Ambos sexos")
    &
    (paro["Comunidades y Ciudades Autónomas"] == "Total Nacional")
    &
    (paro["Edad"] == "Total")
].copy()

paro["year"] = (
    paro["Periodo"]
    .astype(str)
    .str[:4]
    .astype(int)
)

paro_year = (
    paro
    .groupby("year", as_index=False)
    .agg(
        Unemployment_Rate=("Total", "mean")
    )
)

# ==========================================
# FACT MACRO
# ==========================================

fact_macro = ipc_year.merge(
    paro_year,
    on="year",
    how="inner"
)

fact_macro = fact_macro.rename(
    columns={
        "year": "Year",
        "ipc": "Inflation",
        "unemployment_rate": "Unemployment Rate"
    }
)

# ==========================================
# FILTRAR PERIODO DEL PROYECTO
# ==========================================

fact_macro = fact_macro[
    (fact_macro["Year"] >= 2015)
    &
    (fact_macro["Year"] <= 2023)
].copy()

# ==========================================
# GUARDAR
# ==========================================

Path("data/macro/gold").mkdir(
    parents=True,
    exist_ok=True
)

fact_macro.to_csv(
    OUTPUT_FILE,
    index=False
)

# ==========================================
# DEBUG
# ==========================================

print("\nFact macro generado correctamente\n")
print(fact_macro.head())
print("\nFilas:", len(fact_macro))
print("\nGuardado en:")
print(OUTPUT_FILE)