@echo off
cd /d "%~dp0"
call setup.bat || goto failed
".venv\Scripts\python.exe" download_demo.py || goto failed
".venv\Scripts\python.exe" app.py || goto failed
exit /b 0
:failed
echo Check Python 3.12, internet access and the error above.
pause
exit /b 1
