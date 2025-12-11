@echo off
REM ============================================================
REM MORA System - Setup Script for Windows (CMD)
REM Funciona em qualquer PC com Python 3.9+
REM ============================================================

setlocal enabledelayedexpansion

echo.
echo =========================================================
echo   MORA Multi-Agent System - Setup
echo =========================================================
echo.

REM Verificar Python
echo [1/5] Verificando Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERRO] Python nao encontrado!
    echo Instale Python 3.9+ de: https://www.python.org/downloads/
    exit /b 1
)
for /f "tokens=*" %%i in ('python --version 2^>^&1') do set PYTHON_VER=%%i
echo [OK] %PYTHON_VER%

REM Criar venv se nao existir
if not exist "venv" (
    echo [2/5] Criando ambiente virtual...
    python -m venv venv
    echo [OK] Ambiente virtual criado
) else (
    echo [2/5] Ambiente virtual ja existe
)

REM Ativar venv
echo [3/5] Ativando ambiente virtual...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo [ERRO] Falha ao ativar venv
    exit /b 1
)
echo [OK] Ambiente ativado

REM Atualizar pip
echo [4/5] Atualizando pip...
python -m pip install --upgrade pip setuptools wheel >nul 2>&1
echo [OK] pip atualizado

REM Instalar dependências
echo [5/5] Instalando dependencias...
echo      (pode levar alguns minutos...)

set "packages=python-dotenv requests pandas numpy pydantic tqdm openai langchain langgraph langchain-community langchain-openai langchain-core rdflib sparqlwrapper owlready2 pytest"

for %%p in (%packages%) do (
    echo      instalando %%p...
    pip install %%p --prefer-binary >nul 2>&1
    if errorlevel 1 (
        echo      [AVISO] Falha ao instalar %%p
    )
)

echo [OK] Instalacao concluida

REM Criar diretórios
echo.
echo Criando estrutura de diretorios...
if not exist "data\ontology" mkdir data\ontology
if not exist "data\documents" mkdir data\documents
if not exist "data\test_data" mkdir data\test_data
if not exist "logs" mkdir logs
echo [OK] Diretorios criados

REM Verificar .env
echo.
if not exist ".env" (
    echo Criando arquivo .env...
    copy .env.example .env >nul
    echo [OK] .env criado (baseado em .env.example)
) else (
    echo [OK] .env ja existe
)

REM Teste final
echo.
echo Testando importacoes...
python -c "import langchain, owlready2, rdflib; print('[OK] Todas as bibliotecas importadas com sucesso!')" 
if errorlevel 1 (
    echo [ERRO] Falha ao testar importacoes
    exit /b 1
)

echo.
echo =========================================================
echo   [SUCESSO] Setup completo!
echo =========================================================
echo.
echo Proximos passos:
echo   1. Configure .env com suas credenciais
echo   2. Rode: cd demo
echo   3. Rode: python cli_interface.py
echo.
