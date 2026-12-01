import socket
import json

IP = "127.0.0.1"
PUERTO = 5005

sock = socket.socket(
    socket.AF_INET,
    socket.SOCK_DGRAM
)

sock.bind((IP, PUERTO))

print("Esperando datos UDP...")

try:

    while True:

        datos, direccion = sock.recvfrom(65535)

        paquete = json.loads(
            datos.decode("utf-8")
        )

        print(
            "Frame:", paquete["frame_id"],
            "| Landmarks:", len(paquete["landmarks"])
        )

except KeyboardInterrupt:

    print("Receptor detenido")

finally:

    sock.close()
