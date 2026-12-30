@echo off
rem Builds the installer app. First put the finished pack in installer\payload\BreathOfTheWild_Arabic_NoStatues
if not exist "%~dp0installer\payload\BreathOfTheWild_Arabic_NoStatues\rules.txt" (echo The pack is missing from installer\payload & exit /b 1)
python -m PyInstaller --noconfirm --onefile --windowed --name BotW_Arabic_NoStatues_Installer --distpath "%~dp0." --workpath "%~dp0installer\build" --specpath "%~dp0installer\build" --add-data "%~dp0installer\payload;payload" "%~dp0installer\installer.py"
