
import bpy
import socket
import json
import math
import time

from mathutils import Vector


# ==========================================
# 1. CONFIGURACION
# ==========================================

IP = "127.0.0.1"
PUERTO = 5005

VISIBILIDAD_MINIMA = 0.6

NOMBRE_RIG = "Rig_Humanoide"

FPS_RECEPTOR = 30


# ==========================================
# 2. MAPEO DE HUESOS
# ==========================================

MAPEO = {

    "upper_arm.L": (11, 13),
    "forearm.L": (13, 15),

    "upper_arm.R": (12, 14),
    "forearm.R": (14, 16),

    "thigh.L": (23, 25),
    "shin.L": (25, 27),

    "thigh.R": (24, 26),
    "shin.R": (26, 28),

    "hand.L": (15, 19),
    "hand.R": (16, 20)

    # Pies desactivados para evitar torsiones
    # "foot.L": (27, 31),
    # "foot.R": (28, 32)
}


# ==========================================
# 3. CONVERSION DE COORDENADAS
# ==========================================

def convertir_punto(punto):

    return Vector((
        punto["x"],
        punto["z"],
        -punto["y"]
    ))


# ==========================================
# 4. OBTENER PUNTOS VISIBLES
# ==========================================

def obtener_punto(puntos, indice):

    punto = puntos.get(str(indice))

    if punto is None:
        return None

    if punto["visibility"] < VISIBILIDAD_MINIMA:
        return None

    vector = convertir_punto(punto)

    if not all(math.isfinite(v) for v in vector):
        return None

    return vector


# ==========================================
# 5. ROTACION DE HUESOS
# ==========================================

def rotar_hueso(rig, nombre, direccion):

    hueso = rig.pose.bones.get(nombre)

    if hueso is None:
        return

    if direccion.length < 0.000001:
        return

    reposo = (
        hueso.bone.matrix_local.to_quaternion()
    )

    if hueso.parent:

        padre_actual = (
            hueso.parent.matrix.to_quaternion()
        )

        padre_reposo = (
            hueso.parent.bone.matrix_local.to_quaternion()
        )

        base = padre_actual @ (
            padre_reposo.inverted() @ reposo
        )

    else:

        base = reposo

    direccion_local = (
        base.inverted() @ direccion.normalized()
    )

    rotacion = Vector(
        (0, 1, 0)
    ).rotation_difference(direccion_local)

    hueso.rotation_mode = "QUATERNION"

    hueso.rotation_quaternion = rotacion

    bpy.context.view_layer.update()


# ==========================================
# 6. MOVIMIENTO DEL TORSO
# ==========================================

def mover_torso(rig, puntos):

    hombro_i = obtener_punto(puntos, 11)
    hombro_d = obtener_punto(puntos, 12)

    cadera_i = obtener_punto(puntos, 23)
    cadera_d = obtener_punto(puntos, 24)

    if any(p is None for p in (
        hombro_i,
        hombro_d,
        cadera_i,
        cadera_d
    )):
        return

    centro_hombros = (
        hombro_i + hombro_d
    ) / 2.0

    centro_caderas = (
        cadera_i + cadera_d
    ) / 2.0

    direccion = (
        centro_hombros - centro_caderas
    )

    rotar_hueso(
        rig,
        "spine",
        direccion
    )

    rotar_hueso(
        rig,
        "chest",
        direccion
    )


# ==========================================
# 7. MOVIMIENTO DE CABEZA Y CUELLO
# ==========================================

def mover_cabeza(rig, puntos):

    oreja_i = obtener_punto(puntos, 7)
    oreja_d = obtener_punto(puntos, 8)

    hombro_i = obtener_punto(puntos, 11)
    hombro_d = obtener_punto(puntos, 12)

    nariz = obtener_punto(puntos, 0)

    if any(p is None for p in (
        oreja_i,
        oreja_d,
        hombro_i,
        hombro_d,
        nariz
    )):
        return

    centro_cabeza = (
        oreja_i + oreja_d
    ) / 2.0

    centro_hombros = (
        hombro_i + hombro_d
    ) / 2.0

    direccion_cuello = (
        centro_cabeza - centro_hombros
    )

    rotar_hueso(
        rig,
        "neck",
        direccion_cuello
    )

    lateral = oreja_i - oreja_d

    frente = nariz - centro_cabeza

    if lateral.length < 0.000001:
        return

    if frente.length < 0.000001:
        return

    arriba = lateral.cross(frente)

    if arriba.length < 0.000001:
        return

    if arriba.dot(direccion_cuello) < 0:

        arriba = -arriba

    rotar_hueso(
        rig,
        "head",
        arriba
    )


# ==========================================
# 8. RESTAURAR POSICION ORIGINAL
# ==========================================

def restaurar_pose(rig):

    for hueso in rig.pose.bones:

        hueso.matrix_basis.identity()

    rig.data.pose_position = "POSE"

    bpy.context.view_layer.update()


# ==========================================
# 9. OPERADOR MODAL UDP
# ==========================================

