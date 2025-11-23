import time
from absl import app, logging
import cv2
import numpy as np
import tensorflow.compat.v1 as tf
from flask import Flask, request, Response, jsonify, send_from_directory, abort
import os
from .config import shooting_result
import sys
from sys import platform
import argparse

# Configure matplotlib to use non-GUI backend (critical for macOS threading)
import matplotlib
matplotlib.use('Agg')  # Must be before importing pyplot
import matplotlib.pyplot as plt

from scipy.optimize import curve_fit
from .utils import detect_shot, detect_image, detect_API, tensorflow_init, openpose_init
from statistics import mean
tf.disable_v2_behavior()

def compress_video_for_processing(input_path, max_width=1280):
    """
    Comprime el video para procesamiento más rápido.
    Retorna la ruta del video comprimido o el original si falla.
    """
    try:
        # Crear ruta para video comprimido
        dir_name = os.path.dirname(input_path)
        base_name = os.path.basename(input_path)
        name, ext = os.path.splitext(base_name)
        compressed_path = os.path.join(dir_name, f"{name}_compressed{ext}")
        
        # Si ya existe el comprimido, usarlo
        if os.path.exists(compressed_path):
            print(f"✓ Usando video comprimido existente: {compressed_path}")
            return compressed_path
        
        print(f"🔄 Comprimiendo video para mejor procesamiento...")
        
        # Abrir video original
        cap = cv2.VideoCapture(input_path)
        if not cap.isOpened():
            print("⚠️ No se pudo abrir el video para comprimir, usando original")
            return input_path
        
        # Obtener propiedades
        original_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        original_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        fps = cap.get(cv2.CAP_PROP_FPS)
        
        # Calcular nuevas dimensiones - solo comprimir si es necesario
        if original_width <= max_width:
            cap.release()
            print(f"  ✓ Video ya tiene tamaño óptimo ({original_width}x{original_height}), no se comprime")
            return input_path
        
        scale = max_width / original_width
        new_width = max_width
        new_height = int(original_height * scale)
        
        print(f"  - Resolución original: {original_width}x{original_height}")
        print(f"  - Resolución comprimida: {new_width}x{new_height}")
        
        # Crear VideoWriter con mejor calidad (H264 es mejor que mp4v)
        # Intentar usar H264, si no funciona, usar mp4v
        try:
            fourcc = cv2.VideoWriter_fourcc(*'avc1')  # H264 - mejor calidad
        except:
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')  # Fallback
        
        out = cv2.VideoWriter(compressed_path, fourcc, fps, (new_width, new_height))
        
        frame_count = 0
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Redimensionar si es necesario
            if original_width > max_width:
                frame = cv2.resize(frame, (new_width, new_height))
            
            out.write(frame)
            frame_count += 1
            
            # Mostrar progreso cada 100 frames
            if frame_count % 100 == 0:
                print(f"  - Comprimidos {frame_count} frames...")
        
        cap.release()
        out.release()
        
        # Verificar que el archivo comprimido se creó correctamente
        if os.path.exists(compressed_path):
            original_size = os.path.getsize(input_path) / (1024 * 1024)
            compressed_size = os.path.getsize(compressed_path) / (1024 * 1024)
            print(f"✓ Video comprimido: {original_size:.2f}MB → {compressed_size:.2f}MB")
            print(f"✓ Total frames: {frame_count}")
            return compressed_path
        else:
            print("⚠️ No se pudo crear el video comprimido, usando original")
            return input_path
            
    except Exception as e:
        print(f"⚠️ Error al comprimir video: {e}")
        print("⚠️ Usando video original")
        return input_path

