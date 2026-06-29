@echo off
echo ============================================
echo   Deepfake Detector - First Time Setup
echo ============================================
echo.

echo [1/3] Installing Python dependencies...
pip install -r requirements.txt
echo Done!
echo.

echo [2/3] Installing Node.js frontend dependencies...
cd frontend
npm install
cd ..
echo Done!
echo.

echo [3/3] Setup complete!
echo.
echo ============================================
echo   Now run: start.bat to launch the app
echo ============================================
pause
