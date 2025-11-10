@echo off
echo === Creating virtual environment ===
python -m venv venv
if %errorlevel% neq 0 (
    echo Failed to create venv. Ensure Python is on PATH.
    pause
    exit /b 1
)

echo === Activating venv ===
call venv\Scripts\activate

echo === Installing requirements ===
pip install -r requirements.txt

echo === Done. To activate later, run:  activate_venv.bat ===
pause
