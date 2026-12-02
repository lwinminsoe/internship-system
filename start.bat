@echo off
setlocal
cd /d "%~dp0"
if not exist db.sqlite3 call setup.bat
if errorlevel 1 exit /b 1
venv\Scripts\python.exe manage.py check || exit /b 1
start "" powershell -NoProfile -WindowStyle Hidden -Command "foreach ($i in 1..30) { try { if ((Invoke-WebRequest -UseBasicParsing 'http://127.0.0.1:8000/login/').StatusCode -eq 200) { Start-Process 'http://127.0.0.1:8000/login/'; break } } catch {}; Start-Sleep -Milliseconds 500 }"
venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000 --noreload --insecure
