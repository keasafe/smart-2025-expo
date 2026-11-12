import rclpy
from rclpy.node import Node

from tf2_ros import Buffer, TransformListener
from geometry_msgs.msg import TransformStamped
import time

class EndEffectorPosePrinter(Node):
    def __init__(self):
        super().__init__('ee_pose_printer_node')

        # tf2 buffer + listener 생성
        self.tf_buffer = Buffer()
        self.tf_listener = TransformListener(self.tf_buffer, self)

        # 3초마다 출력
        self.timer = self.create_timer(3.0, self.timer_callback)

    def timer_callback(self):
        try:
            # base_link → wrist_Link2 사이의 transform 조회
            trans = self.tf_buffer.lookup_transform(
                'base_link',
                'end_link',   # 수정된 부분
                rclpy.time.Time())

            # 위치 출력
            x = trans.transform.translation.x
            y = trans.transform.translation.y
            z = trans.transform.translation.z

            # orientation 출력 (quaternion)
            qx = trans.transform.rotation.x
            qy = trans.transform.rotation.y
            qz = trans.transform.rotation.z
            qw = trans.transform.rotation.w

            self.get_logger().info(f'End Effector Position: x={x:.3f}, y={y:.3f}, z={z:.3f}')
            self.get_logger().info(f'End Effector Orientation (quaternion): x={qx:.3f}, y={qy:.3f}, z={qz:.3f}, w={qw:.3f}')

        except Exception as e:
            self.get_logger().warn(f'Could not transform: {e}')

def main(args=None):
    rclpy.init(args=args)
    node = EndEffectorPosePrinter()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass

    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()

