import pandas as pd
import re

FILE_PATH = "data/vivienda/raw/35103500.XLS"

xls = pd.ExcelFile(FILE_PATH)

all_data = []

for sheet in xls.sheet_names:

    print(f"Procesando {sheet}")

    try:

        df = pd.read_excel(
            FILE_PATH,
            sheet_name=sheet,
            header=15
        )

        # Nos quedamos con las columnas útiles
        df = df.iloc[:, [1, 2, 3, 5]]

        df.columns = [
            "province",
            "municipality",
            "housing_price_m2",
            "appraisals"
        ]

        # Rellenar provincias
        df["province"] = (
            df["province"]
            .ffill()
            .bfill()
        )

        # Eliminar filas vacías
        df = df.dropna(
            subset=[
                "municipality",
                "housing_price_m2"
            ]
        )

        # Eliminar filas Total
        df = df[
            ~df["municipality"]
            .astype(str)
            .str.contains(
                "Total",
                case=False,
                na=False
            )
        ]

        # Extraer trimestre y año
        match = re.match(
            r"T(\d)A(\d{4})",
            sheet
        )

        if match:

            quarter = int(
                match.group(1)
            )

            year = int(
                match.group(2)
            )

            df["quarter"] = quarter
            df["year"] = year

            df["period_id"] = (
                f"{year}Q{quarter}"
            )

        all_data.append(df)

    except Exception as e:

        print(
            f"Error en {sheet}: {e}"
        )

# Unir todas las hojas

fact = pd.concat(
    all_data,
    ignore_index=True
)

# Convertir numéricos

fact["housing_price_m2"] = pd.to_numeric(
    fact["housing_price_m2"],
    errors="coerce"
)

fact["appraisals"] = pd.to_numeric(
    fact["appraisals"],
    errors="coerce"
)

# Eliminar registros inválidos

fact = fact.dropna(
    subset=[
        "province",
        "municipality",
        "housing_price_m2"
    ]
)

# Limpiar textos

fact["province"] = (
    fact["province"]
    .astype(str)
    .str.strip()
)

fact["municipality"] = (
    fact["municipality"]
    .astype(str)
    .str.strip()
)

# Precio estimado vivienda de 80m²

fact["estimated_home_price"] = (
    fact["housing_price_m2"] * 80
)

# Ordenar

fact = fact.sort_values(
    [
        "year",
        "quarter",
        "province",
        "municipality"
    ]
)

# Validaciones

print("\nShape final:")
print(fact.shape)

print("\nMunicipios:")
print(
    fact["municipality"].nunique()
)

print("\nProvincias:")
print(
    fact["province"].nunique()
)

print("\nAños:")
print(
    fact["year"].min(),
    "-",
    fact["year"].max()
)

print("\nNulos provincia:")
print(
    fact["province"].isna().sum()
)

print("\nNulos municipio:")
print(
    fact["municipality"].isna().sum()
)

print("\nResumen precio m²:")
print(
    fact["housing_price_m2"].describe()
)

print("\nPrimeras filas:")
print(
    fact.head()
)

# Exportar

fact.to_csv(
    "data/vivienda/gold/fact_housing_prices.csv",
    index=False
)

print(
    "\nfact_housing_prices.csv generado correctamente"
)