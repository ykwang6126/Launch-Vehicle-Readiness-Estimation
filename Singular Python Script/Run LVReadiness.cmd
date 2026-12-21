@echo off
setlocal
pushd "%~dp0" || goto folder_error
if not exist "lvreadiness.py" goto files_error
if not exist "requirements.txt" goto files_error

echo [1/3] Checking the local Python environment...
set "PYTHON=.venv\Scripts\python.exe"
if exist "%PYTHON%" goto check_env
if exist ".venv" goto broken_env

rem Prefer the tested version. Try the Windows launcher and then PATH.
call :create_env py -3.12
if not errorlevel 1 goto check_env
if exist ".venv" goto broken_env
call :create_env py -3
if not errorlevel 1 goto check_env
if exist ".venv" goto broken_env
call :create_env python
if errorlevel 1 goto python_error

:check_env
"%PYTHON%" -c "import sys; print(sys.version); sys.exit(sys.version_info < (3, 11) or sys.prefix == sys.base_prefix)"
if errorlevel 1 goto broken_env
"%PYTHON%" -m pip --version
if errorlevel 1 goto broken_env

echo [2/3] Checking packages and installing missing requirements...
"%PYTHON%" -m pip install --disable-pip-version-check --no-input -r requirements.txt
if errorlevel 1 goto packages_error

echo [3/3] Running the analysis. This may take a minute...
"%PYTHON%" lvreadiness.py
if errorlevel 1 goto analysis_error
echo Done. Open the folder printed after "Saved results to" above.
popd
pause
exit /b 0

:create_env
%* -c "import sys; sys.exit(sys.version_info < (3, 11))" >nul 2>&1
if errorlevel 1 exit /b 1
echo Creating .venv with %* ...
%* -m venv .venv
exit /b %errorlevel%

:python_error
echo Windows could not start a supported Python or create the environment.
echo Install Python 3.12 from https://www.python.org/downloads/windows/
echo Enable Add Python to PATH if offered. Then reopen this file.
echo For access denied errors, extract the project to a writable folder first.
goto failed

:broken_env
echo The .venv folder is incomplete, incompatible or inaccessible.
echo Close editors and terminals, then rename .venv to an unused backup name.
echo Keep the backup. Run this file again to create a fresh environment.
goto failed

:packages_error
echo Package setup failed. Check internet access and the pip message above.
echo If your network blocks package downloads, ask IT for the approved package source.
echo Run this file again once access is available.
goto failed

:analysis_error
echo Python started but the analysis failed. Read the last error above.
echo Check the saved workbook, sheet name and any Excel rows listed.
goto failed

:files_error
echo Extract the entire ZIP. Keep this file beside lvreadiness.py and requirements.txt.
:failed
popd
pause
exit /b 1

:folder_error
echo Could not open the project folder. Extract the ZIP to a writable folder.
pause
exit /b 1
