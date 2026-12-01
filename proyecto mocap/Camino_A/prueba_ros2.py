import time
import math

from exportador_ros2 import exportar_joint_states

rotaciones = {

    "left_elbow_angle_rad": math.radians(90),

    "right_elbow_angle_rad": math.radians(45),

    "left_knee_angle_rad": math.radians(30),

    "right_knee_angle_rad": math.radians(60)
}

timestamp_ms = int(time.time() * 1000)

exportar_joint_states(rotaciones, timestamp_ms)

print("Archivo ROS 2 generado correctamente")
