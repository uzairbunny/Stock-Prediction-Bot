@echo off
echo ========================================
echo  Advanced Stock Prediction Bot
echo ========================================
echo.
echo Installing dependencies...
pip install -r requirements.txt

echo.
echo Testing system with demo mode...
python demo_mode.py

if %errorlevel% equ 0 (
    echo.
    echo ✅ System test passed!
    echo.
    echo Starting the web application...
    echo 🚀 Open your browser and go to: http://localhost:5000
    echo.
    echo Features:
    echo - Multiple ML models (RF, GB, SVM)
    echo - 16+ technical indicators
    echo - Real-time predictions
    echo - Interactive charts
    echo - Market overview
    echo.
    echo Press Ctrl+C to stop the server
    echo.
    python web_app.py
) else (
    echo.
    echo ❌ System test failed. Please check the error messages above.
    pause
)
