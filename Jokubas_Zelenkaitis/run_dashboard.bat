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
echo Starting the Economic Crisis Prediction dashboard...
streamlit run app.py
pause
