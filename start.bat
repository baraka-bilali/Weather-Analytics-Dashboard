@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo.
echo ============================================================
echo   Weather Analytics Dashboard
echo ============================================================
echo.

if not exist .env (
    echo [INFO] Creation du fichier .env depuis .env.example...
    copy .env.example .env
    echo.
    echo [IMPORTANT] Editez le fichier .env et ajoutez votre cle API :
    echo             WEATHER_API_KEY=votre_cle_openweathermap
    echo.
    echo Obtenez une cle gratuite sur : https://openweathermap.org/api
    echo.
    pause
)

where docker >nul 2>&1
if errorlevel 1 (
    echo [ERREUR] Docker n'est pas installe.
    echo.
    echo Installez Docker Desktop pour Windows :
    echo   https://www.docker.com/products/docker-desktop/
    echo.
    echo Puis relancez ce script.
    pause
    exit /b 1
)

echo [INFO] Demarrage des conteneurs...
echo.
echo  PREMIER LANCEMENT : le build peut prendre 5 a 15 minutes.
echo  Attendez de voir les logs des services sans erreur.
echo.
echo  Une fois pret, ouvrez dans votre navigateur :
echo.
echo    Dashboard  :  http://localhost
echo    Alternative:  http://localhost:8080
echo    Flower     :  http://localhost/flower/   (admin / admin)
echo.
echo  Pour utiliser l'app :
echo    1. Ouvrez http://localhost
echo    2. Cliquez sur "Recherche"
echo    3. Tapez une ville (ex: Paris, Kinshasa)
echo    4. Observez la progression des 7 taches Celery
echo.
echo ============================================================
echo.

docker compose up --build
