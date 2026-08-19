@echo off

echo Starting Backend...
start "Backend" cmd /k "cd /d %~dp0Backend && python -m uvicorn app.main:app --reload"

echo Starting Frontend...
start "Frontend" cmd /k "cd /d %~dp0Frontend && npm run dev"

timeout /t 5 /nobreak >nul

start http://localhost:3000

echo.
echo Backend: http://127.0.0.1:8000
echo Frontend: http://localhost:3000