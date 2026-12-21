@echo off
setlocal
pushd "%~dp0"
if exist "%~dp0.venv312\Scripts\python.exe" (
    set "PYTHON=%~dp0.venv312\Scripts\python.exe"
) else if defined VIRTUAL_ENV (
    set "PYTHON=%VIRTUAL_ENV%\Scripts\python.exe"
) else (
    echo Create or activate the Python 3.12 virtual environment first.
    popd
    pause
    exit /b 1
)
"%PYTHON%" -c "import ursina, PyInstaller"
if errorlevel 1 goto failed
"%PYTHON%" -m PyInstaller --noconfirm --clean --onedir --windowed --name TreasureHunt3D --collect-all ursina --collect-all panda3d --add-data "assets;assets" --hidden-import direct.showbase.ShowBase main.py
if errorlevel 1 goto failed
echo.
echo Build finished. Open dist\TreasureHunt3D\TreasureHunt3D.exe
echo Keep the entire dist\TreasureHunt3D folder together.
popd
pause
exit /b 0
:failed
echo.
echo Build failed. Review the error above. Install requirements in the virtual environment if needed.
popd
pause
exit /b 1
