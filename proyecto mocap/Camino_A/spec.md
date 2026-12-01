# Especificación técnica — Camino A

## Objetivo y arquitectura

Capturar movimiento corporal mediante cámara web y transferirlo a un humanoide en Blender, desacoplando Python 3.11 externo del entorno Python interno de Blender. OpenCV adquiere imágenes, MediaPipe Pose estima 33 landmarks, One Euro filtra cada coordenada y el productor transmite datagramas JSON. En paralelo exporta telemetría para el publicador ROS 2 Jazzy. El consumidor modal utiliza un temporizador de 30 Hz como objetivo, no como garantía de rendimiento.

## Transporte y contrato

UDP local, IP `127.0.0.1`, puerto `5005`, JSON codificado en UTF-8. Cada datagrama representa un fotograma. No hay retransmisión ni garantía de orden.

| Campo | Tipo | Semántica |
|---|---|---|
| timestamp_ms | entero | Tiempo Unix en milisegundos |
| frame_id | entero | Secuencia creciente por ejecución |
| landmarks | objeto | Claves de texto 0 a 32 |
| landmarks[id].name | texto | Nombre del punto |
| landmarks[id].x, y, z | número | Coordenadas world landmarks en metros |
| landmarks[id].visibility | número | Visibilidad estimada de 0 a 1 |
| joint_rotations | objeto | Ángulos escalares en radianes y cuaterniones WXYZ |

Ejemplo ilustrativo abreviado (no es un paquete completo de 33 puntos):

```json
{"timestamp_ms":1796083200000,"frame_id":1,"landmarks":{"11":{"name":"LEFT_SHOULDER","x":0.15,"y":-0.3,"z":0.02,"visibility":0.98}},"joint_rotations":{"left_elbow_angle_rad":0.5,"left_shoulder_quaternion":[1,0,0,0]}}
```

Los valores no detectados pueden ser nulos; no deben interpretarse como una medición de cero. El umbral de visibilidad utilizado es 0.6.

## Cinemática y coordenadas

Para tres puntos A, B, C se calculan u=B−A y v=C−B. El ángulo de flexión es `acos(clamp(dot(u,v)/(norm(u)*norm(v)), -1, 1))`. Se descartan vectores degenerados. Una extensión recta corresponde a cero radianes. La inclinación de hombros y caderas se estima respecto al torso.

Un cuaternión unitario de eje n y ángulo θ se representa como `(cos(θ/2), nx*sin(θ/2), ny*sin(θ/2), nz*sin(θ/2))`. La orientación obtenida de un segmento no determina por sí sola su torsión axial.

Conversión ensayada MediaPipe a Blender: `(x,z,-y)`. Conversión Blender a ROS: `(-Y,X,Z)`, condicionada a la orientación del rig. Composición: `(-z,x,-y)`. Ejemplo: `(1,2,3)` → `(1,3,-2)` → `(-3,1,-2)`. REP 103 utiliza X hacia delante, Y hacia la izquierda y Z hacia arriba en marcos corporales.

## Mapeo del rig

| Segmento | Izquierdo | Derecho |
|---|---|---|
| Brazo | 11–13 | 12–14 |
| Antebrazo | 13–15 | 14–16 |
| Muslo | 23–25 | 24–26 |
| Pierna | 25–27 | 26–28 |
| Mano | 15–19 | 16–20 |

El rig `Rig_Humanoide` emplea huesos con sufijos `.L` y `.R`. El consumidor considera la orientación de reposo y la transformación del padre para obtener rotaciones locales. También se incorporó movimiento de torso y cabeza. Se desactivó la rotación independiente de pies para evitar torsiones observadas.

## Filtrado y tolerancia a fallos

One Euro ajusta el filtrado según la velocidad estimada: reduce ruido en movimientos lentos y disminuye el suavizado durante movimientos rápidos. Se aplica por coordenada de cada landmark. El socket receptor es no bloqueante; el operador modal procesa paquetes recientes y mantiene la última postura válida ante pérdida u oclusión. Al reiniciar el productor se debe reiniciar el consumidor si la secuencia vuelve a comenzar. Esc detiene el operador y libera recursos.

## Telemetría ROS 2

El archivo dinámico `ros2_joint_states_sample.json` sirve de entrada al publicador A. La exportación inicial fue de aproximadamente 1 Hz y posteriormente se aumentó hasta un objetivo de 20 Hz, sujeto a detección y rendimiento. El publicador emite `sensor_msgs/msg/JointState` en `/joint_states` con sello temporal ROS y nombres compatibles con el URDF.

| Articulaciones URDF (ambos lados) | Límite referencial |
|---|---|
| shoulder_joint | 0–180° |
| elbow_joint | 0–150° |
| hip_joint | 0–120° |
| knee_joint | 0–135° |

Los nombres llevan prefijo `left_` o `right_`. Las posiciones se expresan en radianes. Los campos velocity y effort pueden permanecer vacíos. Los límites del URDF y la telemetría no implican que todas las rotaciones visuales de Blender estén limitadas de la misma manera.

## Validación

Pruebas de cámara, UDP, ángulos (0°, 45°, 90°, 180°), cuaterniones unitarios, límites y exportación JSON. Se comprobó visualización en Blender y RViz2. No se garantiza latencia fija, precisión clínica ni control seguro de hardware físico.

Esta especificación documenta el diseño y las pruebas descritas en el proyecto; los ejemplos son ilustrativos y no sustituyen el código ejecutable.
