
import math

# Limites articulares referenciales en grados

LIMITES = {

    "left_shoulder_angle_rad": (0, 180),
    "right_shoulder_angle_rad": (0, 180),

    "left_elbow_angle_rad": (0, 150),
    "right_elbow_angle_rad": (0, 150),

    "left_hip_angle_rad": (0, 120),
    "right_hip_angle_rad": (0, 120),

    "left_knee_angle_rad": (0, 135),
    "right_knee_angle_rad": (0, 135)
}


def limitar_angulo(nombre, angulo):

    if angulo is None:
        return None

    if not math.isfinite(angulo):
        return None

    if nombre not in LIMITES:
        return angulo

    minimo, maximo = LIMITES[nombre]

    minimo = math.radians(minimo)
    maximo = math.radians(maximo)

    return max(
        minimo,
        min(maximo, angulo)
    )


def aplicar_limites(rotaciones):

    resultado = {}

    for nombre, angulo in rotaciones.items():

        resultado[nombre] = limitar_angulo(
            nombre,
            angulo
        )

    return resultado
