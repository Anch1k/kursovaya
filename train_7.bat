@echo off
cd /d "%~dp0"
call setup.bat || goto failed
".venv\Scripts\python.exe" train.py --extend --epochs 12 --patience 4 || goto failed
echo Done. See data7\reports\results.json and restart run_site.bat.
pause
exit /b 0
:failed
echo Check the error above. Original weights are unchanged.
pause
exit /b 1
