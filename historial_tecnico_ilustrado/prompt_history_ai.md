# Historial técnico ilustrado de interacciones con IA

**Proyecto:** Captura de movimiento y retargeting de un humanoide 3D — Caminos A y B.

## Alcance y trazabilidad

Registro seleccionado, no transcripción íntegra. Las preguntas de las secciones numeradas son reconstrucciones temáticas, no citas literales. Las respuestas son síntesis técnicas. Las imágenes proceden del informe `Informe_final_Mocap_Caminos_A_B_ROS2(1).docx`; se conserva su numeración original. No se atribuyen al asistente imágenes cuya autoría no está acreditada. Se excluyen las conversaciones y referencias de diseño estético. Las capturas de ejecución pueden mostrar el personaje o la cámara por su valor técnico.

## Arquitectura (diagrama reconstruido)

```mermaid
flowchart TD
 A[Webcam] --> B[MediaPipe y One Euro]
 B --> C[UDP JSON] --> D[Blender]
 B --> E[JSON articular] --> F[Publicador A]
 G[Video] --> H[Rokoko FBX] --> I[Retargeting Blender]
 I --> J[CSV] --> K[Publicador B]
 F --> L[JointState]
 K --> L
 L --> M[robot_state_publisher] --> N[RViz2]
```

Los publicadores A y B se ejecutan alternativamente.

## 1. Planificación y rig funcional

**Solicitud reconstruida:** ¿Cómo organizar los dos caminos y preparar un esqueleto funcional?

**Respuesta técnica resumida:** Separar adquisición en vivo de animación grabada; utilizar Rig_Humanoide de 17 huesos y postura T.

**Prueba y resultado:** Inspeccionar la jerarquía y la deformación antes de conectar datos externos.

![Figura 3: Modelo y esqueleto durante la construcción en Blender.](imagenes_historial/figura_03.png)

*Figura 3 del informe: Modelo y esqueleto durante la construcción en Blender.*

## 2. Entorno Python

**Solicitud reconstruida:** ¿Cómo instalar las dependencias compatibles?

**Respuesta técnica resumida:** Usar Python 3.11 separado del Python interno de Blender. Comprobar versiones e instalar MediaPipe y OpenCV.

**Prueba y resultado:** Las capturas muestran las comprobaciones y la instalación.

![Figura 18: Comprobaciones iniciales de Python y herramientas.](imagenes_historial/figura_18.png)

*Figura 18 del informe: Comprobaciones iniciales de Python y herramientas.*

![Figura 19: Instalación de dependencias.](imagenes_historial/figura_19.png)

*Figura 19 del informe: Instalación de dependencias.*

## 3. Captura y filtrado

**Solicitud reconstruida:** ¿Cómo detectar el cuerpo y reducir el ruido?

**Respuesta técnica resumida:** Usar 33 world landmarks y One Euro por coordenada; umbral de visibilidad 0,6.

**Prueba y resultado:** La cámara mostró los puntos detectados; las oclusiones reducen la disponibilidad.

![Figura 20: Prueba inicial de captura con cámara.](imagenes_historial/figura_20.png)

*Figura 20 del informe: Prueba inicial de captura con cámara.*

## 4. Contrato UDP

**Solicitud reconstruida:** ¿Cómo enviar los datos a Blender?

**Respuesta técnica resumida:** Serializar timestamp_ms, frame_id, landmarks y joint_rotations en JSON hacia 127.0.0.1:5005.

**Prueba y resultado:** Se comprobó el envío antes de conectar el receptor definitivo.

![Figura 21: Prueba del productor y salida de consola.](imagenes_historial/figura_21.png)

*Figura 21 del informe: Prueba del productor y salida de consola.*

## 5. Operador modal

**Solicitud reconstruida:** ¿Cómo recibir datos sin congelar Blender?

**Respuesta técnica resumida:** Socket no bloqueante, temporizador de 30 Hz, actualización de pose.bones y cierre con Esc. Convertir (x,y,z) a (x,z,-y).

**Prueba y resultado:** Se realizó la prueba simultánea de cámara y Blender.

![Figura 22: Prueba simultánea de cámara y Blender.](imagenes_historial/figura_22.png)

*Figura 22 del informe: Prueba simultánea de cámara y Blender.*

## 6. Conflicto de puerto

**Solicitud reconstruida:** ¿Por qué no inicia el receptor UDP?

**Respuesta técnica resumida:** WinError 10048 indica que el puerto ya está ocupado. Identificar el PID y cerrar el receptor anterior. Reiniciar consumidor si frame_id vuelve a empezar.

