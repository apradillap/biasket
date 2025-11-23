import os
import sys
import cv2
from dotenv import load_dotenv

from flask import Flask, render_template, Response,  request, session, redirect, url_for, send_from_directory, flash, jsonify, abort
from werkzeug.utils import secure_filename
from PIL import Image

from src.config import shooting_result
from src.app_helper import getVideoStream, get_image, detectionAPI

# Load environment variables from .env file
load_dotenv()

app = Flask(__name__)

# Configuration from environment variables
app.config['UPLOAD_FOLDER'] = os.getenv('UPLOAD_FOLDER', './static/uploads')
app.config['MAX_CONTENT_LENGTH'] = int(os.getenv('MAX_CONTENT_LENGTH', 100 * 1024 * 1024))  # 100MB para videos más grandes
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 0  # Disable caching
app.secret_key = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')

# Configurar timeout para respuestas de stream
app.config['RESPONSE_TIMEOUT'] = 300  # 5 minutos

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True) 

@app.route("/")
def index():
    return render_template("index.html")

@app.route('/detection_json', methods=['GET', 'POST'])
def detection_json():
    if request.method == 'POST':
        response = []
        f = request.files['image']
        # create a secure filename
        filename = secure_filename(f.filename)
        print("filename", filename)
        # save file to /static/uploads
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        print("filepath", filepath)
        f.save(filepath)
        detectionAPI(response, filepath)
        print(response)
        try:
            return jsonify(response), 200
        except FileNotFoundError:
            abort(404)


@app.route('/sample_detection', methods=['GET', 'POST'])
def upload_sample_image():
    if request.method == 'POST':
        response = []
        filename = "sample_image.jpg"
        print("filename", filename)
        filepath = "./static/uploads/sample_image.jpg"
        print("filepath", filepath)
        get_image(filepath, filename, response)
        return render_template("shot_detection.html", display_detection=filename, fname=filename, response=response)

@app.route('/basketball_detection', methods=['GET', 'POST'])
def upload_image():
    if request.method == 'POST':
        response = []
        f = request.files['image']
        # create a secure filename
        filename = secure_filename(f.filename)
        print("filename", filename)
        # save file to /static/uploads
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        print("filepath", filepath)
        f.save(filepath)
        get_image(filepath, filename, response)
        return render_template("shot_detection.html", display_detection=filename, fname=filename, response=response)

@app.route('/sample_analysis', methods=['GET', 'POST'])
def upload_video():
    global shooting_result
    shooting_result['attempts'] = 0
    shooting_result['made'] = 0
    shooting_result['miss'] = 0
    shooting_result['avg_elbow_angle'] = 0
    shooting_result['avg_knee_angle'] = 0
    shooting_result['avg_release_angle'] = 0
    shooting_result['avg_ballInHand_time'] = 0
    
    # Limpiar archivos de detección anteriores
    trajectory_file = "./static/detections/trajectory_fitting.jpg"
    trace_file = "./static/detections/basketball_trace.jpg"
    
    for file_path in [trajectory_file, trace_file]:
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                print(f"✓ Archivo anterior eliminado: {file_path}")
        except Exception as e:
            print(f"⚠️ No se pudo eliminar {file_path}: {e}")
    
    if request.method == 'POST':
        filename = "sample_video.mp4"
        filepath = "./static/uploads/sample_video.mp4"
        print(f"📹 Usando video de muestra: {filename}")
        print(f"📂 Ruta: {filepath}")
        
        # Verificar que el archivo existe
        if not os.path.exists(filepath):
            flash('El video de muestra no existe')
            return redirect(url_for('index'))
        
        session['video_path'] = filepath
        # Limpiar flag de procesamiento previo para permitir nuevo análisis
        processing_key = f'processed_{filepath}'
        if session.get(processing_key):
            print(f"🔄 Limpiando flag de procesamiento previo para: {filepath}")
        session.pop(processing_key, None)
        session.modified = True
        return render_template("shooting_analysis.html")

