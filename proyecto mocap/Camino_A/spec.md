# Especificación técnica - Captura de movimiento corporal

## 1. Objetivo
Capturar movimientos corporales mediante una cámara web
y transferirlos a un humanoide 3D en Blender en tiempo real.

## 2. Tecnologías
- Python 3.11
- OpenCV
- MediaPipe Pose
- NumPy
- Blender 5.2
- UDP y JSON
- ROS 2 JointState

## 3. Arquitectura
- Productor: Python externo.
- Consumidor: Blender mediante operador modal.
- Dirección IP: 127.0.0.1.
- Puerto UDP: 5005.
- Frecuencia objetivo: 30 FPS.

## 4. Variables y unidades
- Coordenadas espaciales: metros.
- Rotaciones articulares: radianes.
- Tiempo: milisegundos.
- Puntos corporales: 33 landmarks.

## 5. Procesamiento matemático
- Vectores de eslabones.
- Producto escalar.
- Producto vectorial.
- Cuaterniones.
- Transformación de coordenadas.
- Filtro One Euro.

## 6. Tolerancia a fallos
- Mantener la última postura válida ante pérdida de paquetes.
- Descartar paquetes antiguos o inválidos.
- Mantener la última rotación ante oclusiones temporales.
- Evitar operaciones bloqueantes en Blender.

## 7. Flujo de datos
Camara -> OpenCV -> MediaPipe -> One Euro Filter
-> Cinematica -> JSON -> UDP -> Blender -> ROS 2.

## 8. Contrato JSON
- timestamp_ms: tiempo de captura.
- frame_id: identificador del fotograma.
- landmarks: coordenadas y visibilidad.
- joint_rotations: rotaciones articulares.
- Cuaterniones en orden W, X, Y, Z.

## 9. Restricciones
- No utilizar plugins de retargeting automatico.
- Utilizar sockets no bloqueantes.
- Mantener la interfaz de Blender operativa.
- Respetar los limites articulares del humanoide.
