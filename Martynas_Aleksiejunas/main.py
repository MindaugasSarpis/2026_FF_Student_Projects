
import pandas as pd
from tkinter import Tk, filedialog
 
# Create a hidden window  
root = Tk()
root.withdraw()

# Open file explorer to select an Excel file, it does just that, issaugo failo path, kuris bus naudojamas toliau
file_path = filedialog.askopenfilename(
    title="Select an Excel file",
    filetypes=[("Excel files", "*.xlsx *.xlsm")]
)

root.destroy()

print("Su kuriuo failu dirbsime?", file_path)

if not file_path:
    print("Nesupratau? Nu nenori ir nereikia.")

else:

    with pd.ExcelFile(file_path) as workbook:
        print ("Available sheets:")

        for i, sheet_name in enumerate(workbook.sheet_names):
            print(f"{i}: {sheet_name}")
        sheet_number = int(
            input("\nEnter worksheet number: ")
        )

        data = pd.read_excel(
            workbook,
            sheet_name=sheet_number
        )
        data = data.dropna(how="all")

        data = data.dropna(how="all", axis=1)

        data = data.reset_index(drop=True)   #woudlnt you believe it, panda turi funkcija kuri visus empty cellus pasalina, indexus sutvarko ir huti puti.

    print("\nFirst five rows:")
    print(data.head())

    print("\nColumn names:")
    print(data.columns.tolist())

    print("\nNumber of rows and columns:")
    print(data.shape)

    print("\nColumn data types:")
    print(data.dtypes)