@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Creating Python virtual environment...
  py -3 -m venv .venv
)
call ".venv\Scripts\activate.bat"
echo Installing or checking dashboard dependencies...
python -m pip install --upgrade pip
pip install -r requirements.txt
if not exist "data\fred_extended_quarterly.csv" (
  echo Downloading extended FRED data for the historical charts...
  python src\refresh_plot_history.py
  if errorlevel 1 (
    echo Data download failed. You can still view the existing dashboard, but the long-run charts will stop at 2009.
    pause
    exit /b 1
  )
)
echo Starting the Economic Crisis Prediction dashboard...
streamlit run app.py
pause
