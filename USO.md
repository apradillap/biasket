# 🏀 Guía de Uso - AI Basketball Analysis

## 🌐 Acceso a la Aplicación

La aplicación está corriendo en: **http://localhost:5005**

## 📋 Funcionalidades Principales

### 1. 🎥 Análisis de Tiros (Shooting Analysis)

**Objetivo:** Analizar videos de tiros de baloncesto y obtener estadísticas detalladas.

**Cómo usar:**
1. Ve a la página principal
2. Selecciona la opción "Shooting Analysis"
3. Sube un video (.mp4) de tiros de baloncesto
4. El sistema analizará:
   - ✅ Tiros acertados (verde)
   - ❌ Tiros fallados (rojo)
   - 🔵 Detecciones normales
   - 🟣 Tiros indeterminados

**Resultados:**
- Número total de intentos
- Tiros acertados vs fallados
- Ángulos promedio (codo, rodilla, lanzamiento)
- Tiempo promedio de balón en mano

### 2. 🖼️ Detección de Baloncesto (Basketball Detection)

**Objetivo:** Detectar balones de baloncesto en imágenes estáticas.

**Cómo usar:**
1. Selecciona "Basketball Detection"
2. Sube una imagen (.jpg, .png)
3. El sistema mostrará:
   - Bounding boxes alrededor de los balones detectados
   - Nivel de confianza de cada detección
   - Coordenadas de las detecciones

### 3. 🧍 Análisis de Pose

**Objetivo:** Analizar la postura del jugador durante el tiro.

**Características analizadas:**
- **Ángulo del codo:** Posición del brazo al lanzar
- **Ángulo de la rodilla:** Flexión de las piernas
- **Ángulo de release:** Ángulo de liberación del balón
- **Tiempo de balón en mano:** Desde que toma el balón hasta que lo suelta

### 4. 🔌 API REST

**Endpoint:** `/detection_json`  
**Método:** `POST`  
**Content-Type:** `multipart/form-data`

**Ejemplo con curl:**
```bash
curl -X POST http://localhost:5005/detection_json \
  -F "image=@/ruta/a/tu/imagen.jpg"
```

**Respuesta JSON:**
```json
[
  {
    "confidence": 0.95,
    "coordinates": [x1, y1, x2, y2],
    "class": "basketball"
  }
]
```

## 📁 Archivos de Ejemplo

Ya tienes videos de muestra en `static/uploads/`:
- `sample_video.mp4` - Video de ejemplo
- `one_score_one_miss.mp4` - Un tiro acertado y uno fallado
- `multi_angle.mp4` - Video con múltiples ángulos

## 🎯 Consejos para Mejores Resultados

### Para Análisis de Video:
- ✅ **Usa videos con buena iluminación**
- ✅ **Mantén la canasta visible en el cuadro**
- ✅ **Evita videos con demasiado movimiento de cámara**
- ✅ **Resolución recomendada: 720p o superior**
- ⚠️ **Tamaño máximo: 16MB** (configurable en .env)

### Para Detección de Imágenes:
- ✅ **Imágenes claras y enfocadas**
- ✅ **El balón debe ser visible**
- ✅ **Evita imágenes muy oscuras o borrosas**

## 🔧 Configuración

Puedes ajustar la configuración en el archivo `.env`:

```env
# Cambiar el puerto
PORT=8000

# Aumentar el límite de tamaño de archivo (en bytes)
MAX_CONTENT_LENGTH=33554432  # 32MB

# Modo debug (desactivar en producción)
FLASK_DEBUG=True
```

Después de cambiar `.env`, reinicia la aplicación:
```bash
# Detener el servidor (Ctrl+C)
# Volver a iniciar
source venv/bin/activate
python app.py
```

## 📊 Interpretación de Resultados

### Colores en el Análisis de Video:
- 🔵 **Azul:** Balón detectado, estado normal
- 🟣 **Morado:** Tiro en proceso de análisis
- 🟢 **Verde:** ¡Canasta! Tiro acertado
- 🔴 **Rojo:** Tiro fallado

### Métricas de Pose:
- **Ángulo de codo ideal:** 90-100 grados en el punto más bajo
- **Ángulo de rodilla ideal:** 110-130 grados durante el lanzamiento
- **Ángulo de release:** Típicamente 45-50 grados para tiros óptimos

## 🐛 Solución de Problemas

### La aplicación no carga
```bash
# Verifica que el servidor esté corriendo
lsof -ti:5005

# Si no aparece nada, reinicia:
source venv/bin/activate
python app.py
```

### Error al subir archivos
- Verifica el tamaño del archivo (máximo 16MB por defecto)
- Asegúrate de usar formatos compatibles (.mp4, .jpg, .png)

### Los resultados son inexactos
- OpenPose requiere GPU con CUDA para mejor rendimiento
- En CPU, el procesamiento será más lento y menos preciso
- Considera usar videos más cortos o con mejor calidad

## 🎨 Estructura de la Interfaz Web

```
Página Principal (/)
├── Shot Detection → Detección en imágenes
│   ├── Upload Image
│   └── View Results
│
├── Shooting Analysis → Análisis de video
│   ├── Upload Video
│   ├── View Analysis
│   └── Download Results
│
└── API Documentation
```

## 📱 Endpoints Disponibles

| Ruta | Método | Descripción |
|------|--------|-------------|
| `/` | GET | Página principal |
| `/detection_json` | POST | API de detección (JSON) |
| `/basketball_detection` | POST | Detección en imagen (Web) |
| `/sample_detection` | POST | Detección con imagen de ejemplo |
| `/shooting_analysis` | POST | Análisis de video subido |
| `/sample_analysis` | POST | Análisis con video de ejemplo |
| `/video_feed` | GET | Stream de video procesado |
| `/result` | GET | Resultados del análisis |

## 💡 Ejemplos de Uso

### Ejemplo 1: Analizar tu propio video
1. Graba un video de tus tiros
2. Sube el video en "Shooting Analysis"
3. Espera el procesamiento (puede tardar varios minutos)
4. Revisa las estadísticas y mejora tu técnica

### Ejemplo 2: Usar la API desde Python
```python
import requests

url = "http://localhost:5005/detection_json"
files = {'image': open('mi_foto.jpg', 'rb')}

response = requests.post(url, files=files)
detections = response.json()

for detection in detections:
    print(f"Confianza: {detection['confidence']}")
    print(f"Posición: {detection['coordinates']}")
```

### Ejemplo 3: Usar videos de muestra
1. Haz clic en "Try Sample" para usar videos pre-cargados
2. Observa cómo el sistema analiza los tiros
3. Compara con tus propios videos

## 🚀 Siguiente Nivel

Para análisis más avanzados:
- Considera usar una GPU con CUDA para procesamiento más rápido
- Entrena el modelo con tus propios datos
- Explora el código en `src/utils.py` para personalizar el análisis

---

**¿Necesitas ayuda?** Revisa el README.md o consulta la documentación de OpenPose.

¡Disfruta analizando tus tiros! 🏀🎯