def getVideoStream(video_path):
    # Validar que la ruta del video no es None
    if video_path is None:
        print("❌ Error: video_path es None")
        return
    
    # Asegurar que la ruta sea absoluta para evitar problemas
    if not os.path.isabs(video_path):
        video_path = os.path.abspath(video_path)
    
    # Comprimir video para procesamiento más rápido (no tanto para mantener precisión)
    compressed_path = compress_video_for_processing(video_path, max_width=1280)
    original_video_path = video_path  # Guardar referencia al original
    
    datum, opWrapper = openpose_init()
    detection_graph, image_tensor, boxes, scores, classes, num_detections = tensorflow_init()

    cap = cv2.VideoCapture(compressed_path)
    
    # Verificar que el video se abrió correctamente
    if not cap.isOpened():
        print(f"❌ Error: No se pudo abrir el video: {compressed_path}")
        cap.release()
        # Limpiar video comprimido si falló
        if compressed_path != original_video_path and os.path.exists(compressed_path):
            try:
                os.remove(compressed_path)
            except:
                pass
        return
    
    width = cap.get(cv2.CAP_PROP_FRAME_WIDTH)
    height = cap.get(cv2.CAP_PROP_FRAME_HEIGHT)
    fps = cap.get(cv2.CAP_PROP_FPS)
    
    print(f"✓ Video abierto para procesamiento: {compressed_path}")
    print(f"  - Resolución: {int(width)}x{int(height)}")
    print(f"  - FPS: {fps}")
    
    # Ya no necesitamos reducir más porque el video ya viene comprimido
    scale_factor = 1.0
    
    trace = np.full((int(height), int(width), 3), 255, np.uint8)

    fig = plt.figure()
    #objects to store detection status
    previous = {
    'ball': np.array([0, 0]),  # x, y
    'hoop': np.array([0, 0, 0, 0]),  # xmin, ymax, xmax, ymin
        'hoop_height': 0
    }
    during_shooting = {
        'isShooting': False,
        'balls_during_shooting': [],
        'release_angle_list': [],
        'release_point': []
    }
    shooting_pose = {
        'ball_in_hand': False,
        'elbow_angle': 370,
        'knee_angle': 370,
        'ballInHand_frames': 0,
        'elbow_angle_list': [],
        'knee_angle_list': [],
        'ballInHand_frames_list': []
    }
    shot_result = {
        'displayFrames': 0,
        'release_displayFrames': 0,
        'judgement': ""
    }

    config = tf.ConfigProto()
    config.gpu_options.allow_growth = True
    config.gpu_options.per_process_gpu_memory_fraction = 0.25  # Reducido más para evitar cuelgues
    config.allow_soft_placement = True  # Permitir colocación flexible
    config.log_device_placement = False  # No log de dispositivos para menor overhead

    skip_count = 0
    frame_counter = 0
    error_count = 0
    max_errors = 10
    
    try:
        with tf.Session(graph=detection_graph, config=config) as sess:
            while True:
                try:
                    ret, img = cap.read()
                    if ret == False or img is None:
                        break
                    
                    # El video ya viene comprimido, no necesitamos resize adicional
                    
                    skip_count += 1
                    # Procesar cada 4 frames - mejor precisión para detección de tiros
                    if(skip_count < 4):
                        continue
                    skip_count = 0
                    frame_counter += 1
                    
                    detection, trace = detect_shot(img, trace, width, height, sess, image_tensor, boxes, scores, classes,
                                                num_detections, previous, during_shooting, shot_result, fig, datum, opWrapper, shooting_pose)

                    # Reducir más el tamaño para streaming más ligero
                    detection = cv2.resize(detection, (0, 0), fx=0.6, fy=0.6)
                    
                    # Reducir aún más la calidad JPEG para menos datos
                    encode_param = [int(cv2.IMWRITE_JPEG_QUALITY), 65]
                    frame = cv2.imencode('.jpg', detection, encode_param)[1].tobytes()
                    result = (b'--frame\r\n'b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')
                    yield result
                    
                except Exception as e:
                    error_count += 1
                    print(f"⚠️ Error procesando frame {frame_counter}: {e}")
                    if error_count > max_errors:
                        print(f"❌ Demasiados errores ({error_count}), abortando")
                        break
                    continue
    finally:
        # Liberar recursos SIEMPRE, incluso si hay errores
        cap.release()
        print(f"✓ VideoCapture liberado")
        print(f"✓ Frames procesados: {frame_counter}")
        
        # Limpiar video comprimido si existe
        if compressed_path != original_video_path and os.path.exists(compressed_path):
            try:
                os.remove(compressed_path)
                print(f"✓ Video comprimido temporal eliminado")
            except Exception as e:
                print(f"⚠️ No se pudo eliminar video comprimido: {e}")


    # getting average shooting angle (with safety checks)
    try:
        if len(shooting_pose['elbow_angle_list']) > 0:
            shooting_result['avg_elbow_angle'] = round(mean(shooting_pose['elbow_angle_list']), 2)
        else:
            shooting_result['avg_elbow_angle'] = 0
            print("⚠️ No elbow angle data collected")
    except:
        shooting_result['avg_elbow_angle'] = 0

    try:
        if len(shooting_pose['knee_angle_list']) > 0:
            shooting_result['avg_knee_angle'] = round(mean(shooting_pose['knee_angle_list']), 2)
        else:
            shooting_result['avg_knee_angle'] = 0
            print("⚠️ No knee angle data collected")
    except:
        shooting_result['avg_knee_angle'] = 0

    try:
        if len(during_shooting['release_angle_list']) > 0:
            shooting_result['avg_release_angle'] = round(mean(during_shooting['release_angle_list']), 2)
        else:
            shooting_result['avg_release_angle'] = 0
            print("⚠️ No release angle data collected")
    except:
        shooting_result['avg_release_angle'] = 0

    try:
        if len(shooting_pose['ballInHand_frames_list']) > 0:
            # Ajustado a 4 frames por procesamiento
            shooting_result['avg_ballInHand_time'] = round(mean(shooting_pose['ballInHand_frames_list']) * (4 / fps), 2)
        else:
            shooting_result['avg_ballInHand_time'] = 0
            print("⚠️ No ball-in-hand data collected")
    except:
        shooting_result['avg_ballInHand_time'] = 0

    print("✓ Results Summary:")
    print(f"  - Attempts: {shooting_result['attempts']}")
    print(f"  - Made: {shooting_result['made']}")
    print(f"  - Missed: {shooting_result['miss']}")
    print(f"  - Avg elbow angle: {shooting_result['avg_elbow_angle']}°")
    print(f"  - Avg knee angle: {shooting_result['avg_knee_angle']}°")
    print(f"  - Avg release angle: {shooting_result['avg_release_angle']}°")
    print(f"  - Avg ball-in-hand time: {shooting_result['avg_ballInHand_time']}s")

    plt.title("Trajectory Fitting", figure=fig)
    plt.ylim(bottom=0, top=height)
    trajectory_path = os.path.join(
        os.getcwd(), "static/detections/trajectory_fitting.jpg")
    
    try:
        fig.savefig(trajectory_path)
        print(f"✓ Trajectory guardado en: {trajectory_path}")
    except Exception as e:
        print(f"⚠️ Error guardando trajectory: {e}")
    finally:
        plt.close(fig)  # Cerrar la figura para liberar memoria
        print("✓ Figura matplotlib cerrada")
    
    trace_path = os.path.join(os.getcwd(), "static/detections/basketball_trace.jpg")
    try:
        cv2.imwrite(trace_path, trace)
        print(f"✓ Trace guardado en: {trace_path}")
    except Exception as e:
        print(f"⚠️ Error guardando trace: {e}")

def get_image(image_path, img_name, response):
    output_path = './static/detections/'
    # reading the images & apply detection 
    image = cv2.imread(image_path)
    filename = img_name
    detection = detect_image(image, response)

    cv2.imwrite(output_path + '{}' .format(filename), detection)
    print('output saved to: {}'.format(output_path + '{}'.format(filename)))

def detectionAPI(response, image_path):
    image = cv2.imread(image_path)
    detect_API(response, image)
