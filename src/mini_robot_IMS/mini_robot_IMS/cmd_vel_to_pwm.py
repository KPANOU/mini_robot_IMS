#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
import time
from gpiozero import PWMOutputDevice


class CmdVelToPWM(Node):

    def __init__(self):
        super().__init__('cmd_vel_to_pwm')

        # ===== PWM (Raspberry Pi 5) =====
        self.left_pwm = PWMOutputDevice(12, frequency=500)
        self.right_pwm = PWMOutputDevice(13, frequency=500)

        # ===== Calibration / sécurité =====
        self.PWM_NEUTRAL = 0.0      # arrêt moteur
        self.PWM_RANGE = 0.20       # puissance max
        self.DEADZONE = 0.03        # zone morte joystick

        self.last_cmd_time = time.time()

        # ===== Subscriber =====
        self.create_subscription(
            Twist,
            '/cmd_vel',
            self.cmd_vel_callback,
            10
        )

        # ===== Watchdog =====
        self.create_timer(0.1, self.watchdog)

        self.get_logger().info("✅ cmd_vel_to_pwm démarré")

    # =========================================================
    def cmd_vel_callback(self, msg: Twist):
        self.last_cmd_time = time.time()

        linear = msg.linear.x
        angular = msg.angular.z

        # Deadzone
        if abs(linear) < self.DEADZONE:
            linear = 0.0
        if abs(angular) < self.DEADZONE:
            angular = 0.0

        pwm_left = self.PWM_NEUTRAL
        pwm_right = self.PWM_NEUTRAL

        # =====================================================
        # 🔄 ROTATION SUR PLACE (joystick droit)
        # =====================================================
        if linear == 0.0 and angular != 0.0:
            ang = max(-1.0, min(1.0, angular))

            base = abs(ang) * self.PWM_RANGE
            diff = base * 0.6   # 🔧 douceur rotation (0.4–0.7 conseillé)

            if ang > 0.0:  # rotation droite
                pwm_left = base
                pwm_right = max(0.0, base - diff)
            else:          # rotation gauche
                pwm_right = base
                pwm_left = max(0.0, base - diff)

        # =====================================================
        # ⬆️ AVANCE (joystick gauche + L1)
        # =====================================================
        elif linear > 0.0:
            lin = max(0.0, min(1.0, linear))
            pwm_left = lin * self.PWM_RANGE
            pwm_right = lin * self.PWM_RANGE

        # =====================================================
        # Clamp final sécurité
        # =====================================================
        pwm_left = max(0.0, min(1.0, pwm_left))
        pwm_right = max(0.0, min(1.0, pwm_right))

        self.left_pwm.value = pwm_left
        self.right_pwm.value = pwm_right

    # =========================================================
    def watchdog(self):
        if time.time() - self.last_cmd_time > 0.5:
            self.left_pwm.value = 0.0
            self.right_pwm.value = 0.0


def main(args=None):
    rclpy.init(args=args)
    node = CmdVelToPWM()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
