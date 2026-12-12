@echo off
REM Builds dist\Dulu.exe (stand-alone game) and installer\DuluSetup.exe (Windows installer).
REM Run this from the game folder on a Windows PC with Python and Inno Setup 6 installed.
python -m pip install -r requirements.txt pyinstaller
python -m PyInstaller --clean --noconfirm Dulu.spec

set ISCC="%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe"
if not exist %ISCC% set ISCC="%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe"
%ISCC% installer.iss

echo.
echo Done.
echo   dist\Dulu.exe            - portable game, runs by double-clicking
echo   installer\DuluSetup.exe  - installer (Start Menu + desktop shortcut + uninstaller)
pause
