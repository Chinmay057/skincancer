@echo off
echo Starting Backend...
start "Skin Cancer Backend" cmd /k "cd backend && python -m uvicorn main:app --reload"

echo Waiting for backend to start...
timeout /t 5 /nobreak >nul

echo Starting Frontend Server...
start "Skin Cancer Frontend" cmd /k "cd frontend && python -m http.server 3000"

echo Opening Website...
timeout /t 2 /nobreak >nul
start http://localhost:3000

echo Website launched!
