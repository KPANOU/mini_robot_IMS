#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Joy
from gpiozero import DigitalOutputDevice


class RelayControl(Node):

    def __init__(self):
        super().__init__('relay_control')

        # GPIO pour relais
        self.RELAY_GPIO = 17  

        # Initialisation GPIO
        self.relay = DigitalOutputDevice(self.RELAY_GPIO)

        # Etat relais
        self.relay_off()

        # Abonnement joystick
        self.create_subscription(
            Joy,
            '/joy',
            self.joy_callback,
            10
        )

        self.get_logger().info("Relay control node démarré")

    def relay_on(self):
        self.relay.on()
        self.get_logger().info("Relais ON")

    def relay_off(self):
        self.relay.off()
        self.get_logger().info("Relais OFF")

    def joy_callback(self, msg: Joy):

        # Axe R2 (souvent axis 5)
        try:
            r2_value = msg.axes[5]
        except IndexError:
            self.get_logger().warn("Axe R2 non trouvé")
            return

        # R2 appuyé → valeur proche de +1
        if r2_value > 0.5:
            self.relay_on()
        else:
            self.relay_off()


def main(args=None):

    rclpy.init(args=args)

    node = RelayControl()

    rclpy.spin(node)

    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
