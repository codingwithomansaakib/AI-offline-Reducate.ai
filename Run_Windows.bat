@echo off
cd /d "%~dp0"
python -m pip install -r requirements.txt || goto fail
ollama show qwen2.5:1.5b >nul 2>&1 || ollama pull qwen2.5:1.5b || goto fail
python assistant.py || goto fail
if exist Evaluation_results.xlsx goto existing
choice /M "Run both evaluation rounds now"
if errorlevel 2 exit /b
python evaluate.py || goto fail
echo Review Evaluation_results.xlsx in Excel.
pause
exit /b
:existing
echo Rename the existing results workbook before another run.
pause
exit /b
:fail
echo Check the message above and the README.
pause
