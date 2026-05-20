@echo off
setlocal

cd /d "%~dp0"

if not exist ".venv\Scripts\activate.bat" (
    echo Create a venv first: python -m venv .venv
    exit /b 1
)

call .venv\Scripts\activate

if exist build rmdir /s /q build
if exist dist rmdir /s /q dist

python scripts\make_icon.py 2>nul

pyinstaller PDFCraft.spec

echo.
echo Build complete: dist\PDFCraft.exe
pause
