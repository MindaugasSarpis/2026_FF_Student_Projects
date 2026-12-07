import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt
from data_loader import get_sheet_names, load_data
from io import BytesIO
from plotting import papieskim



st.title("Laboratory data analyzer")


ikeltas_failas = st.file_uploader("Choose an Excel file", type=["xlsx", "xlsm"])

if ikeltas_failas is not None:
    sheets = get_sheet_names(ikeltas_failas)

    pasirinktas_failas = st.selectbox("Select a worksheet", sheets)

    header_row = st.number_input("Header row number", min_value=1, value=1, step=1)

    data = load_data(ikeltas_failas, pasirinktas_failas, header_row)

    st.subheader("Spreadsheet preview")

    st.dataframe(data)

    st.write("Number of rows:", data.shape[0])
    st.write("Number of columns:", data.shape[1])
    

columns = data.columns.tolist()

if len(columns) >= 2:
    st.subheader("What we plottin?")

    x_column = st.selectbox("Select X-axis column", columns, index=0)
    y_column = st.selectbox("Select Y-axis column", columns, index=1)

    if x_column == y_column:
        st.warning("This is not how you plot something.")

    else:
        selected_data = data[[x_column, y_column]].copy()

        for column in [x_column, y_column]:
            selected_data[column] = pd.to_numeric(selected_data[column], errors='coerce')

        selected_data = selected_data.dropna(subset=[x_column, y_column])

        if selected_data.empty:
            st.warning("No valid data points to plot after cleaning.")
        else:
            st.subheader("Graph")

            plot_type = st.radio("Select plot type", ("scatter", "line"), horizontal=True)

            fig = papieskim(selected_data, x_column, y_column, plot_type)
            st.pyplot(fig)
            png_buffer = BytesIO()
            fig.savefig(png_buffer, format='png', dpi=300, bbox_inches='tight')
            png_buffer = BytesIO()

            fig.savefig(png_buffer, format='pdf', dpi=300, bbox_inches='tight')

            st.download_button(
                label="Download plot as PNG",
                data=png_buffer.getvalue(),
                file_name=f"{y_column}_vs_{x_column}.png",
                mime="application/png"
            )

            st.download_button(
                label="Download plot as PDF",
                data=png_buffer.getvalue(),
                file_name=f"{y_column}_vs_{x_column}.pdf",
                mime="application/pdf"
            )
            plt.close(fig)

        st.subheader("Selected data")
        st.dataframe(selected_data)

        st.write("valid measurement pairs:", len(selected_data))

else:
    st.warning("cmon man lock in, you need at least 2 columns to plot something.")