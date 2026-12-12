@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Creating Python environment...
  py -3 -m venv .venv
)
call ".venv\Scripts\activate.bat"
echo Installing or checking required packages...
python -m pip install --upgrade pip
pip install -r requirements.txt
echo Downloading the latest available quarterly FRED data...
python src\refresh_plot_history.py
if errorlevel 1 (
  echo.
  echo Data refresh failed. Check your internet connection and try again.
  pause
  exit /b 1
)
echo Regenerating the existing first two charts and historical model outputs...
python src\run_analysis.py
if errorlevel 1 (
  echo Analysis failed. Read the error message above.
  pause
  exit /b 1
)
echo.
echo Updated figures 01 and 02. No additional graphs were created.
pause
