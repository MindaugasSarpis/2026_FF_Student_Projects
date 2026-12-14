import pandas as pd

unit_groups = {"Current": {"A": 1, "mA": 1e-3, "uA": 1e-6, "nA": 1e-9, "kA": 1e3, "MA": 1e6, "GA": 1e9},
               "Voltage": {"V": 1, "mV": 1e-3, "uV": 1e-6, "nV": 1e-9, "kV": 1e3, "MV": 1e6, "GV": 1e9},
               "Resistance": {"Ohm": 1, "kOhm": 1e3, "MOhm": 1e6, "GOhm": 1e9},
               "Length": {"m": 1, "cm": 1e-2, "mm": 1e-3, "um": 1e-6, "nm": 1e-9, "km": 1e3},
               "Time": {"s": 1, "ms": 1e-3, "us": 1e-6, "ns": 1e-9, "min": 60, "h": 3600},
               "Frequency": {"Hz": 1, "kHz": 1e3, "MHz": 1e6, "GHz": 1e9},
               "Power": {"W": 1, "mW": 1e-3, "uW": 1e-6, "nW": 1e-9, "kW": 1e3, "MW": 1e6, "GW": 1e9},
               "Energy": {"J": 1, "kJ": 1e3, "MJ": 1e6, "GJ": 1e9, "Wh": 3600, "kWh": 3600*1e3, "MWh": 3600*1e6},
}


def convert_units(data, quantity, from_unit, to_unit):

   if quantity == "No conversion" or from_unit == to_unit:
       return data

   units = unit_groups.get(quantity)

   if units is None:
         raise ValueError(f"Unknown quantity: {quantity}")

   if from_unit not in units or to_unit not in units:
         raise ValueError(f"Unknown unit for {quantity}: {from_unit} or {to_unit}")

   factor = units[from_unit] / units[to_unit]

   converted_data = pd.to_numeric(data, errors="coerce") * factor
   return converted_data


def converted_axis_label(column_name, from_unit, to_unit):

    label = str(column_name).strip()

    if from_unit is None or to_unit is None or from_unit == to_unit:
        return label

    for opening, closing in [("(", ")"), ("[", "]")]:
        new_suffix = f"{opening}{to_unit}{closing}"
        old_suffix = f"{opening}{from_unit}{closing}"

        if label.endswith(old_suffix):
            return label[:-len(old_suffix)] + new_suffix

    return f"{label} ({to_unit})"
       
 