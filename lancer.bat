@echo off
setlocal enabledelayedexpansion

rem Se placer dans le dossier du projet, quel que soit l'endroit d'ou le script est lance
cd /d "%~dp0"

set "ENV_FILE=%~dp0.env"

if not exist "%ENV_FILE%" (
    echo.
    echo ============================================================
    echo  Fichier .env introuvable !
    echo.
    echo  Copie le fichier .env.example en .env et renseigne ta cle
    echo  RIOT_API_KEY avant de relancer ce script.
    echo ============================================================
    echo.
    pause
    exit /b 1
)

set "RIOT_API_KEY="
for /f "usebackq tokens=1,* delims==" %%A in ("%ENV_FILE%") do (
    if /i "%%A"=="RIOT_API_KEY" set "RIOT_API_KEY=%%B"
)

if "!RIOT_API_KEY!"=="" (
    echo.
    echo ============================================================
    echo  La cle RIOT_API_KEY est vide dans le fichier .env !
    echo.
    echo  Ouvre le fichier .env et renseigne ta cle API Riot Games
    echo  avant de relancer ce script.
    echo ============================================================
    echo.
    pause
    exit /b 1
)

echo Demarrage de LoL-Coach...
echo (Ferme cette fenetre pour arreter l'application)
echo.

rem Ouvre le navigateur apres un court delai, le temps que le serveur demarre
start "" cmd /c "timeout /t 3 /nobreak >nul & start "" http://127.0.0.1:5000"

rem Lance le serveur (reste au premier plan pour garder la fenetre ouverte)
python app.py

pause
