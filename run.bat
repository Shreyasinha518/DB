@echo off
echo ===================================================
echo  StockCast - Inventory Forecasting Database
echo  Reflex Full-Stack Python Application
echo ===================================================
echo.
echo [1/2] Verifying Python dependencies...
python -c "import reflex, sqlmodel, sqlalchemy, pandas, numpy" >nul 2>&1
if errorlevel 1 (
    echo Installing missing dependencies from requirements.txt...
    python -m pip install -r requirements.txt --quiet
)
echo [2/2] Launching Reflex Full-Stack Application...
echo.
echo  - Frontend Dashboard: http://localhost:3000
echo  - Backend API:        http://localhost:8000
echo.
python -m reflex run
