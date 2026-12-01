
import cv2
import mediapipe as mp
import socket
import json
import time
import math

from one_euro_filter import OneEuroFilter

from calculos_cinematicos import (
    calcular_rotaciones,
    calcular_cuaterniones
)

from exportador_ros2 import exportar_joint_states
from limites_articulares import aplicar_limites


# ==========================================
# 1. CONFIGURACION UDP
# ==========================================

IP = "127.0.0.1"
PUERTO = 5005

sock = socket.socket(
    socket.AF_INET,
    socket.SOCK_DGRAM
)


# ==========================================
# 2. CONFIGURACION MEDIAPIPE
# ==========================================

mp_pose = mp.solutions.pose
mp_drawing = mp.solutions.drawing_utils

pose = mp_pose.Pose(
    model_complexity=1,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)


# ==========================================
# 3. FILTROS ONE EURO
# ==========================================

filtros = {}

for i in range(33):

    filtros[i] = {
        "x": OneEuroFilter(),
        "y": OneEuroFilter(),
        "z": OneEuroFilter()
    }


# ==========================================
# 4. CONFIGURACION DE CAMARA
# ==========================================

camara = cv2.VideoCapture(0)

camara.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
camara.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

frame_id = 0


# ==========================================
# 5. CONFIGURACION ROS 2
# ==========================================

ultima_exportacion = 0

# Exportar hasta 20 veces por segundo
INTERVALO_EXPORTACION = 0.05

exportaciones = 0

ultimo_reporte = 0

fps = 0.0
tiempo_anterior = time.monotonic()


print("=" * 50)
print("PRODUCTOR MOCAP INICIADO")
print("Destino UDP:", IP, PUERTO)
print("Exportacion ROS 2: hasta 20 Hz")
print("Articulaciones disponibles: 8")
print("Deteccion parcial habilitada")
print("Calculo de cuaterniones habilitado")
print("=" * 50)


# ==========================================
# 6. MOSTRAR ANGULOS EN PANTALLA
# ==========================================

def mostrar_angulo(imagen, nombre, angulo, altura):

    if angulo is not None:

        grados = math.degrees(angulo)

        texto = f"{nombre}: {grados:.1f} grados"

        color = (0, 255, 255)

    else:

        texto = f"{nombre}: No detectado"

        color = (0, 100, 255)

    cv2.putText(
        imagen,
        texto,
        (15, altura),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.50,
        color,
        2
    )


# ==========================================
# 7. CAPTURA DE MOVIMIENTO
# ==========================================

