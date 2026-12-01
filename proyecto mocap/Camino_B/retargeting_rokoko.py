
import bpy

# ==========================================
# CONFIGURACION
# ==========================================

FUENTE = "mixamorig:Reference"
DESTINO = "Rig_Humanoide"

fuente = bpy.data.objects[FUENTE]
destino = bpy.data.objects[DESTINO]

# ==========================================
# MAPEO DE LOS 17 HUESOS
# ==========================================

MAPEO = {
    "hips": "Hips",
    "spine": "Spine",
    "chest": "Spine2",
    "neck": "Neck",
    "head": "Head",

    "upper_arm.L": "LeftArm",
    "forearm.L": "LeftForeArm",
    "hand.L": "LeftHand",

    "upper_arm.R": "RightArm",
    "forearm.R": "RightForeArm",
    "hand.R": "RightHand",

    "thigh.L": "LeftUpLeg",
    "shin.L": "LeftLeg",
    "foot.L": "LeftFoot",

    "thigh.R": "RightUpLeg",
    "shin.R": "RightLeg",
    "foot.R": "RightFoot"
}

# ==========================================
# LIMPIAR RETARGETING ANTERIOR
# ==========================================

for hueso in destino.pose.bones:
    for restriccion in list(hueso.constraints):
        if restriccion.name.startswith("ROKOKO_"):
            hueso.constraints.remove(restriccion)

    hueso.matrix_basis.identity()

# ==========================================
# TRANSFERIR ROTACIONES
# ==========================================

contador = 0

for nombre_destino, nombre_fuente in MAPEO.items():

    nombre_fuente = "mixamorig:" + nombre_fuente

    hueso_destino = destino.pose.bones.get(
        nombre_destino
    )

    hueso_fuente = fuente.pose.bones.get(
        nombre_fuente
    )

    if hueso_destino is None or hueso_fuente is None:
        print("Hueso no encontrado:", nombre_destino)
        continue

    restriccion = hueso_destino.constraints.new(
        type='COPY_ROTATION'
    )

    restriccion.name = "ROKOKO_" + nombre_destino
    restriccion.target = fuente
    restriccion.subtarget = nombre_fuente

    restriccion.target_space = 'WORLD'
    restriccion.owner_space = 'WORLD'

    restriccion.mix_mode = 'REPLACE'
    restriccion.influence = 1.0

    contador += 1

    print(nombre_fuente, "->", nombre_destino)

# ==========================================
# CONFIGURAR DURACION DE LA ANIMACION
# ==========================================

escena = bpy.context.scene

if fuente.animation_data and fuente.animation_data.action:

    accion = fuente.animation_data.action

    inicio, fin = accion.frame_range

    escena.frame_start = int(inicio)
    escena.frame_end = int(fin)

    escena.frame_set(escena.frame_start)

bpy.context.view_layer.update()

print("=" * 45)
print("RETARGETING COMPLETADO")
print("Huesos vinculados:", contador, "/ 17")
print("Frame inicial:", escena.frame_start)
print("Frame final:", escena.frame_end)
print("=" * 45)
