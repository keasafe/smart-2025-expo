#!/usr/bin/env python3
# ROS 2 (rclpy) - translucent ellipse markers at z-plane
# ellipse A center:  ( 0.17, -0.13), a=0.14, b=0.10
# ellipse B center:  (-0.17, -0.13), a=0.14, b=0.10 (symmetric wrt y-axis)

import math
import rclpy
from rclpy.node import Node
from rclpy.duration import Duration

from visualization_msgs.msg import Marker, MarkerArray
from geometry_msgs.msg import Point
from std_msgs.msg import ColorRGBA

class EllipseMarkerNode(Node):
    def __init__(self):
        super().__init__('ellipse_marker_node')

        # --------- Parameters you can tweak ----------
        self.frame_id = 'base_link'
        z = 0.750                    # z height
        cx1, cy1 =  0.23, -0.2     # ellipse A center
        cx2, cy2 = -0.23, -0.2    # ellipse B center (symmetric)
        a, b = 0.16, 0.11           # semi-axes (major a along +x, minor b along +y)
        thickness = 0.004           # z thickness
        rgba_fill = (0.2, 0.5, 0.95, 0.20)   # fill (translucent blue)
        rgba_line = (0.05, 0.05, 0.05, 0.5)  # outline (dark gray)
        outline_pts = 128           # outline resolution
        topic = 'manipulatable_ellipse'
        # ---------------------------------------------

        self.pub = self.create_publisher(MarkerArray, topic, 1)

        def make_filled_ellipse(center_x, center_y, mid):
            m = Marker()
            m.header.frame_id = self.frame_id
            m.ns = 'ellipse_fill'
            m.id = mid
            m.type = Marker.SPHERE
            m.action = Marker.ADD
            m.pose.position.x = center_x
            m.pose.position.y = center_y
            m.pose.position.z = z
            m.pose.orientation.w = 1.0  # no rotation
            m.scale.x = 2.0 * a
            m.scale.y = 2.0 * b
            m.scale.z = thickness
            m.color = ColorRGBA(r=rgba_fill[0], g=rgba_fill[1], b=rgba_fill[2], a=rgba_fill[3])
            m.lifetime = Duration(seconds=0.0).to_msg()
            return m

        def make_outline(center_x, center_y, mid):
            m = Marker()
            m.header.frame_id = self.frame_id
            m.ns = 'ellipse_outline'
            m.id = mid
            m.type = Marker.LINE_STRIP
            m.action = Marker.ADD
            m.pose.orientation.w = 1.0
            m.scale.x = 0.004  # line width
            m.color = ColorRGBA(r=rgba_line[0], g=rgba_line[1], b=rgba_line[2], a=rgba_line[3])
            m.lifetime = Duration(seconds=0.0).to_msg()
            for i in range(outline_pts + 1):  # closed loop
                t = 2.0 * math.pi * (i / outline_pts)
                x = center_x + a * math.cos(t)
                y = center_y + b * math.sin(t)
                p = Point(x=x, y=y, z=z + thickness * 0.5)  # lift a bit to avoid z-fighting
                m.points.append(p)
            return m

        # Build MarkerArray with two ellipses (A and B)
        self.ma = MarkerArray()
        self.ma.markers.append(make_filled_ellipse(cx1, cy1, 1))
        self.ma.markers.append(make_outline       (cx1, cy1, 2))
        self.ma.markers.append(make_filled_ellipse(cx2, cy2, 11))
        self.ma.markers.append(make_outline       (cx2, cy2, 12))

        # publish first and keep republishing
        self._publish()
        self.timer = self.create_timer(1.0, self._publish)

        self.get_logger().info(
            f"Ellipses published on /{topic} (frame={self.frame_id}) | "
            f"A:({cx1:.2f},{cy1:.2f}), B:({cx2:.2f},{cy2:.2f}), a={a:.2f}, b={b:.2f}"
        )

    def _publish(self):
        now = self.get_clock().now().to_msg()
        for m in self.ma.markers:
            m.header.stamp = now
        self.pub.publish(self.ma)


def main():
    rclpy.init()
    node = EllipseMarkerNode()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
