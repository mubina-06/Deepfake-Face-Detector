@echo off
echo ============================================
echo   Deepfake Detector - Starting App
echo ============================================
echo.

echo Starting API server (port 8000)...
start "Deepfake API" cmd /k "cd /d %~dp0 && python -m uvicorn api:app --port 8000"

echo Waiting for API to start...
timeout /t 5 /nobreak >nul

echo Starting React Dashboard (port 3000)...
start "Deepfake Dashboard" cmd /k "cd /d %~dp0frontend && npm run dev"

timeout /t 5 /nobreak >nul

echo.
echo ============================================
echo   App is running!
echo   Open browser: http://localhost:3000
echo ============================================
echo.
start http://localhost:3000
pause
