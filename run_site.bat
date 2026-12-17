@echo off
cd /d "%~dp0"
call setup.bat || goto failed
if not exist "models\local_cnn_best.pth" if not exist "models\resnet18_best.pth" (
    ".venv\Scripts\python.exe" download_demo.py || goto failed
)
".venv\Scripts\python.exe" app.py --lan || goto failed
exit /b 0
:failed
echo Check Python 3.12, internet access and the error above.
pause
exit /b 1
