

\# Sistema de Captura de Movimiento y Retargeting 3D



\## Escuela Militar de Ingeniería

\### Ingeniería en Sistemas



\## Descripción



Proyecto de captura de movimiento corporal y retargeting

de personajes humanoides tridimensionales, utilizando

Blender, MediaPipe, Rokoko Studio y ROS 2 Jazzy.



El sistema implementa dos caminos de captura de movimiento

con visualización simultánea en Blender y RViz2.



\## Camino A - Captura en tiempo real



\- Captura corporal mediante cámara web.

\- Detección de 33 landmarks tridimensionales.

\- Filtrado mediante One Euro Filter.

\- Comunicación UDP mediante JSON.

\- Cálculo de ángulos articulares.

\- Cálculo de cuaterniones.

\- Aplicación de límites articulares.

\- Retargeting en Blender mediante operador modal.

\- Publicación de mensajes JointState en ROS 2.

\- Visualización simultánea en Blender y RViz2.



\## Camino B - Captura pregrabada



\- Captura mediante Rokoko Studio.

\- Exportación de animación FBX.

\- Importación del esqueleto Mixamo.

\- Retargeting al personaje personalizado.

\- Extracción de ocho ángulos articulares.

\- Generación de telemetría CSV.

\- Validación de límites articulares.

\- Reproducción de movimientos mediante ROS 2 y RViz2.



\## Tecnologías utilizadas



\- Python 3.11

\- Blender 5.2.2

\- MediaPipe

\- OpenCV

\- NumPy

\- One Euro Filter

\- Rokoko Studio

\- ROS 2 Jazzy

\- RViz2

\- Ubuntu 24.04

\- WSL2

\- URDF

\- UDP, JSON, FBX y CSV



\## Estructura del proyecto



&#x20;   MODELOS/

&#x20;   |-- robot\_humanoide\_armadura\_casi\_completa.blend

&#x20;   |-- proyecto mocap/

&#x20;   |   |-- Camino\_A/

&#x20;   |   |-- Camino\_B/

&#x20;   |   |-- ROS2/

&#x20;   |   |-- Evidencias/

&#x20;   |   |-- Texturas/

&#x20;   |-- requirements.txt

&#x20;   |-- README.md

&#x20;   |-- .gitignore



\## Instalación de dependencias



&#x20;   py -3.11 -m pip install -r requirements.txt



\## Ejecución del Camino A



Abrir el personaje original en Blender y ejecutar

blender\_consumer\_modal.py desde el editor de scripts.



En PowerShell:



&#x20;   cd "proyecto mocap\\Camino\_A"

&#x20;   py -3.11 mocap\_producer.py



En Ubuntu, iniciar RViz2:



&#x20;   source /opt/ros/jazzy/setup.bash

&#x20;   rviz2



En otra terminal de Ubuntu, desde la carpeta ROS2:



&#x20;   source /opt/ros/jazzy/setup.bash

&#x20;   ros2 run robot\_state\_publisher robot\_state\_publisher humanoide.urdf



En una tercera terminal, desde la carpeta ROS2:



&#x20;   source /opt/ros/jazzy/setup.bash

&#x20;   python3 publicador\_camino\_a.py



\## Ejecución del Camino B



Abrir robot\_humanoide\_retargeting.blend y reproducir

la animación almacenada.



Detener el publicador del Camino A antes de ejecutar

el publicador del Camino B.



Desde la carpeta ROS2 en Ubuntu:



&#x20;   source /opt/ros/jazzy/setup.bash

&#x20;   python3 publicador\_camino\_b.py



\## Configuración de RViz2



\- Fixed Frame: base\_link

\- Display: RobotModel

\- Description Source: Topic

\- Description Topic: /robot\_description

\- Durability Policy: Transient Local

\- Reliability Policy: Reliable



\## Resultados



Se logró implementar y comprobar el funcionamiento

de ambos caminos de captura de movimiento, incluyendo

su integración con Blender, ROS 2 y RViz2.



\## Limitaciones



\- El modelo URDF utiliza ocho articulaciones de un eje.

\- La detección depende de la visibilidad corporal.

\- La sincronización del Camino B es manual.

\- El modelo no representa una simulación física completa.



\## Estado del proyecto



Implementación funcional de los caminos A y B.



\## Finalidad



Proyecto académico de captura de movimiento,

retargeting tridimensional y robótica.



