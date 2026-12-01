
import json
import math
import os
from pathlib import Path

# Ruta del archivo JSON
RUTA = Path(__file__).parent / "ros2_joint_states_sample.json"

# Limites articulares en grados
LIMITES = {
    "left_shoulder_joint": 180,
    "right_shoulder_joint": 180,
    "left_elbow_joint": 150,
    "right_elbow_joint": 150,
    "left_hip_joint": 120,
    "right_hip_joint": 120,
    "left_knee_joint": 135,
    "right_knee_joint": 135
}

# Conservar la ultima posicion detectada
ULTIMAS_POSICIONES = {
    nombre: 0.0 for nombre in LIMITES
}


def exportar_joint_states(rotaciones, timestamp_ms):

    detectadas = 0

    for nombre, angulo in rotaciones.items():

        if not nombre.endswith("_angle_rad"):
            continue

        if angulo is None:
            continue

        articulacion = nombre.replace(
            "_angle_rad", "_joint"
        )

        if articulacion not in LIMITES:
            continue

        valor = float(angulo)

        if not math.isfinite(valor):
            continue

        limite = math.radians(
            LIMITES[articulacion]
        )

        valor = max(0.0, min(valor, limite))

        ULTIMAS_POSICIONES[articulacion] = valor

        detectadas += 1

    if detectadas == 0:
        return False

    timestamp_ms = int(timestamp_ms)

    mensaje = {
        "header": {
            "stamp": {
                "sec": timestamp_ms // 1000,
                "nanosec": (
                    timestamp_ms % 1000
                ) * 1000000
            },
            "frame_id": ""
        },

        "name": list(ULTIMAS_POSICIONES.keys()),

        "position": list(
            ULTIMAS_POSICIONES.values()
        ),

        "velocity": [],
        "effort": []
    }

    # Escritura temporal para evitar que ROS 2
    # lea un archivo JSON incompleto
    temporal = RUTA.with_suffix(".tmp")

    try:

        with open(
            temporal,
            "w",
            encoding="utf-8"
        ) as archivo:

            json.dump(mensaje, archivo)

        os.replace(temporal, RUTA)

        return True

    except OSError:
        return False
