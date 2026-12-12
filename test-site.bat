@echo off
setlocal
REM ============================================================
REM Tests ALO Coaching - Playwright
REM Usage :
REM   test-site.bat
REM   test-site.bat http://localhost:8000
REM   test-site.bat https://aloformationcoaching.netlify.app
REM ============================================================

set BASE_URL=%~1
if "%BASE_URL%"=="" set BASE_URL=https://aloformationcoaching.netlify.app

cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
  echo Creation de l'environnement Python...
  py -3 -m venv .venv
  if errorlevel 1 goto error
)

echo Installation / mise a jour des dependances de test...
.venv\Scripts\python.exe -m pip install --upgrade pip
.venv\Scripts\python.exe -m pip install -r requirements-test.txt
if errorlevel 1 goto error

echo Installation du navigateur Chromium...
.venv\Scripts\python.exe -m playwright install chromium
if errorlevel 1 goto error

echo.
echo ====================================
echo ALO Coaching - Tests automatises
echo URL : %BASE_URL%
echo ====================================
echo.

.venv\Scripts\python.exe -m pytest tests/ --base-url=%BASE_URL% -v --tb=short %2 %3 %4
if errorlevel 1 goto error

echo.
echo [OK] Tous les tests sont passes !
goto end

:error
echo.
echo [ECHEC] Installation ou tests en echec.
exit /b 1

:end
endlocal
