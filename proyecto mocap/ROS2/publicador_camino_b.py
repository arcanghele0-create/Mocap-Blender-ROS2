
import csv
import math
import time

from pathlib import Path

import rclpy

from rclpy.node import Node
from sensor_msgs.msg import JointState


# ==========================================
# 1. CONFIGURACION
# ==========================================

RUTA_CSV = (
    Path(__file__).resolve().parent.parent
    / "Camino_B"
    / "joint_telemetry_ros.csv"
)

REPETIR = True

VELOCIDAD = 1.0


# ==========================================
# 2. ARTICULACIONES Y LIMITES
# ==========================================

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


# ==========================================
# 3. CARGAR ARCHIVO CSV
# ==========================================


def cargar_movimientos():

    fotogramas = {}

    FPS = 30.0

    with open(
        RUTA_CSV,
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as archivo:

        lector = csv.DictReader(
            archivo,
            delimiter=";"
        )

        for fila in lector:

            frame = int(fila["frame"])

            # Reconstruir tiempo del fotograma
            timestamp = (frame - 1) * 1000.0 / FPS

            nombre = fila["joint_name"].strip()

            if not nombre.endswith("_joint"):
                nombre += "_joint"

            if nombre not in LIMITES:
                continue

            # Usar grados para evitar los errores
            # de formato en position_rad
            grados = float(
                fila["position_deg"].replace(",", ".")
            )

            posicion = math.radians(grados)

            if not math.isfinite(posicion):
                continue

            # Aplicar limites articulares
            limite = math.radians(LIMITES[nombre])

            posicion = max(
                0.0,
                min(posicion, limite)
            )

            if frame not in fotogramas:

                fotogramas[frame] = {
                    "frame": frame,
                    "timestamp_ms": timestamp,
                    "posiciones": {}
                }

            fotogramas[frame]["posiciones"][
                nombre
            ] = posicion

    movimientos = sorted(
        fotogramas.values(),
        key=lambda dato: dato["timestamp_ms"]
    )

    if not movimientos:

        raise ValueError(
            "El CSV no contiene movimientos validos"
        )

    tiempo_inicial = movimientos[0]["timestamp_ms"]

    for movimiento in movimientos:

        movimiento["timestamp_ms"] -= tiempo_inicial

    print("CSV cargado correctamente")
    print("Fotogramas:", len(movimientos))

    return movimientos



# ==========================================
# 4. NODO PUBLICADOR ROS 2
# ==========================================

class PublicadorCaminoB(Node):

    def __init__(self):

        super().__init__(
            "publicador_camino_b"
        )

        self.publicador = (
            self.create_publisher(
                JointState,
                "/joint_states",
                10
            )
        )

        self.movimientos = cargar_movimientos()

        self.indice = 0

        self.tiempo_inicio = time.monotonic()

        self.posiciones = {
            nombre: 0.0
            for nombre in LIMITES
        }

        self.timer = self.create_timer(
            0.01,
            self.publicar
        )

        duracion = (
            self.movimientos[-1]["timestamp_ms"]
            / 1000.0
        )

        print("=" * 50)
        print("PUBLICADOR CAMINO B INICIADO")
        print("Origen: Rokoko + Blender")
        print("Archivo:", RUTA_CSV)
        print("Fotogramas:", len(self.movimientos))
        print("Duracion:", round(duracion, 2), "segundos")
        print("Articulaciones:", len(LIMITES))
        print("Repeticion:", REPETIR)
        print("=" * 50)


    # ======================================
    # 5. REPRODUCIR MOVIMIENTOS
    # ======================================

    def publicar(self):

        tiempo_actual = (
            time.monotonic()
            - self.tiempo_inicio
        ) * 1000.0 * VELOCIDAD

        actualizado = False

        while self.indice < len(
            self.movimientos
        ):

            movimiento = self.movimientos[
                self.indice
            ]

            if tiempo_actual < movimiento[
                "timestamp_ms"
            ]:

                break

            self.posiciones.update(
                movimiento["posiciones"]
            )

            self.indice += 1

            actualizado = True

        if actualizado:

            mensaje = JointState()

            mensaje.header.stamp = (
                self.get_clock().now().to_msg()
            )

            mensaje.name = list(
                LIMITES.keys()
            )

            mensaje.position = [
                self.posiciones[nombre]
                for nombre in mensaje.name
            ]

            self.publicador.publish(
                mensaje
            )

            if self.indice % 30 == 0:

                print(
                    f"Fotograma: {self.indice}/"
                    f"{len(self.movimientos)}"
                )

        if self.indice >= len(
            self.movimientos
        ):

            if REPETIR:

                print(
                    "Reiniciando animacion..."
                )

                self.indice = 0

                self.tiempo_inicio = (
                    time.monotonic()
                )

                self.posiciones = {
                    nombre: 0.0
                    for nombre in LIMITES
                }

            else:

                print("Animacion finalizada")

                self.timer.cancel()


# ==========================================
# 6. EJECUCION PRINCIPAL
# ==========================================

def main():

    rclpy.init()

    nodo = None

    try:

        nodo = PublicadorCaminoB()

        rclpy.spin(nodo)

    except KeyboardInterrupt:

        print("\nPublicador detenido")

    finally:

        if nodo is not None:
            nodo.destroy_node()

        if rclpy.ok():
            rclpy.shutdown()


if __name__ == "__main__":

    main()
