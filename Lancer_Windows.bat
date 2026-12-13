@echo off
cd /d "%~dp0"

where py >nul 2>nul
if %errorlevel%==0 (
    py -3 lancer_jeu.py %*
) else (
    where python >nul 2>nul
    if errorlevel 1 (
        echo Python 3.10 ou plus recent est necessaire : https://www.python.org/downloads/
        echo Pense a cocher "Add python.exe to PATH" a l installation.
        pause
        exit /b 1
    )
    python lancer_jeu.py %*
)

if errorlevel 1 (
    echo.
    echo Le jeu s est arrete avec une erreur.
    pause
)
