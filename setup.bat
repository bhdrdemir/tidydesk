@echo off
title tidydesk - Setup

echo.
echo  +------------------------------------------+
echo  ^|        tidydesk - Setup            ^|
echo  +------------------------------------------+
echo.
echo  Select language / Dil secin:
echo.
echo    [1] English  (default)
echo    [2] Turkce
echo.
set /p LANGCHOICE="  Choice / Secim (1/2, Enter = English): "

if "%LANGCHOICE%"=="2" (
    set LANG=tr
    echo.
    echo  Turkce secildi.
) else (
    set LANG=en
    echo.
    echo  English selected.
)

echo.

:: Check Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo  [!] Python not found.
    echo      Download and install it from: https://www.python.org/downloads/
    echo      Make sure to check "Add Python to PATH" during installation.
    echo.
    start https://www.python.org/downloads/
    pause
    exit /b
)

echo  [OK] Python found.

:: Install dir
set INSTALL_DIR=%APPDATA%\FileOrganizer
if not exist "%INSTALL_DIR%" mkdir "%INSTALL_DIR%"

:: Copy files
copy /Y "%~dp0organizer.py" "%INSTALL_DIR%\organizer.py" >nul
if %errorlevel% neq 0 (
    echo  [ERROR] Could not copy organizer.py.
    echo          Make sure setup.bat and organizer.py are in the same folder.
    pause
    exit /b
)

:: Write config.json with selected language
echo {"lang": "%LANG%"} > "%INSTALL_DIR%\config.json"

echo  [OK] Files copied to: %INSTALL_DIR%

:: Desktop shortcut
set SHORTCUT=%USERPROFILE%\Desktop\tidydesk.lnk
set VBS=%TEMP%\fo_shortcut.vbs

(
echo Set oWS = WScript.CreateObject^("WScript.Shell"^)
echo Set oLink = oWS.CreateShortcut^("%SHORTCUT%"^)
echo oLink.TargetPath = "pythonw.exe"
echo oLink.Arguments = """%INSTALL_DIR%\organizer.py"""
echo oLink.WorkingDirectory = "%INSTALL_DIR%"
echo oLink.Description = "tidydesk"
echo oLink.IconLocation = "shell32.dll, 44"
echo oLink.Save
) > "%VBS%"

cscript //nologo "%VBS%"
del "%VBS%"

echo  [OK] Desktop shortcut created.
echo.
echo  +------------------------------------------+
echo  ^|  Setup complete!                         ^|
echo  ^|  Open "tidydesk" on your desktop.  ^|
echo  +------------------------------------------+
echo.
pause
