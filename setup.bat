@echo off
setlocal
cd /d "%~dp0"
if exist venv\Scripts\python.exe goto install
py -3 -m venv venv 2>nul && goto install
python -m venv venv 2>nul && goto install
if exist "%ProgramFiles%\Blender Foundation\Blender 5.2\5.2\python\bin\python.exe" "%ProgramFiles%\Blender Foundation\Blender 5.2\5.2\python\bin\python.exe" -m venv venv
if not exist venv\Scripts\python.exe exit /b 1
:install
set "PY=venv\Scripts\python.exe"
if exist ".local\wheels\*.whl" set "PIP_NO_INDEX=1"
if exist ".local\wheels\*.whl" set "PIP_FIND_LINKS=.local\wheels"
"%PY%" -m pip install -r requirements.txt || exit /b 1
"%PY%" -m pip freeze > requirements.installed.tmp || exit /b 1
move /y requirements.installed.tmp requirements.txt >nul || exit /b 1
"%PY%" tools\local_setup.py || exit /b 1
"%PY%" manage.py makemigrations --check --dry-run || exit /b 1
"%PY%" manage.py migrate || exit /b 1
"%PY%" manage.py seed_demo || exit /b 1
"%PY%" manage.py check || exit /b 1
"%PY%" manage.py test || exit /b 1
echo Setup and tests complete. Local passwords are in .local\demo-logins.json.
