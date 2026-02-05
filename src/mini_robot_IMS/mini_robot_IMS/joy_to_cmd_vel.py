#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Joy
from geometry_msgs.msg import Twist


class JoyToCmdVel(Node):

    def __init__(self):
        super().__init__('joy_to_cmd_vel')

        self.publisher_ = self.create_publisher(Twist, '/cmd_vel', 10)
        self.subscription = self.create_subscription(
            Joy,
            '/joy',
            self.joy_callback,
            10
        )

        # Réglages
        self.LINEAR_SCALE = 0.4
        self.ANGULAR_SCALE = 0.3
        self.DEADZONE = 0.05

        self.get_logger().info("joy_to_cmd_vel avec sécurité L1 démarré")

    def joy_callback(self, msg: Joy):
        twist = Twist()

        # Axes joystick
        left_stick_y = msg.axes[1]     # avance / recul
        right_stick_x = msg.axes[3]    # rotation

        # Boutons
        L1_pressed = msg.buttons[4] == 1

        # Deadzone
        if abs(left_stick_y) < self.DEADZONE:
            left_stick_y = 0.0
        if abs(right_stick_x) < self.DEADZONE:
            right_stick_x = 0.0

        # ----- AVANCE / RECUL (SEULEMENT SI L1) -----
        if L1_pressed:
            twist.linear.x = self.LINEAR_SCALE * left_stick_y
        else:
            twist.linear.x = 0.0

        # ----- ROTATION (TOUJOURS ACTIVE) -----
        twist.angular.z = self.ANGULAR_SCALE * right_stick_x

        self.publisher_.publish(twist)


def main(args=None):
    rclpy.init(args=args)
    node = JoyToCmdVel()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()