**Prueba y resultado:** Se identificó blender.exe como proceso propietario.

![Figura 23: Error registrado durante la integración.](imagenes_historial/figura_23.png)

*Figura 23 del informe: Error registrado durante la integración.*

![Figura 24: Prueba de integración y consola.](imagenes_historial/figura_24.png)

*Figura 24 del informe: Prueba de integración y consola.*

![Figura 25: Identificación del proceso en Windows.](imagenes_historial/figura_25.png)

*Figura 25 del informe: Identificación del proceso en Windows.*

## 7. Movimiento y cinemática

**Solicitud reconstruida:** ¿Cómo mejorar el movimiento de extremidades, torso y cabeza?

**Respuesta técnica resumida:** Calcular direcciones entre landmarks, convertirlas al espacio local del hueso y aplicar cuaterniones. Desactivar la rotación independiente de pies para evitar torsión.

**Prueba y resultado:** El estudiante confirmó el movimiento corporal; la orientación de pies queda simplificada.

![Figura 26: Prueba de pose del humanoide.](imagenes_historial/figura_26.png)

*Figura 26 del informe: Prueba de pose del humanoide.*

## 8. Ángulos articulares

**Solicitud reconstruida:** ¿Cómo calcular flexiones en radianes?

**Respuesta técnica resumida:** Usar producto escalar normalizado y acos con saturación numérica. Probar 0, 45, 90 y 180 grados.

**Prueba y resultado:** Los valores de prueba fueron 0, 0,7854, 1,5708 y 3,1416 rad.

![Figura 27: Resultados de pruebas angulares.](imagenes_historial/figura_27.png)

*Figura 27 del informe: Resultados de pruebas angulares.*

![Figura 28: Visualización de ángulos en captura.](imagenes_historial/figura_28.png)

*Figura 28 del informe: Visualización de ángulos en captura.*

## 9. Exportación JSON

**Solicitud reconstruida:** ¿Cómo preparar datos para JointState?

**Respuesta técnica resumida:** Exportar header.stamp, name, position, velocity y effort. Inicialmente cuatro ángulos válidos aproximadamente cada segundo.

**Prueba y resultado:** Se generó el archivo y se observaron contadores de exportación.

![Figura 29: Prueba de exportación y consola.](imagenes_historial/figura_29.png)

*Figura 29 del informe: Prueba de exportación y consola.*

![Figura 30: Captura y salida de ejecución.](imagenes_historial/figura_30.png)

*Figura 30 del informe: Captura y salida de ejecución.*

![Figura 31: Contador de exportaciones y estado de detección.](imagenes_historial/figura_31.png)

*Figura 31 del informe: Contador de exportaciones y estado de detección.*

## 10. Cuaterniones y límites

**Solicitud reconstruida:** ¿Cómo representar orientación y limitar flexiones?

**Respuesta técnica resumida:** Usar cuaterniones unitarios y conversiones de ejes; limitar codos a 150° y rodillas a 135°. Son límites referenciales, no certificación.

**Prueba y resultado:** La disponibilidad de cuaterniones depende de la visibilidad.

![Figura 32: Código y pruebas en Visual Studio Code.](imagenes_historial/figura_32.png)

*Figura 32 del informe: Código y pruebas en Visual Studio Code.*

![Figura 33: Indicadores de detección y cuaterniones.](imagenes_historial/figura_33.png)

*Figura 33 del informe: Indicadores de detección y cuaterniones.*

![Figura 35: Prueba de cuerpo completo.](imagenes_historial/figura_35.png)

*Figura 35 del informe: Prueba de cuerpo completo.*

## 11. Preparación ROS 2

**Solicitud reconstruida:** ¿Por qué ros2 no se reconoce en PowerShell?

**Respuesta técnica resumida:** Instalar Ubuntu 24.04 en WSL y ROS 2 Jazzy; cargar setup.bash en cada terminal.

**Prueba y resultado:** Se preparó un entorno Linux separado de Windows.

![Figura 36: Incidencia de disponibilidad de ROS 2 en Windows.](imagenes_historial/figura_36.png)

*Figura 36 del informe: Incidencia de disponibilidad de ROS 2 en Windows.*

![Figura 37: Inspección de archivos del proyecto.](imagenes_historial/figura_37.png)

*Figura 37 del informe: Inspección de archivos del proyecto.*

## 12. Captura industrial

**Solicitud reconstruida:** ¿Cómo obtener una animación grabada?

