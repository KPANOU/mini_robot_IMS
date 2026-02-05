#!/usr/bin/env python3

import rclpy
from rclpy.node import Node

from nav_msgs.msg import Odometry
from std_msgs.msg import Int32
from geometry_msgs.msg import Quaternion, TransformStamped

import math
import tf2_ros


class HoverboardOdom(Node):

    def __init__(self):
        super().__init__('hoverboard_odom')

        # PARAMÈTRES ROBOT (à mesurer !)
        self.wheel_radius = 0.165     # rayon roue (m) ≈ hoverboard
        self.wheel_base = 0.55        # distance roues (m)
        self.ticks_per_rev = 90 * 6   # à adapter (encodeur * réducteur)

        # Etat robot
        self.x = 0.0
        self.y = 0.0
        self.theta = 0.0

        # Ticks
        self.left_ticks = 0
        self.right_ticks = 0

        self.prev_left = 0
        self.prev_right = 0

        self.last_time = None  # ← CORRECTION ICI

        # Subs
        self.create_subscription(
            Int32, '/left_ticks',
            self.left_cb, 10
        )

        self.create_subscription(
            Int32, '/right_ticks',
            self.right_cb, 10
        )

        # Pub
        self.odom_pub = self.create_publisher(
            Odometry, '/odom', 10
        )

        # TF
        self.tf_broadcaster = tf2_ros.TransformBroadcaster(self)

        # Timer
        self.create_timer(0.05, self.update)  # 20 Hz

        self.get_logger().info("Hoverboard odom node démarré")

    def left_cb(self, msg):
        self.left_ticks = msg.data
        # Log optionnel pour voir les ticks arriver
        # self.get_logger().info(f"Left ticks: {self.left_ticks}")

    def right_cb(self, msg):
        self.right_ticks = msg.data
        # Log optionnel pour voir les ticks arriver
        # self.get_logger().info(f"Right ticks: {self.right_ticks}")

    def update(self):

        now = self.get_clock().now()
        
        # ← CORRECTION : initialiser last_time au premier passage
        if self.last_time is None:
            self.last_time = now
            self.get_logger().info("Premier cycle update() - initialisation")
            return
        
        dt = (now - self.last_time).nanoseconds * 1e-9

        if dt == 0:
            self.get_logger().warn("dt = 0, skip")
            return

        # Delta ticks
        dL = self.left_ticks - self.prev_left
        dR = self.right_ticks - self.prev_right

        self.prev_left = self.left_ticks
        self.prev_right = self.right_ticks

        # Distance par tick
        dist_per_tick = 2 * math.pi * self.wheel_radius / self.ticks_per_rev

        # Distances roues
        DL = dL * dist_per_tick
        DR = dR * dist_per_tick

        # Cinématique diff
        DC = (DL + DR) / 2.0
        Dtheta = (DR - DL) / self.wheel_base

        # Mise à jour pose
        self.theta += Dtheta

        self.x += DC * math.cos(self.theta)
        self.y += DC * math.sin(self.theta)

        # Vitesse
        vx = DC / dt
        vth = Dtheta / dt

        # ← LOG DEBUG
        self.get_logger().info(
            f"dL={dL:5d} dR={dR:5d} | "
            f"x={self.x:7.3f} y={self.y:7.3f} θ={math.degrees(self.theta):6.1f}° | "
            f"vx={vx:5.2f} vth={vth:5.2f}"
        )

        # Quaternion
        q = self.yaw_to_quat(self.theta)

        # Odom msg
        odom = Odometry()

        odom.header.stamp = now.to_msg()
        odom.header.frame_id = "odom"
        odom.child_frame_id = "base_link"

        odom.pose.pose.position.x = self.x
        odom.pose.pose.position.y = self.y

        odom.pose.pose.orientation = q

        odom.twist.twist.linear.x = vx
        odom.twist.twist.angular.z = vth

        self.odom_pub.publish(odom)

        # TF
        t = TransformStamped()

        t.header.stamp = now.to_msg()
        t.header.frame_id = "odom"
        t.child_frame_id = "base_link"

        t.transform.translation.x = self.x
        t.transform.translation.y = self.y
        t.transform.rotation = q

        self.tf_broadcaster.sendTransform(t)

        self.last_time = now

    def yaw_to_quat(self, yaw):

        q = Quaternion()

        q.x = 0.0
        q.y = 0.0
        q.z = math.sin(yaw / 2.0)
        q.w = math.cos(yaw / 2.0)

        return q


def main(args=None):

    rclpy.init(args=args)

    node = HoverboardOdom()

    rclpy.spin(node)

    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()