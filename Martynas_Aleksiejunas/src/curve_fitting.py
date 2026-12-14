import numpy as np
import pandas as pd

def linear_fit(data, x_column, y_column):

    x = pd.to_numeric(data[x_column], errors="coerce").to_numpy(dtype=float)
    y = pd.to_numeric(data[y_column], errors="coerce").to_numpy(dtype=float)

    valid = np.isfinite(x) & np.isfinite(y)

    x = x[valid]
    y = y[valid]

    n = len(x)

    if n < 3:
        raise ValueError("Needs atleast 3 measurements")
    if np.ptp(x) == 0:
        raise ValueError("x values must be different")


    a, b = np.polyfit(x, y, 1)

    y_predicted = a * x + b

    residuals = y - y_predicted

    ss_res = np.sum(residuals**2)

    ss_tot = np.sum((y - np.mean(y))**2)


    r_squared = (1 - ss_res / ss_tot if ss_tot > 0 else None)

    s = np.sqrt(ss_res / (n - 2))

    x_mean = np.mean(x)
    sxx = np.sum((x - x_mean)**2)

    a_error = s/np.sqrt(sxx)
    b_error = s*np.sqrt(1/n + x_mean**2/sxx)

    fit_x = np.linspace(x.min(), x.max(), 200)

    fit_y = a * fit_x + b

    return{"slope": a, "intercept": b, "slope_error": a_error, "intercept_error": b_error, "r_squared": r_squared,"n":n,"fit_x":fit_x,"fit_y":fit_y}




