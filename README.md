# Sistema de captura de movimiento y retargeting 3D

**Escuela Militar de Ingeniería — Ingeniería en Sistemas**

Proyecto académico de captura corporal, animación de humanoides y visualización robótica mediante Blender y ROS 2 Jazzy.

## Arquitectura

```mermaid
flowchart LR
 A[Webcam] --> B[MediaPipe y One Euro]
 B --> C[Cinemática]
 C -->|UDP JSON| D[Blender]
 C -->|JSON| E[Publicador A]
 F[Video] --> G[Rokoko]
 G -->|FBX| H[Retargeting Blender]
 H -->|CSV| I[Publicador B]
 E --> J[JointState]
 I --> J
 J --> K[Robot State Publisher]
 K --> L[RViz2]
```

Los publicadores A y B se ejecutan alternativamente, no simultáneamente.

## Requisitos

- Windows, Python 3.11, Blender 5.2.2 y cámara web.
- MediaPipe 0.10.21, OpenCV y NumPy.
- Ubuntu 24.04 mediante WSL2, ROS 2 Jazzy, RViz2 y robot_state_publisher.
- Rokoko Studio para generar nuevas animaciones del Camino B.

Desde la raíz del repositorio, en PowerShell:

```powershell
py -3.11 -m pip install -r requirements.txt
```

En Ubuntu, con ROS 2 Jazzy previamente instalado:

```bash
sudo apt install ros-jazzy-rviz2 ros-jazzy-robot-state-publisher
source /opt/ros/jazzy/setup.bash
```

## Estructura y documentación

- [Camino A](proyecto%20mocap/Camino_A/): productor, consumidor, filtros, cinemática y pruebas.
- [Especificación técnica](proyecto%20mocap/Camino_A/spec.md).
- [Camino B](proyecto%20mocap/Camino_B/): FBX, retargeting, extracción y CSV.
- [ROS2](proyecto%20mocap/ROS2/): URDF, publicadores y configuración RViz.
- [Documentación](Documentacion/): informe y presentación.
- [Fotografías](Fotografias/) y [capturas de pruebas](Fotografias/pruebas/).
- [Videos demostrativos](Videos/).
- [Historial técnico ilustrado de IA](historial_tecnico_ilustrado/prompt_history_ai.md).

## Camino A: captura en tiempo real

1. Abrir `robot_humanoide_armadura_casi_completa.blend` en Blender.
2. Abrir `blender_consumer_modal.py` en el editor de texto de Blender y ejecutarlo con Alt+P.
3. Desde la raíz del repositorio en PowerShell:

```powershell
cd "proyecto mocap\Camino_A"
py -3.11 mocap_producer.py
```

El productor obtiene 33 landmarks 3D, aplica One Euro Filter y envía JSON a `127.0.0.1:5005`. El consumidor modal actualiza el rig sin bloquear la interfaz. La telemetría JSON se genera durante la ejecución y no se versiona como archivo dinámico.

## Visualización ROS 2

En tres terminales Ubuntu independientes, ejecutar desde la carpeta `proyecto mocap/ROS2`. En la instalación original corresponde a `/mnt/d/MODELOS/proyecto mocap/ROS2`; adaptar la ruta si se clona en otro lugar.

Terminal 1:

```bash
source /opt/ros/jazzy/setup.bash
rviz2 -d camino_a.rviz
```

Terminal 2:

```bash
source /opt/ros/jazzy/setup.bash
ros2 run robot_state_publisher robot_state_publisher humanoide.urdf
```

Terminal 3:

```bash
source /opt/ros/jazzy/setup.bash
python3 publicador_camino_a.py
```

Configuración manual alternativa en RViz2: Fixed Frame `base_link`, RobotModel, Description Source `Topic`, Description Topic `/robot_description`, Durability `Transient Local`, Reliability `Reliable`.

## Camino B: captura pregrabada

1. Abrir `proyecto mocap/Camino_B/robot_humanoide_retargeting.blend` y reproducir la animación almacenada.
2. El FBX Mixamo y el CSV de ocho articulaciones se encuentran en Camino_B. El script `extract_joint_angles.py` permite extraer telemetría desde Blender.
3. Detener el publicador A con Ctrl+C antes de iniciar B. Mantener RViz2 y robot_state_publisher activos.
4. En la tercera terminal Ubuntu, desde ROS2:

```bash
source /opt/ros/jazzy/setup.bash
python3 publicador_camino_b.py
```

La sincronización entre la reproducción de Blender y RViz2 es manual.

## Diagnóstico

- Puerto ocupado: `netstat -ano -p udp | findstr :5005`. Cerrar el receptor anterior antes de iniciar otro.
- Si se reinicia el productor, reiniciar también el consumidor para restablecer la secuencia de frames.
- Comprobar ROS 2 con `ros2 topic echo /joint_states`.
- Detener el productor con Esc y los publicadores ROS con Ctrl+C.

## Resultados y limitaciones

Ambos caminos fueron probados con Blender y RViz2. La detección depende de la visibilidad corporal. El URDF representa ocho articulaciones de un eje, no todas las rotaciones tridimensionales del avatar. Los límites son referenciales; no constituyen certificación de seguridad. No se controló un robot físico ni se realizó simulación dinámica completa.
