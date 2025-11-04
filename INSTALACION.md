# 🏀 Guía de Instalación - AI Basketball Analysis

## ✅ Instalación Completada

Se ha configurado el proyecto siguiendo las mejores prácticas de desarrollo Python.

## 📦 Lo que se ha instalado

### Entorno Virtual
- **Python 3.9.21** en entorno virtual `venv/`
- Todas las dependencias instaladas y actualizadas

### Dependencias Principales
- **Flask 2.0.0** - Framework web
- **TensorFlow 2.17.1** - Machine Learning (actualizado para macOS ARM)
- **OpenCV 4.11.0.86** - Procesamiento de imágenes
- **NumPy 1.23.5** - Cálculos numéricos
- **Matplotlib 3.9.4** - Visualización
- **python-dotenv 0.19.2** - Gestión de variables de entorno

## 🔧 Configuración Aplicada

### 1. Variables de Entorno (`.env`)
El archivo `.env` ha sido creado con la configuración por defecto:
```env
FLASK_APP=app.py
FLASK_ENV=development
FLASK_DEBUG=True
SECRET_KEY=your-secret-key-here-change-this-in-production
UPLOAD_FOLDER=./static/uploads
MAX_CONTENT_LENGTH=16777216
HOST=0.0.0.0
PORT=5000
```

⚠️ **IMPORTANTE**: Antes de usar en producción, genera una SECRET_KEY segura:
```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

### 2. Archivo `.gitignore` Actualizado
Se ha configurado para ignorar:
- `.env` (archivos de configuración sensibles)
- `venv/` (entorno virtual)
- `static/uploads/*` (archivos subidos por usuarios)
- `static/detections/*.jpg` (resultados generados)

### 3. Código Mejorado
- `app.py` ahora usa variables de entorno desde `.env`
- Configuración de seguridad mejorada
- Creación automática de directorios necesarios

## 🚀 Cómo Usar

### Iniciar la Aplicación

1. **Activa el entorno virtual:**
```bash
source venv/bin/activate
```

2. **Ejecuta la aplicación:**
```bash
python app.py
```

3. **Abre tu navegador en:**
```
http://localhost:5000
```

### Detener la Aplicación
- Presiona `Ctrl + C` en la terminal
- Desactiva el entorno virtual: `deactivate`

## 📁 Estructura del Proyecto

```
biasket/
├── .env                    # Configuración (NO COMMIT)
├── env.example             # Plantilla de configuración
├── .gitignore             # Archivos ignorados por git
├── app.py                 # Aplicación principal (mejorado)
├── requirements.txt       # Dependencias (actualizado)
├── install.sh             # Script de instalación automática
├── venv/                  # Entorno virtual
├── src/                   # Código fuente
│   ├── app_helper.py
│   ├── config.py
│   └── utils.py
├── static/                # Archivos estáticos
│   ├── uploads/          # Archivos subidos
│   └── detections/       # Resultados generados
└── templates/             # Plantillas HTML
```

## 🔄 Reinstalación

Si necesitas reinstalar desde cero:

```bash
# Eliminar entorno virtual anterior
rm -rf venv

# Ejecutar script de instalación
./install.sh
```

## 🛠️ Solución de Problemas

### Error: "ModuleNotFoundError"
Asegúrate de activar el entorno virtual:
```bash
source venv/bin/activate
```

### Error: "Port 5000 already in use"
Cambia el puerto en `.env`:
```env
PORT=8000
```

### TensorFlow no funciona
El proyecto requiere Python 3.9 para compatibilidad con TensorFlow en macOS ARM:
```bash
python --version  # Debe mostrar 3.9.x dentro del venv
```

## 📚 Próximos Pasos

1. **Revisa la configuración** en `.env` y ajusta según necesites
2. **Cambia la SECRET_KEY** antes de usar en producción
3. **Lee el README.md** para más información sobre las funcionalidades
4. **Explora la API** en `/detection_json`

## 🤝 Buenas Prácticas Aplicadas

✅ Entorno virtual para aislar dependencias  
✅ Variables de entorno para configuración sensible  
✅ `.gitignore` configurado correctamente  
✅ Dependencias documentadas y versionadas  
✅ Script de instalación automática  
✅ Código actualizado para usar configuración externa  
✅ Documentación completa  

---

**¡Todo listo para empezar a analizar tiros de baloncesto con IA! 🏀🤖**

