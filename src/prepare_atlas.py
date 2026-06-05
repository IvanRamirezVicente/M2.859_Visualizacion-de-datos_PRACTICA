import pandas as pd


def prepare_atlas_dataset(filepath: str) -> pd.DataFrame:

    print(f"\nProcesando fichero: {filepath}")

    df = pd.read_csv(
        filepath,
        sep=";"
    )

    print("Columnas originales:")
    print(df.columns.tolist())

    # Columnas conocidas del INE
    fixed_cols = {
        "Municipios",
        "Distritos",
        "Secciones",
        "Periodo",
        "Total"
    }

    # Detectar automáticamente la columna indicador
    indicator_cols = [
        col
        for col in df.columns
        if col not in fixed_cols
    ]

    if len(indicator_cols) != 1:
        raise ValueError(
            f"No puedo detectar la columna indicador. "
            f"Columnas encontradas: {df.columns.tolist()}"
        )

    indicator_col = indicator_cols[0]

    print(f"Columna indicador detectada: {indicator_col}")

    # Renombrar
    df = df.rename(
        columns={
            "Municipios": "municipality",
            indicator_col: "indicator",
            "Periodo": "year",
            "Total": "value"
        }
    )

    # Código municipio
    df["municipality_code"] = (
        df["municipality"]
        .astype(str)
        .str.extract(r"^(\d+)")
    )

    # Nombre municipio
    df["municipality_name"] = (
        df["municipality"]
        .astype(str)
        .str.replace(
            r"^\d+\s+",
            "",
            regex=True
        )
    )

    # Convertir valor a número
    df["value"] = (
        df["value"]
        .astype(str)
        .str.replace(".", "", regex=False)
        .str.replace(",", ".", regex=False)
    )

    df["value"] = pd.to_numeric(
        df["value"],
        errors="coerce"
    )

    # Año numérico
    df["year"] = pd.to_numeric(
        df["year"],
        errors="coerce"
    )

    return df[
        [
            "municipality_code",
            "municipality_name",
            "indicator",
            "year",
            "value"
        ]
    ]