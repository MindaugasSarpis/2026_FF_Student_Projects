
import pandas as pd


def get_sheet_names(file):
    """Return all worksheet names."""

    with pd.ExcelFile(file) as workbook:
        return workbook.sheet_names


def load_data(file, sheet_name, header_row=1):
    """clean the spreadsheet data"""

    data = pd.read_excel(
        file,
        sheet_name=sheet_name,
        header=header_row - 1
    )

    data = data.replace(r"^\s*$", pd.NA, regex=True)

    data = data.dropna(how="all")

    data = data.dropna(axis=1, how="all")

    data = data.reset_index(drop=True)

    return data

