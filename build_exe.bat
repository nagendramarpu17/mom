@echo off
REM Build standalone MOM Generator .exe on Windows
REM Prerequisites: Python 3.11+, pip install -r requirements.txt

echo Creating virtual environment...
python -m venv .venv
call .venv\Scripts\activate.bat

echo Installing dependencies...
pip install -r requirements.txt

echo Building executable...
pyinstaller mom_generator.spec --noconfirm

echo.
echo Build complete. Output: dist\MOMGenerator.exe
echo.
echo DISTRIBUTION CHECKLIST:
echo   1. Copy dist\MOMGenerator.exe to team machines
echo   2. Copy .env.example to .env next to the exe and add OPENAI_API_KEY
echo   3. Double-click MOMGenerator.exe - browser opens at http://127.0.0.1:8765
echo.
pause
