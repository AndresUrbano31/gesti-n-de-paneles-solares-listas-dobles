@echo off
title Sistema de Gestion de Granja Fotovoltaica
color 0E

echo.
echo  =====================================================
echo   SISTEMA DE GESTION DE PANELES SOLARES
echo   Granja Fotovoltaica -- Lista Doblemente Enlazada
echo   Universidad Cooperativa de Colombia
echo  =====================================================
echo.

:: Verificar si Python esta instalado
python --version >nul 2>&1
if %errorlevel% neq 0 (
    py --version >nul 2>&1
    if %errorlevel% neq 0 (
        echo  ERROR: Python no esta instalado o no esta en el PATH.
        echo  Descargalo desde: https://www.python.org/downloads/
        echo.
        pause
        exit /b 1
    ) else (
        set PYTHON_CMD=py
    )
) else (
    set PYTHON_CMD=python
)

:: Verificar version de Python
echo  Verificando Python...
%PYTHON_CMD% --version

:: Verificar tkinter
%PYTHON_CMD% -c "import tkinter" >nul 2>&1
if %errorlevel% neq 0 (
    echo.
    echo  ERROR: tkinter no esta disponible.
    echo  Reinstala Python desde python.org y asegurate de marcar
    echo  la opcion "tcl/tk and IDLE" durante la instalacion.
    echo.
    pause
    exit /b 1
)

echo  tkinter: OK
echo.
echo  Iniciando aplicacion...
echo.

%PYTHON_CMD% granja_solar.py

if %errorlevel% neq 0 (
    echo.
    echo  La aplicacion cerro con un error.
    pause
)
