@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
  py -m venv .venv || goto error
)
rem Avoid package installation on every launch, so an installed demo runs offline.
.venv\Scripts\python.exe -c "import fastapi, uvicorn, pydantic, PIL, reportlab, dotenv, httpx" >nul 2>&1
if errorlevel 1 (
  .venv\Scripts\python.exe -m pip install -r requirements.txt || goto error
)
echo.
echo Open http://127.0.0.1:8000 in your browser after the server starts.
.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
exit /b
:error
echo Setup failed. Check Python installation and your internet connection.
pause
exit /b 1
