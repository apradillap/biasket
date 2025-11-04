#!/bin/bash

# AI Basketball Analysis - Installation Script
# This script automates the installation process

set -e  # Exit on error

echo "🏀 AI Basketball Analysis - Instalación"
echo "========================================"
echo ""

# Check Python 3.9 availability
if ! command -v python3.9 &> /dev/null; then
    echo "❌ Error: Python 3.9 no está instalado"
    echo "Por favor, instala Python 3.9 antes de continuar:"
    echo "  brew install python@3.9"
    exit 1
fi

echo "✓ Python 3.9 encontrado"
echo ""

# Create virtual environment
echo "📦 Creando entorno virtual..."
python3.9 -m venv venv
echo "✓ Entorno virtual creado"
echo ""

# Activate virtual environment
echo "🔧 Activando entorno virtual..."
source venv/bin/activate
echo "✓ Entorno virtual activado"
echo ""

# Upgrade pip
echo "⬆️  Actualizando pip..."
pip install --upgrade pip
echo "✓ pip actualizado"
echo ""

# Install dependencies
echo "📥 Instalando dependencias..."
pip install -r requirements.txt
echo "✓ Dependencias instaladas"
echo ""

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "📝 Creando archivo .env..."
    cp env.example .env
    echo "✓ Archivo .env creado"
    echo ""
    echo "⚠️  IMPORTANTE: Edita el archivo .env y cambia SECRET_KEY en producción"
else
    echo "✓ Archivo .env ya existe"
fi
echo ""

# Create necessary directories
echo "📁 Creando directorios necesarios..."
mkdir -p static/uploads
mkdir -p static/detections
echo "✓ Directorios creados"
echo ""

echo "✅ ¡Instalación completada!"
echo ""
echo "Para iniciar la aplicación:"
echo "  1. Activa el entorno virtual: source venv/bin/activate"
echo "  2. Ejecuta la aplicación: python app.py"
echo "  3. Abre tu navegador en: http://localhost:5000"
echo ""
echo "Para desactivar el entorno virtual: deactivate"

