@echo off
chcp 65001 >nul
title TabDeck Baslatici
cd /d "%~dp0"

if not exist "venv\Scripts\python.exe" (
    echo [TabDeck] Ilk kurulum: Sanal ortam olusturuluyor...
    python -m venv venv
)

call venv\Scripts\activate.bat
echo [TabDeck] Kutuphaneler kontrol ediliyor...
python -m pip install -r requirements.txt -q

start "" "venv\Scripts\pythonw.exe" "pc_server\pc_gui.py"
exit