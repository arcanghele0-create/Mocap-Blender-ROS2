
import json
import math
from pathlib import Path

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState


RUTA_JSON = (
    Path(__file__).resolve().parent.parent
    / "Camino_A"
    / "ros2_joint_states_sample.json"
)


ARTICULACIONES = {

    "left_shoulder_joint": 180,
    "right_shoulder_joint": 180,

    "left_elbow_joint": 150,
    "right_elbow_joint": 150,

    "left_hip_joint": 120,
    "right_hip_joint": 120,

    "left_knee_joint": 135,
    "right_knee_joint": 135
}


class PublicadorCaminoA(Node):

    def __init__(self):

        super().__init__("publicador_camino_a")

        self.publicador = self.create_publisher(
            JointState,
            "/joint_states",
            10
        )

        # Frecuencia de publicacion: 20 Hz

        self.timer = self.create_timer(
            0.05,
            self.publicar
        )

        self.ultimo_archivo = None

        self.posiciones = {
            nombre: 0.0
            for nombre in ARTICULACIONES
        }

        self.objetivos = self.posiciones.copy()

        self.datos_recibidos = False

        self.contador = 0

        self.get_logger().info(
            "PUBLICADOR CAMINO A INICIADO"
        )

        self.get_logger().info(
            "Frecuencia: 20 Hz"
        )

        self.get_logger().info(
            f"Leyendo: {RUTA_JSON}"
        )


    def publicar(self):

        # Leer nuevos movimientos

        try:

            modificacion = RUTA_JSON.stat().st_mtime_ns

            if modificacion != self.ultimo_archivo:

                with open(
                    RUTA_JSON,
                    "r",
                    encoding="utf-8"
                ) as archivo:

                    datos = json.load(archivo)

                nombres = datos["name"]
                posiciones = datos["position"]

                if len(nombres) != len(posiciones):
                    return

                valores = dict(
                    zip(nombres, posiciones)
                )

                for nombre, limite in ARTICULACIONES.items():

                    if nombre not in valores:
                        continue

                    valor = float(valores[nombre])

                    if not math.isfinite(valor):
                        continue

                    valor = max(
                        0.0,
                        min(
                            valor,
                            math.radians(limite)
                        )
                    )

                    self.objetivos[nombre] = valor

                self.ultimo_archivo = modificacion

                self.datos_recibidos = True

                self.contador += 1

                if self.contador % 20 == 0:

                    self.get_logger().info(
                        f"Actualizaciones: {self.contador}"
                    )

        except (
            OSError,
            ValueError,
            KeyError,
            TypeError
        ):

            pass

        if not self.datos_recibidos:
            return

        # Suavizar las transiciones articulares

        FACTOR = 0.8

        for nombre in ARTICULACIONES:

            actual = self.posiciones[nombre]
            objetivo = self.objetivos[nombre]

            self.posiciones[nombre] = (
                actual
                + FACTOR * (objetivo - actual)
            )

        # Crear mensaje JointState

        mensaje = JointState()

        mensaje.header.stamp = (
            self.get_clock().now().to_msg()
        )

        mensaje.name = list(
            ARTICULACIONES.keys()
        )

        mensaje.position = [
            self.posiciones[nombre]
            for nombre in mensaje.name
        ]

        self.publicador.publish(mensaje)


def main():

    rclpy.init()

    nodo = PublicadorCaminoA()

    try:

        rclpy.spin(nodo)

    except KeyboardInterrupt:

        pass

    finally:

        nodo.destroy_node()

        if rclpy.ok():
            rclpy.shutdown()


if __name__ == "__main__":

    main()
