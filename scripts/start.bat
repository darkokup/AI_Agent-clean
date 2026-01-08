@echo off
REM Start script for AI Agent application (Windows)
REM This script starts all services using Docker Compose

echo Starting AI Agent Application...
echo.

REM Check if Docker is running
docker info >nul 2>&1
if errorlevel 1 (
    echo Error: Docker is not running. Please start Docker and try again.
    exit /b 1
)

REM Load environment variables if .env exists
if exist .env (
    echo Loading environment variables from .env file...
    for /f "tokens=*" %%a in ('type .env ^| findstr /v "^#"') do set %%a
) else (
    echo No .env file found. Using default configuration.
    echo Copy .env.example to .env to customize settings.
)

echo.
echo Starting Docker containers...
docker-compose up -d

echo.
echo Waiting for services to be ready...
timeout /t 5 /nobreak >nul

echo.
echo AI Agent Application is starting!
echo.
echo Access the application:
echo   Frontend:  http://localhost:5000
echo   API:       http://localhost:8000
echo   API Docs:  http://localhost:8000/docs
echo.
echo View logs:
echo   docker-compose logs -f
echo.
echo Stop the application:
echo   docker-compose down
echo.