**Respuesta técnica resumida:** Procesar video monocular con Rokoko Studio y exportar FBX con esqueleto Mixamo.

**Prueba y resultado:** Se obtuvo un clip de aproximadamente 29 segundos.

![Figura 38: Clip procesado en Rokoko Studio.](imagenes_historial/figura_38.png)

*Figura 38 del informe: Clip procesado en Rokoko Studio.*

![Figura 39: Exportación FBX y selección de esqueleto Mixamo.](imagenes_historial/figura_39.png)

*Figura 39 del informe: Exportación FBX y selección de esqueleto Mixamo.*

## 13. Retargeting

**Solicitud reconstruida:** ¿Cómo transferir la animación al rig propio?

**Respuesta técnica resumida:** Identificar mixamorig:Reference y Rig_Humanoide; vincular 17 huesos con Copy Rotation en espacio mundial.

**Prueba y resultado:** Transferencia visual funcional; no se transfirió traslación de cadera ni escala.

![Figura 40: Esqueleto fuente y humanoide destino en Blender.](imagenes_historial/figura_40.png)

*Figura 40 del informe: Esqueleto fuente y humanoide destino en Blender.*

![Figura 41: Resultado de la transferencia de movimiento.](imagenes_historial/figura_41.png)

*Figura 41 del informe: Resultado de la transferencia de movimiento.*

## 14. Corrección de telemetría

**Solicitud reconstruida:** ¿Por qué aparecen ángulos de cadera cercanos a 173°?

**Respuesta técnica resumida:** Sustituir magnitud de rotación relativa al reposo por ángulos geométricos entre segmentos.

**Prueba y resultado:** El CSV corregido contiene 6984 registros, 873 fotogramas y todos los indicadores True según el informe.

![Figura 42: CSV inicial con valores fuera de límites.](imagenes_historial/figura_42.png)

*Figura 42 del informe: CSV inicial con valores fuera de límites.*

![Figura 43: Inspección de los valores iniciales en Excel.](imagenes_historial/figura_43.png)

*Figura 43 del informe: Inspección de los valores iniciales en Excel.*

![Figura 44: CSV corregido: valores anatómicamente más coherentes.](imagenes_historial/figura_44.png)

*Figura 44 del informe: CSV corregido: valores anatómicamente más coherentes.*

## 15. URDF y RViz2

**Solicitud reconstruida:** ¿Cómo visualizar el robot en ROS 2?

**Respuesta técnica resumida:** Crear URDF de ocho articulaciones y usar robot_state_publisher, Fixed Frame base_link y RobotModel con /robot_description.

**Prueba y resultado:** Se visualizó el modelo; estado OK no prueba movimiento continuo.

![Figura 49: Primera visualización del humanoide URDF en RViz2.](imagenes_historial/figura_49.jpg)

*Figura 49 del informe: Primera visualización del humanoide URDF en RViz2.*

![Figura 50: Prueba inicial del puente con detección parcial o insuficiente.](imagenes_historial/figura_50.jpg)

*Figura 50 del informe: Prueba inicial del puente con detección parcial o insuficiente.*

![Figura 51: Prueba posterior de movimiento en RViz2; la captura cercana limita la detección.](imagenes_historial/figura_51.jpg)

*Figura 51 del informe: Prueba posterior de movimiento en RViz2; la captura cercana limita la detección.*

## 16. Mejora de frecuencia

**Solicitud reconstruida:** ¿Cómo reducir el retraso del robot?

**Respuesta técnica resumida:** Aumentar la exportación hasta 20 Hz y admitir detección parcial. Corregir la firma de calcular_inclinacion.

**Prueba y resultado:** Se observó 18,6 FPS, 6/8 articulaciones y 4/4 cuaterniones.

![Figura 52: Productor corregido: 6/8 articulaciones, 4/4 cuaterniones y 18,6 FPS observados.](imagenes_historial/figura_52.jpg)

*Figura 52 del informe: Productor corregido: 6/8 articulaciones, 4/4 cuaterniones y 18,6 FPS observados.*

![Figura 53: RViz2 con modelo cargado; una captura estática no demuestra por sí sola movimiento continuo.](imagenes_historial/figura_53.jpg)

*Figura 53 del informe: RViz2 con modelo cargado; una captura estática no demuestra por sí sola movimiento continuo.*

## 17. Separación de proyectos

**Solicitud reconstruida:** ¿Cómo volver al Camino A sin perder la animación B?

