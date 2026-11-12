#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from moveit_msgs.msg import CollisionObject
from shape_msgs.msg import SolidPrimitive
from geometry_msgs.msg import Pose

class CollisionPublisher(Node):
    def __init__(self):
        super().__init__('collision_publisher')
        # MoveIt이 기본적으로 구독하는 토픽
        self.publisher = self.create_publisher(CollisionObject, '/collision_object', 10)

    def publish_collision(self, x: float, y: float, z: float):
        obj = CollisionObject()
        obj.header.frame_id = "base_link"
        obj.header.stamp = self.get_clock().now().to_msg()
        obj.id = "user_box"   # 같은 id로 다시 보내면 업데이트됨

        # 박스 모양
        box = SolidPrimitive()
        box.type = SolidPrimitive.BOX
        box.dimensions = [0.5, 0.3, 0.7]  # x, y, z 크기(m)

        # 위치
        pose = Pose()
        pose.position.x = x
        pose.position.y = y
        pose.position.z = z
        pose.orientation.w = 1.0

        # 메시지 조립
        obj.primitives.append(box)
        obj.primitive_poses.append(pose)
        obj.operation = CollisionObject.ADD

        self.publisher.publish(obj)
        self.get_logger().info(f"CollisionObject 보냈습니다: x={x:.3f}, y={y:.3f}, z={z:.3f}")

def main(args=None):
    rclpy.init(args=args)
    node = CollisionPublisher()

    try:
        while rclpy.ok():
            try:
                # 사용자 입력
                x_str = input("x 좌표를 입력하세요: ")
                y_str = input("y 좌표를 입력하세요: ")
                z_str = input("z 좌표를 입력하세요: ")

                x = float(0.0)
                y = float(-0.3)
                z = float(0.2)

                # Collision Object 발행
                node.publish_collision(x, y, z)

            except ValueError:
                print("잘못된 숫자 형식입니다. 다시 입력하세요.")

    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