try:

    while camara.isOpened():

        correcto, imagen = camara.read()

        if not correcto:
            break

        tiempo_actual = time.monotonic()

        diferencia = tiempo_actual - tiempo_anterior

        if diferencia > 0:

            fps_actual = 1.0 / diferencia

            fps = (
                0.9 * fps
                + 0.1 * fps_actual
            )

        tiempo_anterior = tiempo_actual

        rgb = cv2.cvtColor(
            imagen,
            cv2.COLOR_BGR2RGB
        )

        resultado = pose.process(rgb)

        if resultado.pose_world_landmarks:

            frame_id += 1

            tiempo = time.monotonic()

            landmarks = {}

            puntos = (
                resultado.pose_world_landmarks.landmark
            )

            # ==================================
            # 8. FILTRAR LOS 33 LANDMARKS
            # ==================================

            for i, punto in enumerate(puntos):

                landmarks[str(i)] = {

                    "name": mp_pose.PoseLandmark(i).name,

                    "x": filtros[i]["x"].filtrar(
                        punto.x, tiempo
                    ),

                    "y": filtros[i]["y"].filtrar(
                        punto.y, tiempo
                    ),

                    "z": filtros[i]["z"].filtrar(
                        punto.z, tiempo
                    ),

                    "visibility": punto.visibility
                }

            # ==================================
            # 9. CALCULAR OCHO ANGULOS
            # ==================================

            rotaciones = calcular_rotaciones(
                landmarks
            )

            rotaciones = aplicar_limites(
                rotaciones
            )

            # ==================================
            # 10. CALCULAR CUATERNIONES
            # ==================================

            cuaterniones = calcular_cuaterniones(
                landmarks
            )

            datos_articulares = {

                **rotaciones,
                **cuaterniones
            }

            timestamp_ms = int(
                time.time() * 1000
            )

            # ==================================
            # 11. ENVIAR DATOS A BLENDER
            # ==================================

            paquete = {

                "timestamp_ms": timestamp_ms,

                "frame_id": frame_id,

                "landmarks": landmarks,

                "joint_rotations": datos_articulares
            }

            mensaje = json.dumps(paquete)

            sock.sendto(
                mensaje.encode("utf-8"),
                (IP, PUERTO)
            )

            # ==================================
            # 12. EXPORTACION ROS 2
            # ==================================

            if (
                tiempo - ultima_exportacion
                >= INTERVALO_EXPORTACION
            ):

                ultima_exportacion = tiempo

                # Basta con detectar una articulacion

                if any(
                    angulo is not None
                    for angulo in rotaciones.values()
                ):

                    try:

                        generado = exportar_joint_states(
                            rotaciones,
                            timestamp_ms
                        )

                        if generado:

                            exportaciones += 1

                    except OSError as error:

                        print(
                            "Error de exportacion:",
                            error
                        )

            # Reportar una vez por segundo
            # para no saturar la terminal

            if tiempo - ultimo_reporte >= 1.0:

                ultimo_reporte = tiempo

                print(
                    f"UDP: {frame_id} | "
                    f"ROS 2: {exportaciones} | "
                    f"FPS: {fps:.1f}"
                )

            # ==================================
            # 13. DIBUJAR ESQUELETO
            # ==================================

            if resultado.pose_landmarks:

                mp_drawing.draw_landmarks(
                    imagen,
                    resultado.pose_landmarks,
                    mp_pose.POSE_CONNECTIONS
                )

            # ==================================
            # 14. INDICADORES VISUALES
            # ==================================

            cv2.putText(
                imagen,
                f"UDP enviado: {frame_id}",
                (15, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 0),
                2
            )

            mostrar_angulo(
                imagen,
                "Hombro izquierdo",
                rotaciones["left_shoulder_angle_rad"],
                60
            )

            mostrar_angulo(
                imagen,
                "Hombro derecho",
                rotaciones["right_shoulder_angle_rad"],
                85
            )

            mostrar_angulo(
                imagen,
                "Codo izquierdo",
                rotaciones["left_elbow_angle_rad"],
                110
            )

            mostrar_angulo(
                imagen,
                "Codo derecho",
                rotaciones["right_elbow_angle_rad"],
                135
            )

            mostrar_angulo(
                imagen,
                "Cadera izquierda",
                rotaciones["left_hip_angle_rad"],
                160
            )

            mostrar_angulo(
                imagen,
                "Cadera derecha",
                rotaciones["right_hip_angle_rad"],
                185
            )

            mostrar_angulo(
                imagen,
                "Rodilla izquierda",
                rotaciones["left_knee_angle_rad"],
                210
            )

            mostrar_angulo(
                imagen,
                "Rodilla derecha",
                rotaciones["right_knee_angle_rad"],
                235
            )

            cantidad_cuaterniones = sum(
                q is not None
                for q in cuaterniones.values()
            )

            articulaciones_detectadas = sum(
                angulo is not None
                for angulo in rotaciones.values()
            )

            cv2.putText(
                imagen,
                f"ROS 2 exportaciones: {exportaciones}",
                (15, 270),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (255, 255, 0),
                2
            )

            cv2.putText(
                imagen,
                f"Articulaciones: {articulaciones_detectadas}/8",
                (15, 295),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (255, 255, 0),
                2
            )

            cv2.putText(
                imagen,
                f"Cuaterniones: {cantidad_cuaterniones}/4",
                (15, 320),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (255, 255, 0),
                2
            )

        else:

            cv2.putText(
                imagen,
                "Persona no detectada",
                (15, 60),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 0, 255),
                2
            )

        cv2.putText(
            imagen,
            f"FPS: {fps:.1f}",
            (15, 455),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65,
            (0, 255, 0),
            2
        )

        cv2.imshow(
            "Mocap Productor UDP",
            imagen
        )

        if cv2.waitKey(1) & 0xFF == 27:
            break


# ==========================================
# 15. LIBERAR RECURSOS
# ==========================================

finally:

    camara.release()
    pose.close()
    sock.close()
    cv2.destroyAllWindows()

    print("=" * 50)
    print("PRODUCTOR FINALIZADO")
    print("Paquetes UDP enviados:", frame_id)
    print("Exportaciones ROS 2:", exportaciones)
    print("=" * 50)
