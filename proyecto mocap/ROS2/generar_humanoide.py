
import math
from pathlib import Path

xml = ['<?xml version="1.0"?>',
       '<robot name="humanoide_mocap">']

# ==========================================
# CREAR SEGMENTOS DEL ROBOT
# ==========================================

def segmento(nombre, geometria, posicion, color):

    xml.append(f'''
    <link name="{nombre}">
        <visual>
            <origin xyz="{posicion}" rpy="0 0 0"/>
            <geometry>
                {geometria}
            </geometry>
            <material name="{nombre}_color">
                <color rgba="{color}"/>
            </material>
        </visual>
    </link>
    ''')


# ==========================================
# CREAR ARTICULACIONES
# ==========================================

def articulacion(nombre, padre, hijo, posicion,
                 eje="0 1 0", limite=180,
                 tipo="revolute"):

    xml.append(f'''
    <joint name="{nombre}" type="{tipo}">
        <parent link="{padre}"/>
        <child link="{hijo}"/>
        <origin xyz="{posicion}" rpy="0 0 0"/>
    ''')

    if tipo != "fixed":

        xml.append(f'''
        <axis xyz="{eje}"/>
        <limit lower="0"
               upper="{math.radians(limite)}"
               effort="100"
               velocity="5"/>
        ''')

    xml.append('</joint>')


# ==========================================
# COLORES
# ==========================================

NEGRO = "0.08 0.08 0.12 1"
MORADO = "0.35 0.08 0.65 1"
DORADO = "0.85 0.65 0.15 1"
GRIS = "0.65 0.65 0.70 1"

# ==========================================
# CUERPO PRINCIPAL
# ==========================================

segmento(
    "base_link",
    '<box size="0.22 0.32 0.18"/>',
    "0 0 0",
    MORADO
)

segmento(
    "torso",
    '<box size="0.23 0.38 0.45"/>',
    "0 0 0.225",
    NEGRO
)

articulacion(
    "torso_joint",
    "base_link", "torso",
    "0 0 0.09",
    tipo="fixed"
)

segmento(
    "head",
    '<sphere radius="0.12"/>',
    "0 0 0.14",
    GRIS
)

articulacion(
    "head_joint",
    "torso", "head",
    "0 0 0.45",
    tipo="fixed"
)

# ==========================================
# BRAZOS Y PIERNAS
# ==========================================

for lado, signo in [("left", 1), ("right", -1)]:

    # BRAZO

    segmento(
        lado + "_upper_arm",
        '<cylinder radius="0.055" length="0.30"/>',
        "0 0 -0.15",
        MORADO
    )

    articulacion(
        lado + "_shoulder_joint",
        "torso",
        lado + "_upper_arm",
        f"0 {signo * 0.25} 0.40",
        "0 -1 0",
        180
    )

    # ANTEBRAZO

    segmento(
        lado + "_forearm",
        '<cylinder radius="0.045" length="0.27"/>',
        "0 0 -0.135",
        GRIS
    )

    articulacion(
        lado + "_elbow_joint",
        lado + "_upper_arm",
        lado + "_forearm",
        "0 0 -0.30",
        "0 -1 0",
        150
    )

    # MANO

    segmento(
        lado + "_hand",
        '<box size="0.08 0.09 0.12"/>',
        "0 0 -0.06",
        NEGRO
    )

    articulacion(
        lado + "_hand_joint",
        lado + "_forearm",
        lado + "_hand",
        "0 0 -0.27",
        tipo="fixed"
    )

    # MUSLO

    segmento(
        lado + "_thigh",
        '<cylinder radius="0.075" length="0.40"/>',
        "0 0 -0.20",
        MORADO
    )

    articulacion(
        lado + "_hip_joint",
        "base_link",
        lado + "_thigh",
        f"0 {signo * 0.10} -0.09",
        "0 -1 0",
        120
    )

    # PIERNA

    segmento(
        lado + "_shin",
        '<cylinder radius="0.055" length="0.40"/>',
        "0 0 -0.20",
        GRIS
    )

    articulacion(
        lado + "_knee_joint",
        lado + "_thigh",
        lado + "_shin",
        "0 0 -0.40",
        "0 1 0",
        135
    )

    # PIE

    segmento(
        lado + "_foot",
        '<box size="0.22 0.12 0.09"/>',
        "0.05 0 -0.045",
        DORADO
    )

    articulacion(
        lado + "_foot_joint",
        lado + "_shin",
        lado + "_foot",
        "0 0 -0.40",
        tipo="fixed"
    )

xml.append('</robot>')

# ==========================================
# GUARDAR ARCHIVO URDF
# ==========================================

ruta = Path(__file__).resolve().parent / "humanoide.urdf"

ruta.write_text(
    "\n".join(xml),
    encoding="utf-8"
)

print("MODELO HUMANOIDE GENERADO")
print("Archivo:", ruta)
print("Articulaciones moviles: 8")
