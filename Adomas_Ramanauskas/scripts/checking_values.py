import pandas as pd
from pathlib import Path

root = Path(__file__).parent.parent
pathprocessed = root / "data" / "processed"
csvfile = pathprocessed / "Archigos_4.1.csv"

df = pd.read_csv(csvfile)
print(df.shape)

print("")
print(df["entry"].value_counts(dropna=False, normalize = True))
print("")
print(df["exit"].value_counts(dropna=False, normalize = True))

crosstab = pd.crosstab(df["entry"], df["exit"]).to_string()
country_sort = df[["ccode", "idacr"]].drop_duplicates().sort_values("ccode").to_string()
print("")
print(crosstab)
print("")
print(country_sort)

pd.cut()