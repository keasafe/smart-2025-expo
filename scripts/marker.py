import rclpy
from rclpy.node import Node
from visualization_msgs.msg import Marker

class MarkerPublisher(Node):
    def __init__(self):
        super().__init__('marker_publisher')
        self.publisher = self.create_publisher(Marker, 'visualization_marker', 10)

    def publish_marker(self, x: float, y: float, z: float):
        marker = Marker()
        marker.header.frame_id = "base_link"
        marker.header.stamp = self.get_clock().now().to_msg()
        marker.ns = "my_namespace"
        marker.id = 0
        marker.type = Marker.SPHERE
        marker.action = Marker.ADD

        # 위치
        marker.pose.position.x = x
        marker.pose.position.y = y
        marker.pose.position.z = z
        marker.pose.orientation.x = 0.0
        marker.pose.orientation.y = 0.0
        marker.pose.orientation.z = 0.0
        marker.pose.orientation.w = 1.0

        # 크기
        marker.scale.x = 0.05
        marker.scale.y = 0.05
        marker.scale.z = 0.05

        # 색상 (빨간색)
        marker.color.r = 1.0
        marker.color.g = 0.0
        marker.color.b = 0.0
        marker.color.a = 1.0

        self.publisher.publish(marker)
        self.get_logger().info(f"마커를 보냈습니다: x={x:.3f}, y={y:.3f}, z={z:.3f}")


def main(args=None):
    rclpy.init(args=args)
    node = MarkerPublisher()

    try:
        while rclpy.ok():
            try:
                # 사용자 입력 받기
                x_str = input("x 좌표를 입력하세요: ")
                y_str = input("y 좌표를 입력하세요: ")
                z_str = input("z 좌표를 입력하세요: ")

                x = float(x_str)
                y = float(y_str)
                z = float(z_str)

                # 마커 발행
                node.publish_marker(x, y, z)

            except ValueError:
                print("잘못된 숫자 형식입니다. 다시 입력하세요.")

    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
