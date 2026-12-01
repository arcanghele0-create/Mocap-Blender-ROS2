import numpy as np

from calculos_cinematicos import (
    calcular_cuaternion,
    mediapipe_a_blender,
    mediapipe_a_ros
)

v1 = np.array([1, 0, 0])

vectores = [
    np.array([1, 0, 0]),
    np.array([1, 1, 0]),
    np.array([0, 1, 0]),
    np.array([-1, 0, 0])
]

angulos = [0, 45, 90, 180]

print("PRUEBA DE CUATERNIONES")
print("-----------------------")

for angulo, v2 in zip(angulos, vectores):

    q = calcular_cuaternion(v1, v2)

    print(
        f"Angulo {angulo} grados:",
        np.round(q, 4)
    )

    print(
        "Norma:",
        round(np.linalg.norm(q), 4)
    )


print("\nPRUEBA DE COORDENADAS")
print("-----------------------")

vector = np.array([1, 2, 3])

print("MediaPipe:", vector)

print(
    "Blender:",
    mediapipe_a_blender(vector)
)

print(
    "ROS REP 103:",
    mediapipe_a_ros(vector)
)
