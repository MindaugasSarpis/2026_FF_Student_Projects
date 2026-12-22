"""Checks of scripts/clean.py: the claim rules and the impossible-value filter.

Run from the Ervinas_Trusilo folder:  python -m pytest -q tests
"""
import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import clean  # noqa: E402


@pytest.mark.parametrize("name, category, source, expected", [
    ("Coca-Cola Zero Sugar", "sodas", "sodas", "zero"),
    ("Coca-Cola Zéro", "sodas", "sodas", "zero"),
    ("Pepsi Light", "sodas", "sodas", "zero"),           # a light soda is a diet soda
    ("Diet Coke", "sodas", "sodas", "zero"),
    ("Coca-Cola", "sodas", "sodas", "regular"),
    ("Zerozero lemonade", "sodas", "sodas", "regular"),   # "zero" only as a whole word
    ("Yaourt sans sucre ajouté", "yogurts", "yogurts", "zero"),
    ("Skyr Protein Vanilla", "yogurts", "yogurts", "protein"),
    ("Danone 0% fat", "yogurts", "yogurts", "light"),
    ("Yogurt natural", "yogurts", "yogurts", "regular"),
    ("Chocolate crisp", "bars", "protein-bars", "protein"),  # every protein bar is "protein"
    ("Chocolate crisp", "bars", "cereal-bars", "regular"),
])
def test_claim_from_name(name, category, source, expected):
    df = pd.DataFrame({"name": [name], "category": [category], "source_category": [source]})
    assert clean.label_claims(df)["group"].iloc[0] == expected


def test_impossible_values_are_found():
    rows = pd.DataFrame({
        "energy-kcal_100g":   [50, 950, 50, 50, 50],
        "sugars_100g":        [5, 5, 30, 5, -1],
        "fat_100g":           [1, 1, 1, 120, 1],
        "proteins_100g":      [3, 3, 3, 3, 3],
        "carbohydrates_100g": [6, 6, 10, 6, 6],
        "saturated-fat_100g": [0.5] * 5,
        "salt_100g":          [0.1] * 5,
    })
    assert clean.impossible(rows).tolist() == [
        "", "more than 900 kcal per 100 g", "sugar more than carbohydrates",
        "more than 100 g per 100 g", "negative value"]
