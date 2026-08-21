@echo off
title Create Desktop Shortcut - Car Workshop System
color 0A
cd /d "%~dp0"

echo ===============================================================================
echo            CREATING DESKTOP SHORTCUT FOR CAR WORKSHOP SYSTEM
echo ===============================================================================
echo.

set "TARGET_BAT=%~dp0START_PROJECT.bat"
set "SHORTCUT_PATH=%USERPROFILE%\Desktop\Car Workshop System.lnk"
set "ICON_PATH=%SystemRoot%\System32\shell32.dll,238"

powershell -NoProfile -ExecutionPolicy Bypass -Command "$WshShell = New-Object -ComObject WScript.Shell; $Shortcut = $WshShell.CreateShortcut('%SHORTCUT_PATH%'); $Shortcut.TargetPath = '%TARGET_BAT%'; $Shortcut.WorkingDirectory = '%~dp0'; $Shortcut.Description = 'Start Car Workshop Management System'; $Shortcut.IconLocation = '%ICON_PATH%'; $Shortcut.Save()"

if exist "%SHORTCUT_PATH%" (
    echo [SUCCESS] Desktop shortcut created successfully!
    echo Look on your Desktop for 'Car Workshop System'.
    echo Double-clicking that icon will immediately start the project.
) else (
    echo [WARNING] Could not create shortcut on Desktop automatically.
    echo You can right-click 'START_PROJECT.bat' and select 'Send to -^> Desktop (create shortcut)'.
)

echo.
pause
