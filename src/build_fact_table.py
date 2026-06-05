import pandas as pd
import unicodedata
from prepare_atlas import prepare_atlas_dataset

def normalize_name(x):
    x = str(x)

    x = unicodedata.normalize("NFKD", x)
    x = "".join(
        c for c in x
        if not unicodedata.combining(c)
    )

    return x.upper().strip()

# ==========================================
# CARGA
# ==========================================

income = prepare_atlas_dataset(
    "data/renta/raw/Indicadores de renta media y mediana.csv"
)

gini = prepare_atlas_dataset(
    "data/renta/raw/Índice de Gini y Distribución de la renta P80P20.csv"
)

demographics = prepare_atlas_dataset(
    "data/renta/raw/Indicadores demográficos.csv"
)


# ==========================================
# FACT LONG
# ==========================================

fact = pd.concat(
    [
        income,
        gini,
        demographics
    ],
    ignore_index=True
)

fact.to_csv(
    "data/renta/gold/fact_indicators.csv",
    index=False
)


# ==========================================
# FACT WIDE (PIVOT)
# ==========================================

fact_wide = (
    fact
    .pivot_table(
        index=[
            "municipality_code",
            "municipality_name",
            "year"
        ],
        columns="indicator",
        values="value",
        aggfunc="first"
    )
    .reset_index()
)

# elimina nombre del índice de columnas
fact_wide.columns.name = None

fact_wide["municipality_key"] = (
    fact_wide["municipality_name"]
    .apply(normalize_name)
)

fact_wide["municipality_year_key"] = (
    fact_wide["municipality_key"]
    + "_"
    + fact_wide["year"].astype(str)
)

# ==========================================
# LIMPIAR NOMBRES DE COLUMNAS
# ==========================================

fact_wide.columns = [
    col.strip()
       .replace(" ", "_")
       .replace("%", "pct")
       .replace("/", "_")
       .replace("-", "_")
       .replace(",", "")
       .replace("(", "")
       .replace(")", "")
       .lower()
    for col in fact_wide.columns
]


# ==========================================
# GUARDAR
# ==========================================

fact_wide.to_csv(
    "data/renta/gold/fact_indicators_wide.csv",
    index=False
)


# ==========================================
# INFO
# ==========================================

print("\nFACT LONG")
print(fact.shape)

print("\nFACT WIDE")
print(fact_wide.shape)

print("\nColumnas:")
print(fact_wide.columns.tolist())

print("\nPrimeras filas:")
print(fact_wide.head())