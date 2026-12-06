"""Day length (sunrise to sunset) for any date and latitude, from the sun's position.

Uses the standard sunrise equation: the sun is "up" when its centre is above
-0.833 deg (that allows for the sun's radius and the bending of light by the
air). The sun's declination comes from Spencer's (1971) formula, accurate to
about 0.1 deg. Day length does not depend on longitude or time zone.

    from daylight import day_length_hours
    day_length_hours(pd.date_range("2026-06-21", periods=1), 54.687)  # about 17.0 h
"""

import numpy as np
import pandas as pd


def declination(day_of_year):
    """Sun's declination in radians (Spencer 1971)."""
    g = 2 * np.pi * (np.asarray(day_of_year) - 1) / 365
    return (0.006918 - 0.399912 * np.cos(g) + 0.070257 * np.sin(g)
            - 0.006758 * np.cos(2 * g) + 0.000907 * np.sin(2 * g)
            - 0.002697 * np.cos(3 * g) + 0.00148 * np.sin(3 * g))


def day_length_hours(dates, latitude_deg):
    dates = pd.DatetimeIndex(dates)
    phi = np.radians(latitude_deg)
    delta = declination(dates.dayofyear)
    cos_w = (np.sin(np.radians(-0.833)) - np.sin(phi) * np.sin(delta)) / (np.cos(phi) * np.cos(delta))
    w = np.arccos(np.clip(cos_w, -1, 1))       # half the day, as an angle
    return pd.Series(2 * np.degrees(w) / 15, index=dates)   # 15 deg of rotation per hour
