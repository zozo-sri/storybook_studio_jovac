@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
  py -m venv .venv || goto error
)
.venv\Scripts\python.exe -c "from dotenv import set_key; import httpx" >nul 2>&1
if errorlevel 1 (
  .venv\Scripts\python.exe -m pip install -r requirements.txt || goto error
)
.venv\Scripts\python.exe configure_ai.py
pause
exit /b
:error
echo Setup failed. Check Python and internet access.
pause
