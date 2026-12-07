import pandas as pd
import streamlit as st

st.title("Laboratory data analyzer")


ikeltas_failas = st.file_uploader("Choose an Excel file", type=["xlsx", "xlsm"])

if ikeltas_failas is not None:
    with pd.excelfile(ikeltas_failas) as workbook:
        sheets = workbook.sheet_names

        pasirinktas_failas = st.selectbox("Select a worksheet", sheets)