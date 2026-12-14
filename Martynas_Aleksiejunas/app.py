import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt
from data_loader import get_sheet_names, load_data
from io import BytesIO
import data_processing
from plotting import papieskim
from data_processing import unit_groups, convert_units, converted_axis_label
from antiprocrastination import video_player
from curve_fitting import linear_fit

st.title("Laboratory data analyzer")
video_player()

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

    if len(columns) < 2:
        st.warning("cmon man lock in, you need at least 2 columns to plot something.")
    else:
        st.subheader("What we plottin?")
        x_column = st.selectbox("Select X-axis column", columns, index=0)
        y_column = st.selectbox("Select Y-axis column", columns, index=1)

        if x_column == y_column:
            st.warning("This is not how you plot something.")
        else:
            selected_data = data[[x_column, y_column]].copy()

            for column in [x_column, y_column]:
                selected_data[column] = pd.to_numeric(selected_data[column], errors="coerce")

            selected_data = selected_data.dropna(subset=[x_column, y_column])

            if selected_data.empty:
                st.warning("No valid data points to plot after cleaning.")
            else:
                st.subheader("Unit conversion")

                plot_data = selected_data.copy()

                x_default_label = str(x_column)
                y_default_label = str(y_column)

                quantity_options = ["No conversion"] + list(unit_groups.keys())

                x_quantity = st.selectbox("Select quantity for X-axis", ["No conversion"] + list(unit_groups.keys()))
                x_original = None
                x_target = None

                if x_quantity != "No conversion":
                    x_units = list(unit_groups[x_quantity].keys())
                    x_original = st.selectbox("Select original unit for X-axis", x_units)
                    x_target = st.selectbox("Select target unit for X-axis", x_units)

                plot_data[x_column] = convert_units(plot_data[x_column], x_quantity, x_original, x_target)

                x_default_label = converted_axis_label(x_column, x_original, x_target)


                y_quantity = st.selectbox("Select quantity for Y-axis", ["No conversion"] + list(unit_groups.keys()))
                y_original = None
                y_target = None 

                if y_quantity != "No conversion":
                    y_units = list(unit_groups[y_quantity].keys())
                    y_original = st.selectbox("Select original unit for Y-axis", y_units)
                    y_target = st.selectbox("Select target unit for Y-axis", y_units)

                plot_data[y_column] = convert_units(plot_data[y_column], y_quantity, y_original, y_target)
                y_default_label = converted_axis_label(y_column, y_original, y_target)

                st.subheader("Data used for plotting")
                st.dataframe(plot_data)
                




                st.subheader("Graph")

                x_label = st.text_input("X-axis label", value=x_default_label, key = f'x_label_{x_column}_{x_quantity}_{x_original}_{x_target}')
                y_label = st.text_input("Y-axis label", value=y_default_label, key = f'y_label_{y_column}_{y_quantity}_{y_original}_{y_target}')
                x_scale = st.selectbox("X-axis scale", ["linear", "log"], index=0)
                y_scale = st.selectbox("Y-axis scale", ["linear", "log"], index=0)

                manual_x = st.checkbox("Set X-axis limits manually")
                manual_y = st.checkbox("Set Y-axis limits manually")

                x_lim = None
                y_lim = None

                if manual_x:
                    x_min = st.number_input("X-axis minimum", value=float(plot_data[x_column].min()))
                    x_max = st.number_input("X-axis maximum", value=float(plot_data[x_column].max()))
                    x_lim = (x_min, x_max)

                if manual_y:
                    y_min = st.number_input("Y-axis minimum", value=float(plot_data[y_column].min()))
                    y_max = st.number_input("Y-axis maximum", value=float(plot_data[y_column].max()))
                    y_lim = (y_min, y_max)

                plot_type = st.radio("Select plot type", ("scatter", "line"), horizontal=True)
                invalid_settings = False

                if x_scale == "log" and (selected_data[x_column] <= 0).any():
                    st.warning("X-axis contains non-positive values. Log scale is not applicable.")
                    invalid_settings = True

                if y_scale == "log" and (selected_data[y_column] <= 0).any():
                    st.warning("Y-axis contains non-positive values. Log scale is not applicable.")
                    invalid_settings = True

                if x_lim is not None:
                    if x_lim[0] >= x_lim[1]:
                        st.warning("X-axis minimum must be less than maximum.")
                        invalid_settings = True
                    elif x_scale == "log" and (x_lim[0] <= 0 or x_lim[1] <= 0):
                        st.warning("X-axis limits must be positive for log scale.")
                        invalid_settings = True

                if y_lim is not None:
                    if y_lim[0] >= y_lim[1]:
                        st.warning("Y-axis minimum must be less than maximum.")
                        invalid_settings = True
                    elif y_scale == "log" and (y_lim[0] <= 0 or y_lim[1] <= 0):
                        st.warning("Y-axis limits must be positive for log scale.")
                        invalid_settings = True

                if not invalid_settings:
                    fig = papieskim(
                        plot_data,
                        x_column,
                        y_column,
                        plot_type=plot_type,
                        x_label=x_label,
                        y_label=y_label,
                        x_scale=x_scale,
                        y_scale=y_scale,
                        x_lim=x_lim,
                        y_lim=y_lim
                    )
                    add_fit = st.checkbox("add linear fit", value=False)

                    if add_fit:

                        try:
                            fit_result = linear_fit(plot_data, x_column, y_column)

                            a = fit_result["slope"]
                            b = fit_result["intercept"]
                            r2 = fit_result["r_squared"]


                            ax = fig.axes[0]

                            ax.plot(fit_result['fit_x'], fit_result["fit_y"], linestyle = "--", color = "red", linewidth = 1.5, label = "linear fit")

                            ax.legend()
                            fig.tight_layout()

                            st.subheader("linear fit results")
                            st.write(f"equation: y = {a:.5g}x {b:+.5g}")

                            st.write(f"Slope: {a:.6g}")
                            st.write(f"Slope standart error: {fit_result['slope_error']:.3g}")

                            st.write(f"Intercept: {b:.6g}")
                            st.write(f"Intercept standart error: {fit_result['intercept_error']:.3g}")

                            if r2 is not None:
                                st.write(f"R^2 = {r2:.6f} ")
                            else:
                                st.write(f"R^2 is undefined")

                            st.write(f"Measurements used: {fit_result['n']}")

                        except ValueError as error:
                            st.warning(f"cannot calculate fit: {error}")


                    st.pyplot(fig)

                    png_buffer = BytesIO()
                    fig.savefig(png_buffer, format="png")
                    png_buffer.seek(0)

                    st.download_button(
                        label="Download plot as PNG",
                        data=png_buffer,
                        file_name=f"{y_column}_vs_{x_column}.png",
                        mime="image/png"
                    )

                    pdf_buffer = BytesIO()
                    fig.savefig(pdf_buffer, format="pdf")
                    pdf_buffer.seek(0)

                    st.download_button(
                        label="Download plot as PDF",
                        data=pdf_buffer,
                        file_name=f"{y_column}_vs_{x_column}.pdf",
                        mime="application/pdf"
                    )
                    plt.close(fig)

            st.subheader("Selected data")
            st.dataframe(selected_data)
            st.write("valid measurement pairs:", len(selected_data))
