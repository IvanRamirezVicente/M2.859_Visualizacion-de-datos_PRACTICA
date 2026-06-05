import pandas as pd
from src.extract_idescat import get_municipality_data
from src.transform import extract_ist, extract_rental_pct

municipalities = [
    "080193",  # Barcelona
    "080155",  # Badalona
    "081878"   # Sabadell
]

rows = []

for municipality in municipalities:

    print(f"Procesando {municipality}")

    data = get_municipality_data(municipality)

    ist = extract_ist(data)
    rental_pct = extract_rental_pct(data)

    rows.append(
        {
            "municipality_id": municipality,
            "ist": ist,
            "rental_pct": rental_pct
        }
    )

df = pd.DataFrame(rows)

print(df)

df.to_csv(
    "data/municipality_metrics.csv",
    index=False
)