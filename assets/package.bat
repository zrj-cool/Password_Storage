@echo off
echo Packaging KeyNest Application...
pyinstaller --noconfirm --onefile --windowed --icon "assets/keynest.ico" --add-data "assets;assets" --name "KeyNest" main.py
echo.
echo Packaging complete! Check the 'dist' folder for KeyNest.exe.
pause
