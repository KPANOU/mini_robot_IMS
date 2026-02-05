#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from std_msgs.msg import Int32
from gpiozero import DigitalInputDevice


class HoverboardEncoder(Node):

    def __init__(self):
        super().__init__('hoverboard_encoder')

        # ===============================
        # GPIO (à adapter si besoin)
        # ===============================
        self.LA = 5
        self.LB = 6

        self.RA = 16
        self.RB = 20

        # ===============================
        # Correction sens encodeurs
        # (à ajuster si nécessaire)
        # ===============================
        self.LEFT_SIGN = -1     # gauche inversé
        self.RIGHT_SIGN = 1     # droite normal

        # ===============================
        # Entrées GPIO
        # ===============================
        self.left_a = DigitalInputDevice(self.LA, pull_up=True)
        self.left_b = DigitalInputDevice(self.LB, pull_up=True)

        self.right_a = DigitalInputDevice(self.RA, pull_up=True)
        self.right_b = DigitalInputDevice(self.RB, pull_up=True)

        # ===============================
        # Compteurs
        # ===============================
        self.left_ticks = 0
        self.right_ticks = 0

        # ===============================
        # Callbacks interruptions
        # ===============================
        self.left_a.when_activated = self.left_callback
        self.left_a.when_deactivated = self.left_callback

        self.right_a.when_activated = self.right_callback
        self.right_a.when_deactivated = self.right_callback

        # ===============================
        # Publishers ROS2
        # ===============================
        self.pub_left = self.create_publisher(Int32, '/left_ticks', 10)
        self.pub_right = self.create_publisher(Int32, '/right_ticks', 10)

        # ===============================
        # Timer publication
        # ===============================
        self.create_timer(0.1, self.publish_ticks)

        self.get_logger().info("Hoverboard encoder node démarré ✅")


    # ==================================================
    # Callback roue gauche
    # ==================================================
    def left_callback(self):

        a = self.left_a.value
        b = self.left_b.value

        if a == b:
            self.left_ticks += self.LEFT_SIGN
        else:
            self.left_ticks -= self.LEFT_SIGN


    # ==================================================
    # Callback roue droite
    # ==================================================
    def right_callback(self):

        a = self.right_a.value
        b = self.right_b.value

        if a == b:
            self.right_ticks += self.RIGHT_SIGN
        else:
            self.right_ticks -= self.RIGHT_SIGN


    # ==================================================
    # Publication ROS2
    # ==================================================
    def publish_ticks(self):

        msg_l = Int32()
        msg_r = Int32()

        msg_l.data = self.left_ticks
        msg_r.data = self.right_ticks

        self.pub_left.publish(msg_l)
        self.pub_right.publish(msg_r)


# ======================================================
# Main
# ======================================================
def main(args=None):

    rclpy.init(args=args)

    node = HoverboardEncoder()

    rclpy.spin(node)

    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