**Respuesta técnica resumida:** Usar copia anterior sin restricciones de retargeting para A y conservar el archivo animado para B.

**Prueba y resultado:** Se restauró el proyecto en postura T.

![Figura 54: Personaje congelado durante el retorno a la captura en vivo.](imagenes_historial/figura_54.jpg)

*Figura 54 del informe: Personaje congelado durante el retorno a la captura en vivo.*

![Figura 55: Intentos de restaurar la pose desde la consola de Blender.](imagenes_historial/figura_55.jpg)

*Figura 55 del informe: Intentos de restaurar la pose desde la consola de Blender.*

![Figura 56: Proyecto del Camino B abierto por error; se observa el conflicto UDP.](imagenes_historial/figura_56.jpg)

*Figura 56 del informe: Proyecto del Camino B abierto por error; se observa el conflicto UDP.*

![Figura 57: Copia anterior del personaje en posición T, sin necesidad de reconstruirlo.](imagenes_historial/figura_57.jpg)

*Figura 57 del informe: Copia anterior del personaje en posición T, sin necesidad de reconstruirlo.*

## 18. Depuración final UDP

**Solicitud reconstruida:** ¿Cómo resolver el conflicto de puerto y el error event.timer?

**Respuesta técnica resumida:** Eliminar comprobación event.timer incompatible, evitar operadores duplicados, identificar y liberar puerto tras guardar.

**Prueba y resultado:** Se recuperó la captura en vivo.

![Figura 58: Identificación del proceso Blender que ocupaba el puerto 5005.](imagenes_historial/figura_58.jpg)

*Figura 58 del informe: Identificación del proceso Blender que ocupaba el puerto 5005.*

![Figura 59: Liberación del puerto y nueva apertura del personaje.](imagenes_historial/figura_59.jpg)

*Figura 59 del informe: Liberación del puerto y nueva apertura del personaje.*

![Figura 60: Registro de errores de ejecución y conflicto de puerto durante la depuración.](imagenes_historial/figura_60.jpg)

*Figura 60 del informe: Registro de errores de ejecución y conflicto de puerto durante la depuración.*

## 19. Integración simultánea A

**Solicitud reconstruida:** ¿Cómo ejecutar Blender y RViz al mismo tiempo?

**Respuesta técnica resumida:** Una cámara y un productor; UDP para Blender y JSON para publicador_camino_a.py. Agregar RobotModel en RViz.

**Prueba y resultado:** El estudiante confirmó resultado positivo.

![Figura 61: Publicadores activos y RViz2 sin RobotModel agregado.](imagenes_historial/figura_61.jpg)

*Figura 61 del informe: Publicadores activos y RViz2 sin RobotModel agregado.*

![Figura 62: Demostración simultánea final: personaje Blender, cámara MediaPipe y robot RViz2. El estudiante confirmó resultado positivo.](imagenes_historial/figura_62.jpg)

*Figura 62 del informe: Demostración simultánea final: personaje Blender, cámara MediaPipe y robot RViz2. El estudiante confirmó resultado positivo.*

## 20. Integración simultánea B

**Solicitud reconstruida:** ¿Cómo publicar el CSV y corregir KeyError frame?

**Respuesta técnica resumida:** Detectar delimitador y BOM, normalizar números, agrupar por fotograma y publicar según timestamp.

**Prueba y resultado:** Se confirmó reproducción en Blender y RViz; inicio manual sin reloj compartido.

![Figura 63: Primera pose de la reproducción simultánea del Camino B.](imagenes_historial/figura_63.jpg)

*Figura 63 del informe: Primera pose de la reproducción simultánea del Camino B.*

![Figura 64: Segunda pose de la reproducción simultánea; confirmación final del estudiante.](imagenes_historial/figura_64.jpg)

*Figura 64 del informe: Segunda pose de la reproducción simultánea; confirmación final del estudiante.*

## 21. Publicación

**Solicitud reconstruida:** ¿Cómo subir el proyecto y evidencias?

**Respuesta técnica resumida:** Usar git add, commit y push; revisar tamaño de archivos y privacidad de capturas.

**Prueba y resultado:** El repositorio inicial fue publicado; la subida posterior de evidencias debe verificarse.

## Extractos textuales conservados en el informe

Los siguientes extractos se reproducen del apartado 15 del informe, no de una exportación completa del chat.

Extractos textuales seleccionados de la conversación de trabajo. Se distinguen las intervenciones del estudiante y las respuestas del asistente. No constituyen un historial completo ni sustituyen la exportación íntegra de prompts exigida por la rúbrica.