@app.route('/shooting_analysis', methods=['GET', 'POST'])
def upload_sample_video():
    global shooting_result
    shooting_result['attempts'] = 0
    shooting_result['made'] = 0
    shooting_result['miss'] = 0
    shooting_result['avg_elbow_angle'] = 0
    shooting_result['avg_knee_angle'] = 0
    shooting_result['avg_release_angle'] = 0
    shooting_result['avg_ballInHand_time'] = 0
    
    # Limpiar archivos de detección anteriores
    trajectory_file = "./static/detections/trajectory_fitting.jpg"
    trace_file = "./static/detections/basketball_trace.jpg"
    
    for file_path in [trajectory_file, trace_file]:
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                print(f"✓ Archivo anterior eliminado: {file_path}")
        except Exception as e:
            print(f"⚠️ No se pudo eliminar {file_path}: {e}")
    
    if request.method == 'POST':
        if 'video' not in request.files:
            flash('No se seleccionó ningún archivo de video')
            return redirect(request.url)
        
        f = request.files['video']
        
        if f.filename == '':
            flash('No se seleccionó ningún archivo')
            return redirect(request.url)
        
        # create a secure filename
        filename = secure_filename(f.filename)
        print(f"📹 Subiendo video: {filename}")
        
        # save file to /static/uploads
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        print(f"💾 Guardando en: {filepath}")
        
        try:
            f.save(filepath)
            
            # Verificar que el archivo se guardó correctamente
            if not os.path.exists(filepath):
                flash('Error al guardar el archivo')
                return redirect(request.url)
            
            file_size = os.path.getsize(filepath)
            print(f"✓ Video guardado correctamente ({file_size} bytes)")
            
            session['video_path'] = filepath
            # Limpiar flag de procesamiento previo para permitir nuevo análisis
            processing_key = f'processed_{filepath}'
            if session.get(processing_key):
                print(f"🔄 Limpiando flag de procesamiento previo para: {filepath}")
            session.pop(processing_key, None)
            session.modified = True
            return render_template("shooting_analysis.html")
            
        except Exception as e:
            print(f"❌ Error al guardar el video: {e}")
            flash(f'Error al procesar el video: {str(e)}')
            return redirect(request.url)

@app.route('/video_feed')
def video_feed():
    global shooting_result
    
    video_path = session.get('video_path', None)
    
    # Validar que hay una ruta de video en la sesión
    if not video_path:
        print("❌ Error: No hay ruta de video en la sesión")
        return Response("Error: No video path in session", status=400)
    
    # Validar que el archivo existe
    if not os.path.exists(video_path):
        print(f"❌ Error: El archivo no existe: {video_path}")
        return Response(f"Error: Video file not found: {video_path}", status=404)
    
    # Evitar procesamiento duplicado - verificar si ya se procesó este video
    processing_key = f'processed_{video_path}'
    if session.get(processing_key, False):
        print(f"⚠️ Video ya procesado en esta sesión: {video_path}")
        print(f"📊 Resultados actuales: Attempts={shooting_result['attempts']}, Made={shooting_result['made']}, Miss={shooting_result['miss']}")
        print("💡 Si quieres reprocesar, sube el video de nuevo")
        # Retornar empty stream para evitar reprocesamiento
        return Response(b'', mimetype='multipart/x-mixed-replace; boundary=frame')
    
    # Marcar como procesado antes de comenzar
    session[processing_key] = True
    session.modified = True  # Asegurar que la sesión se guarde
    print(f"🔐 Video marcado como en procesamiento: {processing_key}")
    
    # Verificar tamaño del archivo
    file_size_mb = os.path.getsize(video_path) / (1024 * 1024)
    print(f"🎥 Iniciando stream de video: {video_path}")
    print(f"📦 Tamaño del archivo: {file_size_mb:.2f} MB")
    
    try:
        stream = getVideoStream(video_path)
        if stream is None:
            print("❌ Error: getVideoStream devolvió None")
            return Response("Error: Could not open video stream", status=500)
        
        # Stream con timeout implícito por el generador
        return Response(stream,
                        mimetype='multipart/x-mixed-replace; boundary=frame',
                        headers={
                            'Cache-Control': 'no-cache, no-store, must-revalidate',
                            'Pragma': 'no-cache',
                            'Expires': '0',
                            'X-Accel-Buffering': 'no'  # Desactivar buffering en nginx si se usa
                        })
    except Exception as e:
        print(f"❌ Error en video_feed: {e}")
        import traceback
        traceback.print_exc()
        return Response(f"Error processing video: {str(e)}", status=500)

@app.route("/result", methods=['GET', 'POST'])
def result():
    return render_template("result.html", shooting_result=shooting_result)

#disable caching
@app.after_request
def after_request(response):
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate, public, max-age=0"
    response.headers["Expires"] = 0
    response.headers["Pragma"] = "no-cache"
    return response

if __name__ == '__main__':
    debug_mode = os.getenv('FLASK_DEBUG', 'True').lower() in ['true', '1', 'yes']
    host = os.getenv('HOST', '0.0.0.0')
    port = int(os.getenv('PORT', 5000))
    app.run(debug=debug_mode, host=host, port=port, use_reloader=True)
