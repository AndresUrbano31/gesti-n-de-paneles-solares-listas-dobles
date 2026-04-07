#!/bin/bash
# =====================================================
#  SISTEMA DE GESTIÓN DE PANELES SOLARES
#  Granja Fotovoltaica -- Lista Doblemente Enlazada
#  Universidad Cooperativa de Colombia
# =====================================================

echo ""
echo " ====================================================="
echo "  SISTEMA DE GESTIÓN DE PANELES SOLARES"
echo "  Granja Fotovoltaica — Lista Doblemente Enlazada"
echo "  Universidad Cooperativa de Colombia"
echo " ====================================================="
echo ""

# Detectar comando Python disponible
PYTHON_CMD=""
if command -v python3 &>/dev/null; then
    PYTHON_CMD="python3"
elif command -v python &>/dev/null; then
    PYTHON_CMD="python"
else
    echo " ERROR: Python no está instalado."
    echo " Instálalo con:"
    echo "   Ubuntu/Debian: sudo apt install python3"
    echo "   macOS:         brew install python3"
    echo ""
    exit 1
fi

echo " Python detectado:"
$PYTHON_CMD --version
echo ""

# Verificar versión mínima (3.10)
$PYTHON_CMD -c "
import sys
if sys.version_info < (3, 10):
    print(' ERROR: Se requiere Python 3.10 o superior.')
    print(f' Versión actual: {sys.version}')
    sys.exit(1)
print(' Versión: OK')
" || exit 1

# Verificar tkinter
$PYTHON_CMD -c "import tkinter; print(' tkinter: OK')" 2>/dev/null
if [ $? -ne 0 ]; then
    echo ""
    echo " ERROR: tkinter no está disponible."
    echo " Instálalo con:"
    echo "   Ubuntu/Debian: sudo apt install python3-tk"
    echo "   macOS:         brew install python-tk"
    echo ""
    exit 1
fi

echo ""
echo " Iniciando aplicación..."
echo ""

# Ejecutar desde el directorio del script
cd "$(dirname "$0")"
$PYTHON_CMD granja_solar.py
