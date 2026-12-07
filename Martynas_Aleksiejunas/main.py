
import pandas as pd
from tkinter import Tk, filedialog
 
# Create a hidden window  ##tkinter kaip as suprantu paprastas code -> "appsas" su knobkem
root = Tk()
root.withdraw()

# Open file explorer to select an Excel file, it does just that, issaugo failo path, kuris bus naudojamas toliau
file_path = filedialog.askopenfilename(
    title="Select an Excel file",
    filetypes=[("Excel files", "*.xlsx *.xlsm")]
)

root.destroy()

print("Su kuriuo failu dirbsime?", file_path)