Reinicio del productor y depuración de cinemática

Estudiante: «por que me salio esto ?»

Registro / asistente: «TypeError: calcular_inclinacion() takes 4 positional arguments but 5 were given»

Resultado técnico: Se identificó la incompatibilidad de firma y se corrigió el módulo.

Solicitud de código completo

Estudiante: «dame el codigo completo de calculos_cinematicos.py»

Resultado técnico: Se priorizó una versión completa para evitar fragmentos incompatibles.

Robot sin movimiento

Estudiante: «no se mueve el robot»

Registro / asistente: «En tu captura, RViz2 muestra Global Status: OK y RobotModel: OK. Eso indica que el modelo humanoide está cargado correctamente, pero no garantiza que esté recibiendo movimientos nuevos.»

Resultado técnico: Se distinguió estado visual de actualización de datos.

Separación de proyectos

Estudiante: «puedo hacer lo siguiente ?
como tengo una copia de seguridad de mi muñeco antes de iniciar el camino b 

para el camino A inicio con eso y el camino B hago correr el ultimo que hice»

Registro / asistente: «Sí, exactamente. Es la mejor opción para mantener separados ambos caminos.»

Resultado técnico: Se preservó el trabajo de Rokoko y se evitó interferencia de restricciones.

Compatibilidad del receptor

Estudiante: «AttributeError: 'Event' object has no attribute 'timer'»

Registro / asistente: «Elimina completamente esas líneas.»

Resultado técnico: Se eliminó la comprobación event.timer y se reinició el receptor.

Prueba simultánea A

Estudiante: «ya dio 

ahora al mismo tiempo se puede ejecutar el ROS2 con el rviz??»

Registro / asistente: «¡Sí! Puedes ejecutar Blender, MediaPipe, ROS 2 y RViz2 simultáneamente, utilizando una sola cámara y una sola instancia de mocap_producer.py.»

Resultado técnico: Se integraron ambas ramas sin duplicar la captura.

15.1. Bitácora de conversaciones: cierre

Confirmación A

Estudiante: «me dio positivo, ahora quiero ejecutar la utlima version de blender que estaba configuradoo para el camino B»

Asistente (extracto): «Ahora vamos a ejecutar el Camino B con la animación grabada de Rokoko.»

Resultado técnico: Se pasó al proyecto pregrabado.

Prueba Blender B

Estudiante: «ya lo hice y si reproduce bien»

Asistente (extracto): «Ahora nos falta conectar el Camino B con ROS 2 y RViz2»

Resultado técnico: Se implementó el publicador CSV.

Error CSV

Estudiante: «KeyError: 'frame'»

Asistente (extracto): «Python encuentra y abre correctamente el archivo joint_telemetry_ros.csv, pero no reconoce la columna frame.»

Resultado técnico: Se inspeccionó el archivo y se corrigió el separador y los formatos numéricos.

Confirmación final

Estudiante: «funciona correctamente todo»

Asistente (extracto): «hemos terminado la implementación funcional de los caminos A y B»

Resultado técnico: El estudiante confirmó el funcionamiento de ambas modalidades.

## Comandos y fragmentos técnicos de referencia

Los siguientes fragmentos son ejemplos de documentación, no sustituyen los scripts finales.

```powershell
cd "D:\MODELOS\proyecto mocap\Camino_A"
py -3.11 mocap_producer.py
netstat -ano -p udp | findstr :5005
```

```python
import numpy as np
def angulo(v1, v2):
    norma = np.linalg.norm(v1) * np.linalg.norm(v2)
    if norma == 0:
        return None
    return np.arccos(np.clip(np.dot(v1, v2) / norma, -1, 1))
```

```bash
source /opt/ros/jazzy/setup.bash
cd "/mnt/d/MODELOS/proyecto mocap/ROS2"
ros2 run robot_state_publisher robot_state_publisher humanoide.urdf
```

En otra terminal ejecutar `python3 publicador_camino_a.py` o `python3 publicador_camino_b.py`, no ambos.

## Limitaciones y autoría

La IA asistió en la elaboración y corrección de código; el estudiante aportó contexto, ejecutó pruebas locales y confirmó resultados. No se midió latencia extremo a extremo ni precisión contra referencia externa. No se controló un robot físico. El URDF simplifica la orientación a ocho ejes articulares. El registro seleccionado no reemplaza una exportación íntegra si la rúbrica la exige. Revisar las capturas antes de publicar en un repositorio público.
