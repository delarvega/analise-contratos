@echo off
REM Script de Inicialização - AnalisePro
REM Este script inicia o Ollama e depois abre o AnalisePro

echo.
echo ============================================================
echo  ANALISADOR DE CONTRATOS - AnalisePro
echo ============================================================
echo.

REM Verificar se Ollama está instalado
echo [1/3] Verificando Ollama...
where ollama >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo ❌ ERRO: Ollama não encontrado!
    echo.
    echo Para usar o AnalisePro, você precisa:
    echo  1. Instalar Ollama em https://ollama.ai
    echo  2. Executar em um terminal: ollama pull phi3:mini
    echo  3. Fechar este script e tentar novamente
    echo.
    pause
    exit /b 1
)

echo ✅ Ollama encontrado

REM Verificar porta 8000
echo.
echo [2/3] Verificando porta 8000...
netstat -ano | find ":8000 " >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo ⚠️  Porta 8000 já está em uso
    echo  Encerrando processo anterior...
    REM Tentar buscar o PID
    for /f "tokens=5" %%a in ('netstat -ano ^| find ":8000 "') do (
        taskkill /PID %%a /F 2>nul
    )
    timeout /t 1 /nobreak >nul
) else (
    echo ✅ Porta 8000 disponível
)

REM Iniciar Ollama em background
echo.
echo [3/3] Iniciando Ollama...
start /b ollama serve >nul 2>&1
echo ✅ Ollama iniciado em background

REM Aguardar um pouco para Ollama inicializar
echo.
echo ⏳ Aguardando inicialização (5 segundos)...
timeout /t 5 /nobreak >nul

REM Iniciar AnalisePro
echo.
echo 🚀 Iniciando AnalisePro...
echo.

REM Executar em modo development para ver erros
cd /d "%~dp0"
python backend/main.py

pause
