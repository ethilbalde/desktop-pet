@echo off
rem Construit Desktop Pet : version portable (DesktopPet.exe), version dossier et installateur (DesktopPet_Setup.exe).
rem Prerequis : Python + "pip install pyinstaller pillow", et Inno Setup 6 (gratuit, https://jrsoftware.org/isdl.php)
cd /d "%~dp0"
python construire.py
pause
