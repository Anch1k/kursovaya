@echo off
cd /d "%~dp0"
call setup.bat || goto failed
".venv\Scripts\python.exe" prepare_data.py --split || goto failed
".venv\Scripts\python.exe" train.py --model all --epochs 25 --patience 5 || goto failed
echo Done. See data\reports\results.json and restart run_site.bat.
pause
exit /b 0
:failed
echo Check the error above and data\raw folders.
pause
exit /b 1
