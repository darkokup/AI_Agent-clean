@echo off
REM Start FastAPI backend

REM Set correct Ollama URL for local development FIRST
set OLLAMA_URL=http://localhost:11434
set OLLAMA_MODEL=llama2

echo Starting FastAPI backend on port 8000...
echo Environment: OLLAMA_URL=%OLLAMA_URL%
echo.

REM Activate virtual environment if it exists
if exist "venv\Scripts\activate.bat" (
    call venv\Scripts\activate.bat
    echo Virtual environment activated
) else (
    echo Warning: Virtual environment not found
)

echo.
echo Starting uvicorn...
echo.

uvicorn app.api.main:app --reload --host 0.0.0.0 --port 8000

pause
