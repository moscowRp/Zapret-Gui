@echo off
chcp 65001 > nul
cd /d "%~dp0"
echo === Zapret GUI build ===

where python >nul 2>nul
if errorlevel 1 (
    echo Python не найден. Установите Python 3.10+
    pause & exit /b 1
)

if not exist ".venv\" (
    echo Создаю venv...
    python -m venv .venv
)
call ".venv\Scripts\activate.bat"

echo Устанавливаю зависимости...
pip install --quiet --upgrade pip
pip install --quiet -r requirements.txt
pip install --quiet pyinstaller

echo Чищу старые сборки...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist

echo Собираю Zapret-GUI.exe...
pyinstaller --noconfirm Zapret-GUI.spec
if errorlevel 1 (
    echo PyInstaller завершился с ошибкой
    pause & exit /b 1
)

echo Копирую папку zapret рядом с exe...
mkdir "dist\Zapret"
move /Y "dist\Zapret-GUI.exe" "dist\Zapret\" >nul
xcopy /E /I /Y /Q "zapret" "dist\Zapret\zapret" >nul

echo.
echo === Готово ===
echo Сборка: %CD%\dist\Zapret
echo Запускайте: dist\Zapret\Zapret-GUI.exe
echo.
pause
