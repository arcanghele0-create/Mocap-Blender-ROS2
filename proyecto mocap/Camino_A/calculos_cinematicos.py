
import numpy as np
import math

VISIBILIDAD_MINIMA = 0.6
EPSILON = 0.000001


# ==========================================
# 1. CONVERSION DE COORDENADAS
# ==========================================

def mediapipe_a_blender(vector):

    x, y, z = vector

    return np.array([
        x,
        z,
        -y
    ])


def blender_a_ros(vector):

    x, y, z = vector

    return np.array([
        -y,
        x,
        z
    ])


def mediapipe_a_ros(vector):

    return blender_a_ros(
        mediapipe_a_blender(vector)
    )


# ==========================================
# 2. OPERACIONES VECTORIALES
# ==========================================

def obtener_vector(puntos, inicio, final):

    a = puntos[str(inicio)]
    b = puntos[str(final)]

    return np.array([
        b["x"] - a["x"],
        b["y"] - a["y"],
        b["z"] - a["z"]
    ])


def obtener_punto(puntos, indice):

    punto = puntos.get(str(indice))

    if punto is None:
        return None

    if punto["visibility"] < VISIBILIDAD_MINIMA:
        return None

    vector = np.array([
        punto["x"],
        punto["y"],
        punto["z"]
    ], dtype=float)

    if not np.all(np.isfinite(vector)):
        return None

    return vector


def normalizar(vector):

    norma = np.linalg.norm(vector)

    if not np.isfinite(norma):
        return None

    if norma < EPSILON:
        return None

    return vector / norma


# ==========================================
# 3. CALCULO DE ANGULOS ARTICULARES
# ==========================================

def calcular_angulo(v1, v2):

    norma1 = np.linalg.norm(v1)
    norma2 = np.linalg.norm(v2)

    if norma1 < EPSILON or norma2 < EPSILON:
        return None

    producto = np.dot(v1, v2)

    coseno = producto / (norma1 * norma2)

    if not np.isfinite(coseno):
        return None

    coseno = np.clip(
        coseno,
        -1.0,
        1.0
    )

    angulo = math.acos(coseno)

    return float(angulo)


def calcular_articulacion(puntos, a, b, c):

    punto_a = obtener_punto(puntos, a)
    punto_b = obtener_punto(puntos, b)
    punto_c = obtener_punto(puntos, c)

    if any(p is None for p in (
        punto_a,
        punto_b,
        punto_c
    )):
        return None

    v1 = punto_b - punto_a
    v2 = punto_c - punto_b

    return calcular_angulo(v1, v2)


# ==========================================
# 4. CALCULO DE CUATERNIONES
# ==========================================

def calcular_cuaternion(v1, v2):

    v1 = normalizar(v1)
    v2 = normalizar(v2)

    if v1 is None or v2 is None:
        return None

    coseno = np.clip(
        np.dot(v1, v2),
        -1.0,
        1.0
    )

    theta = math.acos(coseno)

    eje = np.cross(v1, v2)

    norma_eje = np.linalg.norm(eje)

    if norma_eje < EPSILON:

        # Vectores en la misma direccion

        if coseno > 0:

            return [
                1.0,
                0.0,
                0.0,
                0.0
            ]

        # Vectores en direcciones opuestas

        referencia = np.eye(3)[
            np.argmin(np.abs(v1))
        ]

        eje = np.cross(
            v1,
            referencia
        )

        eje = normalizar(eje)

        if eje is None:
            return None

    else:

        eje = eje / norma_eje

    seno = math.sin(theta / 2.0)

    w = math.cos(theta / 2.0)

    x = eje[0] * seno
    y = eje[1] * seno
    z = eje[2] * seno

    # Formato matematico W, X, Y, Z

    return [
        float(w),
        float(x),
        float(y),
        float(z)
    ]


# ==========================================
# 5. CUATERNIONES DE HOMBROS Y CADERAS
# ==========================================

def calcular_cuaternion_articular(
    puntos,
    inicio,
    final
):

    hombro_i = obtener_punto(puntos, 11)
    hombro_d = obtener_punto(puntos, 12)

    cadera_i = obtener_punto(puntos, 23)
    cadera_d = obtener_punto(puntos, 24)

    a = obtener_punto(puntos, inicio)
    b = obtener_punto(puntos, final)

    if any(p is None for p in (
        hombro_i,
        hombro_d,
        cadera_i,
        cadera_d,
        a,
        b
    )):
        return None

    centro_hombros = (
        hombro_i + hombro_d
    ) / 2.0

    centro_caderas = (
        cadera_i + cadera_d
    ) / 2.0

    referencia = (
        centro_caderas - centro_hombros
    )

    direccion = b - a

    referencia_ros = mediapipe_a_ros(
        referencia
    )

    direccion_ros = mediapipe_a_ros(
        direccion
    )

    return calcular_cuaternion(
        referencia_ros,
        direccion_ros
    )


# ==========================================
# 6. ANGULOS DE HOMBROS Y CADERAS
# ==========================================

def calcular_inclinacion(puntos, inicio, final):

    # Determinar automaticamente el lado

    if inicio in (11, 23):

        indice_hombro = 11
        indice_cadera = 23

    elif inicio in (12, 24):

        indice_hombro = 12
        indice_cadera = 24

    else:

        return None

    hombro = obtener_punto(
        puntos,
        indice_hombro
    )

    cadera = obtener_punto(
        puntos,
        indice_cadera
    )

    a = obtener_punto(
        puntos,
        inicio
    )

    b = obtener_punto(
        puntos,
        final
    )

    if any(p is None for p in (
        hombro,
        cadera,
        a,
        b
    )):
        return None

    # Direccion del torso hacia abajo

    referencia = cadera - hombro

    # Direccion actual de la extremidad

    direccion = b - a

    return calcular_angulo(
        referencia,
        direccion
    )


# ==========================================
# 7. ANGULOS DE LAS OCHO ARTICULACIONES
# ==========================================

def calcular_rotaciones(puntos):

    return {

        # HOMBROS

        "left_shoulder_angle_rad":
            calcular_inclinacion(
                puntos, 11, 13
            ),

        "right_shoulder_angle_rad":
            calcular_inclinacion(
                puntos, 12, 14
            ),

        # CODOS

        "left_elbow_angle_rad":
            calcular_articulacion(
                puntos, 11, 13, 15
            ),

        "right_elbow_angle_rad":
            calcular_articulacion(
                puntos, 12, 14, 16
            ),

        # CADERAS

        "left_hip_angle_rad":
            calcular_inclinacion(
                puntos, 23, 25
            ),

        "right_hip_angle_rad":
            calcular_inclinacion(
                puntos, 24, 26
            ),

        # RODILLAS

        "left_knee_angle_rad":
            calcular_articulacion(
                puntos, 23, 25, 27
            ),

        "right_knee_angle_rad":
            calcular_articulacion(
                puntos, 24, 26, 28
            )
    }


# ==========================================
# 8. ROTACIONES MEDIANTE CUATERNIONES
# ==========================================

def calcular_cuaterniones(puntos):

    return {

        "left_shoulder_quaternion":
            calcular_cuaternion_articular(
                puntos, 11, 13
            ),

        "right_shoulder_quaternion":
            calcular_cuaternion_articular(
                puntos, 12, 14
            ),

        "left_hip_quaternion":
            calcular_cuaternion_articular(
                puntos, 23, 25
            ),

        "right_hip_quaternion":
            calcular_cuaternion_articular(
                puntos, 24, 26
            )
    }
