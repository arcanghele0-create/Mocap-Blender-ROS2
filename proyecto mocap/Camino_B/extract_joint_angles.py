
import bpy
import csv
import math
import os

# ==========================================
# CONFIGURACION
# ==========================================

NOMBRE_RIG = "Rig_Humanoide"

RUTA_CSV = (
    r"D:\MODELOS\proyecto mocap"
    r"\Camino_B\joint_telemetry_ros.csv"
)

rig = bpy.data.objects[NOMBRE_RIG]
escena = bpy.context.scene

# ==========================================
# LIMITES ARTICULARES REFERENCIALES
# ==========================================

LIMITES = {
    "left_shoulder": 180,
    "right_shoulder": 180,
    "left_elbow": 150,
    "right_elbow": 150,
    "left_hip": 120,
    "right_hip": 120,
    "left_knee": 135,
    "right_knee": 135
}

# ==========================================
# OBTENER VECTOR ENTRE ARTICULACIONES
# ==========================================

def vector_entre(hueso_a, hueso_b):

    a = rig.pose.bones[hueso_a].head
    b = rig.pose.bones[hueso_b].head

    return b - a


# ==========================================
# CALCULAR ANGULO MEDIANTE PRODUCTO ESCALAR
# ==========================================

def calcular_angulo(v1, v2):

    if v1.length < 0.000001:
        raise ValueError("Vector de longitud cero")

    if v2.length < 0.000001:
        raise ValueError("Vector de longitud cero")

    coseno = v1.dot(v2) / (v1.length * v2.length)

    coseno = max(-1.0, min(1.0, coseno))

    return math.acos(coseno)


# ==========================================
# CALCULAR LAS 8 ARTICULACIONES
# ==========================================

def obtener_angulos():

    torso = vector_entre("hips", "neck")
    torso_abajo = -torso

    resultados = {}

    for lado, nombre in [("L", "left"), ("R", "right")]:

        brazo = vector_entre(
            "upper_arm." + lado,
            "forearm." + lado
        )

        antebrazo = vector_entre(
            "forearm." + lado,
            "hand." + lado
        )

        muslo = vector_entre(
            "thigh." + lado,
            "shin." + lado
        )

        pierna = vector_entre(
            "shin." + lado,
            "foot." + lado
        )

        resultados[nombre + "_shoulder"] = calcular_angulo(
            torso_abajo, brazo
        )

        resultados[nombre + "_elbow"] = calcular_angulo(
            brazo, antebrazo
        )

        resultados[nombre + "_hip"] = calcular_angulo(
            torso_abajo, muslo
        )

        resultados[nombre + "_knee"] = calcular_angulo(
            muslo, pierna
        )

    return resultados


# ==========================================
# CONFIGURACION DE FOTOGRAMAS
# ==========================================

inicio = escena.frame_start
fin = escena.frame_end

fps = escena.render.fps / escena.render.fps_base

frame_original = escena.frame_current

registros = 0
fuera_limites = 0

estadisticas = {
    nombre: {
        "min": float("inf"),
        "max": 0,
        "fuera": 0
    }
    for nombre in LIMITES
}

os.makedirs(
    os.path.dirname(RUTA_CSV),
    exist_ok=True
)

# ==========================================
# EXPORTAR TELEMETRIA CSV
# ==========================================

try:

    with open(
        RUTA_CSV,
        "w",
        newline="",
        encoding="utf-8"
    ) as archivo:

        escritor = csv.writer(archivo)

        escritor.writerow([
            "frame",
            "timestamp_ms",
            "joint_name",
            "position_rad",
            "position_deg",
            "limit_rad",
            "within_limits"
        ])

        for frame in range(inicio, fin + 1):

            escena.frame_set(frame)
            bpy.context.view_layer.update()

            timestamp = (
                (frame - inicio) / fps
            ) * 1000

            angulos = obtener_angulos()

            for nombre, angulo_rad in angulos.items():

                angulo_deg = math.degrees(angulo_rad)

                limite_deg = LIMITES[nombre]
                limite_rad = math.radians(limite_deg)

                valido = angulo_rad <= limite_rad

                estadisticas[nombre]["min"] = min(
                    estadisticas[nombre]["min"],
                    angulo_deg
                )

                estadisticas[nombre]["max"] = max(
                    estadisticas[nombre]["max"],
                    angulo_deg
                )

                if not valido:

                    fuera_limites += 1

                    estadisticas[nombre]["fuera"] += 1

                escritor.writerow([
                    frame,
                    round(timestamp, 3),
                    nombre,
                    round(angulo_rad, 6),
                    round(angulo_deg, 3),
                    round(limite_rad, 6),
                    valido
                ])

                registros += 1

finally:

    escena.frame_set(frame_original)
    bpy.context.view_layer.update()


# ==========================================
# MOSTRAR RESULTADOS
# ==========================================

print("=" * 60)
print("EXTRACCION DE TELEMETRIA COMPLETADA")
print("=" * 60)

print("Articulaciones:", len(LIMITES))
print("Frames analizados:", fin - inicio + 1)
print("FPS:", fps)
print("Registros generados:", registros)
print("Fuera de limites:", fuera_limites)

print("\nRESUMEN POR ARTICULACION")

for nombre, datos in estadisticas.items():

    print(
        f"{nombre}: "
        f"Min={datos['min']:.2f} grados | "
        f"Max={datos['max']:.2f} grados | "
        f"Fuera={datos['fuera']}"
    )

print("\nArchivo generado:")
print(RUTA_CSV)

print("=" * 60)
