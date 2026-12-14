@echo off
setlocal
cd /d "%~dp0"
echo ============================================
echo Economic Crisis Monitor - local dashboard
echo ============================================
where py >nul 2>nul
if errorlevel 1 (
  echo Python launcher 'py' was not found. Install Python 3.10 or newer and enable PATH.
  pause
  exit /b 1
)
if not exist .venv\Scripts\python.exe (
  echo Creating virtual environment...
  py -3 -m venv .venv
  if errorlevel 1 goto failed
)
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
if errorlevel 1 goto failed
pip install -r requirements.txt
if errorlevel 1 goto failed
echo Starting dashboard.
streamlit run app.py
if errorlevel 1 goto failed
goto end
:failed
echo.
echo Something went wrong. Read the error above and check Python and internet access.
pause
exit /b 1
:end
endlocal
