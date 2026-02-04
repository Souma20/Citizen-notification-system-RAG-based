@echo off
echo ========================================
echo Citizen Notification System
echo ========================================
echo.

echo [1/3] Activating virtual environment...
call venv\Scripts\activate

echo.
echo [2/3] Checking Ollama...
ollama list

echo.
echo [3/3] Starting FastAPI server...
echo.
echo ========================================
echo   Server starting at http://localhost:8000
echo   Open browser and visit: http://localhost:8000/app
echo ========================================
echo.

python backend/api/main.py
