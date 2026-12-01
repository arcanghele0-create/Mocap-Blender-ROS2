import math

from limites_articulares import aplicar_limites

rotaciones = {

    "left_elbow_angle_rad": math.radians(170),

    "right_elbow_angle_rad": math.radians(90),

    "left_knee_angle_rad": math.radians(160),

    "right_knee_angle_rad": math.radians(-10)
}

limitadas = aplicar_limites(rotaciones)

print("PRUEBA DE LIMITES ARTICULARES")
print("-----------------------------")

for nombre in rotaciones:

    original = math.degrees(rotaciones[nombre])

    limitado = math.degrees(limitadas[nombre])

    print(nombre)

    print(f"  Original: {original:.1f} grados")
    print(f"  Limitado: {limitado:.1f} grados")

    print()
