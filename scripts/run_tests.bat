@echo off
REM Test runner script for Windows
REM Runs all tests with coverage reporting

echo Running AI Agent Tests...
echo.

REM Run tests with coverage
echo Running tests with coverage...
python -m pytest app\tests\ -v --cov=app --cov-report=html --cov-report=term

echo.
echo Tests complete!
echo.
echo Coverage report generated in htmlcov\index.html
echo.
pause
