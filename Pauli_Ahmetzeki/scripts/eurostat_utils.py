import json
from itertools import product

import pandas as pd


def read_eurostat(path, value_name):
    """Convert a Eurostat JSON-stat dataset into a pandas table."""

    with open(path, encoding="utf-8") as file:
        data = json.load(file)

    dimensions = data["id"]
    categories = []

    for dimension in dimensions:
        index = data["dimension"][dimension]["category"]["index"]

        if isinstance(index, dict):
            codes = sorted(index, key=index.get)
        else:
            codes = index

        categories.append(codes)

    values = data["value"]
    rows = []

    for position, combination in enumerate(product(*categories)):
        row = dict(zip(dimensions, combination))

        if isinstance(values, dict):
            row[value_name] = values.get(str(position))
        else:
            row[value_name] = values[position]

        rows.append(row)

    df = pd.DataFrame(rows)

    df = df.rename(columns={"time": "year"})
    df["year"] = df["year"].astype(int)
    df[value_name] = pd.to_numeric(
        df[value_name], errors="coerce"
    )

    return df[["geo", "year", value_name]]
