@echo off
where pythonw >nul 2>nul && (start "" pythonw "%~dp0ordnergenerator.pyw" & exit /b)
where pyw >nul 2>nul && (start "" pyw -3 "%~dp0ordnergenerator.pyw" & exit /b)
echo Python wurde nicht gefunden. Bitte Python 3 installieren (python.org).
pause
