@echo off
chcp 65001 > nul
cd /d "%~dp0"

where python >nul 2>nul
if errorlevel 1 (
    echo Python не найден. Установите Python 3.10+ с https://www.python.org/
    pause
    exit /b 1
)

if not exist ".venv\" (
    echo Создаю виртуальное окружение...
    python -m venv .venv
)

call ".venv\Scripts\activate.bat"

python -c "import customtkinter" 2>nul
if errorlevel 1 (
    echo Устанавливаю зависимости...
    pip install -r requirements.txt
)

python main.py
