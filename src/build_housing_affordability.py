import pandas as pd
import unicodedata

def normalize_name(x):
    x = str(x)

    x = unicodedata.normalize("NFKD", x)
    x = "".join(
        c for c in x
        if not unicodedata.combining(c)
    )

    return x.upper().strip()
# =====================
# CARGAR DATOS
# =====================

income = pd.read_csv(
    "data/renta/gold/fact_indicators.csv"
)

housing = pd.read_csv(
    "data/vivienda/gold/fact_housing_prices.csv"
)

# =====================
# INDICADORES RELEVANTES
# =====================

selected_indicators = [
    "Renta neta media por hogar",
    "Renta neta media por persona",
    "Índice de Gini",
    "Población",
    "Tamaño medio del hogar"
]

income = income[
    income["indicator"].isin(
        selected_indicators
    )
].copy()

# =====================
# PIVOTAR ATLAS
# =====================

income_pivot = (
    income
    .pivot_table(
        index=[
            "municipality_name",
            "year"
        ],
        columns="indicator",
        values="value",
        aggfunc="first"
    )
    .reset_index()
)

income_pivot.columns.name = None

income_pivot = income_pivot.rename(
    columns={
        "Renta neta media por hogar":
            "household_income",

        "Renta neta media por persona":
            "income_per_person",

        "Índice de Gini":
            "gini",

        "Población":
            "population",

        "Tamaño medio del hogar":
            "household_size"
    }
)

# =====================
# AGREGAR VIVIENDA
# =====================

housing_year = (
    housing
    .groupby(
        [
            "municipality",
            "year"
        ],
        as_index=False
    )
    .agg({
        "housing_price_m2": "mean",
        "appraisals": "sum"
    })
)

# =====================
# LIMPIAR NOMBRES
# =====================

income_pivot["municipality_key"] = (
    income_pivot["municipality_name"]
    .apply(normalize_name)
)

housing_year["municipality_key"] = (
    housing_year["municipality"]
    .apply(normalize_name)
)

income_pivot["municipality_year_key"] = (
    income_pivot["municipality_key"]
    + "_"
    + income_pivot["year"].astype(str)
)

housing_year["municipality_year_key"] = (
    housing_year["municipality_key"]
    + "_"
    + housing_year["year"].astype(str)
)
# =====================
# JOIN
# =====================

fact = income_pivot.merge(
    housing_year,
    on=[
        "municipality_key",
        "year"
    ],
    how="inner"
)

# =====================
# KPIs
# =====================

fact["estimated_home_price"] = (
    fact["housing_price_m2"] * 80
)

fact["years_to_buy"] = (
    fact["estimated_home_price"]
    /
    fact["household_income"]
)

fact["affordable_m2"] = (
    fact["household_income"]
    /
    fact["housing_price_m2"]
)

# =====================
# ORDENAR
# =====================

fact = fact.sort_values(
    [
        "year",
        "municipality_name"
    ]
)

fact = fact.drop(columns=["municipality"])
# =====================
# VALIDACIÓN
# =====================

print("\nShape final:")
print(fact.shape)

print("\nColumnas:")
print(fact.columns.tolist())

print("\nPrimeras filas:")
print(fact.head())

# =====================
# EXPORTAR
# =====================

fact.to_csv(
    "data/vivienda/gold/fact_housing_affordability.csv",
    index=False
)

print(
    "\nfact_housing_affordability.csv generado correctamente"
)