class MocapModal(bpy.types.Operator):

    bl_idname = "wm.mocap_modal"

    bl_label = "Captura de movimiento UDP"

    def execute(self, context):

        self.rig = bpy.data.objects.get(
            NOMBRE_RIG
        )

        if self.rig is None:

            self.report(
                {"ERROR"},
                "No se encontro Rig_Humanoide"
            )

            return {"CANCELLED"}

        self.sock = socket.socket(
            socket.AF_INET,
            socket.SOCK_DGRAM
        )

        try:

            self.sock.bind((IP, PUERTO))

        except OSError as error:

            self.sock.close()

            self.report(
                {"ERROR"},
                f"Error UDP: {error}"
            )

            return {"CANCELLED"}

        self.sock.setblocking(False)

        self.ultimo_frame = -1

        self.paquetes_recibidos = 0

        self.ultimo_reporte = time.monotonic()

        # Restaurar el personaje al iniciar

        restaurar_pose(self.rig)

        self.timer = (
            context.window_manager.event_timer_add(
                1.0 / FPS_RECEPTOR,
                window=context.window
            )
        )

        context.window_manager.modal_handler_add(
            self
        )

        print("=" * 50)
        print("RECEPTOR BLENDER INICIADO")
        print("Rig:", NOMBRE_RIG)
        print("Puerto UDP:", PUERTO)
        print("Esperando movimientos...")
        print("=" * 50)

        self.report(
            {"INFO"},
            "Mocap UDP iniciado"
        )

        return {"RUNNING_MODAL"}


    # ======================================
    # 10. RECEPCION DE PAQUETES
    # ======================================

    def modal(self, context, event):

        if event.type == "ESC":

            self.cancel(context)

            return {"CANCELLED"}

        if event.type != "TIMER":

            return {"PASS_THROUGH"}


        paquete = None

        # Leer los paquetes disponibles
        # y conservar el ultimo recibido

        for _ in range(128):

            try:

                datos, _ = self.sock.recvfrom(
                    65535
                )

            except BlockingIOError:

                break

            except OSError:

                self.cancel(context)

                return {"CANCELLED"}

            try:

                candidato = json.loads(
                    datos.decode("utf-8")
                )

                if "landmarks" not in candidato:
                    continue

                if "frame_id" not in candidato:
                    continue

                # No bloquear paquetes cuando
                # el productor reinicia su contador

                paquete = candidato

                self.paquetes_recibidos += 1

            except (
                ValueError,
                KeyError,
                TypeError
            ):

                continue

        if paquete is None:

            return {"PASS_THROUGH"}

        self.ultimo_frame = paquete["frame_id"]

        puntos = paquete["landmarks"]

        # ==================================
        # 11. ACTUALIZAR TORSO Y CABEZA
        # ==================================

        mover_torso(
            self.rig,
            puntos
        )

        mover_cabeza(
            self.rig,
            puntos
        )

        # ==================================
        # 12. ACTUALIZAR EXTREMIDADES
        # ==================================

        huesos_actualizados = 0

        for nombre, indices in MAPEO.items():

            inicio = obtener_punto(
                puntos,
                indices[0]
            )

            final = obtener_punto(
                puntos,
                indices[1]
            )

            if inicio is None or final is None:
                continue

            direccion = final - inicio

            if direccion.length < 0.000001:
                continue

            rotar_hueso(
                self.rig,
                nombre,
                direccion
            )

            huesos_actualizados += 1

        context.view_layer.update()

        # Actualizar las vistas 3D

        for ventana in context.window_manager.windows:

            for area in ventana.screen.areas:

                if area.type == "VIEW_3D":

                    area.tag_redraw()

        # ==================================
        # 13. DIAGNOSTICO
        # ==================================

        ahora = time.monotonic()

        if ahora - self.ultimo_reporte >= 1.0:

            self.ultimo_reporte = ahora

            print(
                f"UDP recibidos: {self.paquetes_recibidos} | "
                f"Frame: {self.ultimo_frame} | "
                f"Extremidades actualizadas: {huesos_actualizados}"
            )

        return {"PASS_THROUGH"}


    # ======================================
    # 14. DETENER CAPTURA
    # ======================================

    def cancel(self, context):

        if getattr(self, "timer", None) is not None:

            context.window_manager.event_timer_remove(
                self.timer
            )

            self.timer = None

        if getattr(self, "sock", None) is not None:

            self.sock.close()

            self.sock = None

        print("=" * 50)
        print("RECEPTOR BLENDER DETENIDO")
        print("Paquetes recibidos:", self.paquetes_recibidos)
        print("=" * 50)

        self.report(
            {"INFO"},
            "Mocap detenido"
        )


# ==========================================
# 15. REGISTRAR OPERADOR
# ==========================================

clase_anterior = getattr(
    bpy.types,
    "MocapModal",
    None
)

if clase_anterior is not None:

    bpy.utils.unregister_class(
        clase_anterior
    )

bpy.utils.register_class(MocapModal)

bpy.ops.wm.mocap_modal()
