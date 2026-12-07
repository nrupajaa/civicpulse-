@echo off
echo ===================================================
echo ⚡ Starting CivicPulse Full-Stack Platform...
echo ===================================================

echo.
echo [1/2] Starting Flask Backend API (Port 5000)...
start "CivicPulse API" cmd /k "python api.py"

echo.
echo [2/2] Starting React Frontend (Port 5173)...
start "CivicPulse Frontend" cmd /k "cd frontend && npm run dev"

echo.
echo ✅ Services are launching in separate windows!
echo 👉 Access the dashboard at: http://localhost:5173
echo ===================================================
pause
