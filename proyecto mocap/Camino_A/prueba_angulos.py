import numpy as np
import math

from calculos_cinematicos import calcular_angulo

v1 = np.array([1, 0, 0])

vectores = [
    np.array([1, 0, 0]),
    np.array([1, 1, 0]),
    np.array([0, 1, 0]),
    np.array([-1, 0, 0])
]

for v2 in vectores:

    angulo = calcular_angulo(v1, v2)

    print(
        "Radianes:", round(angulo, 4),
        "| Grados:", round(math.degrees(angulo), 2)
    )