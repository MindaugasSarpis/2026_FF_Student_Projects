@echo off
setlocal
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
  echo First create the environment with run_dashboard.bat, then run this file again.
  pause
  exit /b 1
)
call .venv\Scripts\activate.bat
python src/refresh_plot_history.py
if errorlevel 1 goto failed
python src/run_analysis.py
if errorlevel 1 goto failed
echo.
echo Existing long-run figures 01 and 02 have been refreshed.
pause
goto end
:failed
echo.
echo Refresh failed. Check your internet connection and the error above.
pause
exit /b 1
:end
endlocal
