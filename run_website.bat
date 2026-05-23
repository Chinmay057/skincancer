@echo off
echo ===================================================
echo               SKIN CANCER ANALYZER
echo ===================================================
echo.
echo [INFO] Retrieving Network Information...
echo.
ipconfig | findstr /i "IPv4"
echo.
echo [IMPORTANT] To access this app on your phone:
echo 1. Ensure your phone is connected to the SAME Wi-Fi network.
echo 2. Open Chrome/Safari on your phone.
echo 3. Type the IPv4 Address shown above followed by :3000
echo    Example: http://192.168.1.5:3000
echo.
echo [INFO] Starting Servers...
echo.

echo Starting Backend (0.0.0.0:8000)...
start "Skin Cancer Backend" cmd /k "cd backend && python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload"

echo Waiting for backend to initialize...
timeout /t 5 /nobreak >nul

echo Starting Frontend (0.0.0.0:3000)...
start "Skin Cancer Frontend" cmd /k "cd frontend && python -m http.server 3000 --bind 0.0.0.0"

echo.
echo [SUCCESS] Website launching on local machine...
timeout /t 2 /nobreak >nul
start http://localhost:3000
echo.
echo Done! Keep this window open.
pause
