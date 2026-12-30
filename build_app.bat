@echo off
rem Builds the installer app. It holds only differences (patch.zip), never game files.
rem Needs: the finished pack in installer\payload\BreathOfTheWild_Arabic_NoStatues and your own game in ..\games
if not exist "%~dp0installer\payload\BreathOfTheWild_Arabic_NoStatues\rules.txt" (echo The pack is missing from installer\payload & exit /b 1)
python "%~dp0installer\make_patch.py" "%~dp0installer\payload\BreathOfTheWild_Arabic_NoStatues" "%~dp0..\games" || exit /b 1
python -m PyInstaller --noconfirm --onefile --windowed --name BotW_Arabic_Installer --distpath "%~dp0." --workpath "%~dp0installer\build" --specpath "%~dp0installer\build" --paths "%~dp0installer" --add-data "%~dp0installer\patch.zip;." "%~dp0installer\installer.py"
