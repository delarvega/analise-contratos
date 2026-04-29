@echo off
echo Iniciando build do Analisador de Contratos...
pip install -r requirements.txt
pyinstaller --noconfirm --onefile --windowed ^
--add-data "frontend/static;static" ^
--add-data "frontend/templates;templates" ^
--add-data "backend/database;database" ^
--name "AnalisePro" ^
backend/main.py
echo Build concluído! O executável está na pasta dist.
pause
