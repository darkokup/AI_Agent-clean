@echo off
REM Start Flask frontend

echo Starting Flask frontend on port 5000...
echo.

REM Activate virtual environment if it exists
if exist "venv\Scripts\activate.bat" (
    call venv\Scripts\activate.bat
    echo Virtual environment activated
) else (
    echo Warning: Virtual environment not found
)

REM Set environment variables
set FASTAPI_URL=http://localhost:8000
set FLASK_HOST=127.0.0.1
set FLASK_PORT=5001

echo.
echo Environment:
echo   FASTAPI_URL=%FASTAPI_URL%
echo   FLASK_HOST=%FLASK_HOST%
echo   FLASK_PORT=%FLASK_PORT%
echo.
echo Starting Flask...
echo.

python -m flask --app app.frontend.app run --host %FLASK_HOST% --port %FLASK_PORT%

pause
