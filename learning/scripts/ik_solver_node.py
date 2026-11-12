import sys
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped

from pymoveit2 import MoveIt2

class IKMover(Node):
    def __init__(self):
        super().__init__("ik_mover_node")

        self.joint_names = [
            "shoulder_joint",
            "arm_joint1",
            "arm_joint2",
            "arm_joint3",
            "wrist_joint",
            "gripper_joint"
        ]

        self.moveit2 = MoveIt2(
            node=self,
            joint_names=self.joint_names,
            base_link_name="base_link",
            end_effector_name="gripper_Link",
            group_name="arm"
        )

    def move_to_pose(self, x, y, z):
        target_pose = PoseStamped()
        target_pose.header.frame_id = "base_link"
        target_pose.header.stamp = self.get_clock().now().to_msg()

        target_pose.pose.position.x = x
        target_pose.pose.position.y = y
        target_pose.pose.position.z = z

        target_pose.pose.orientation.x = 0.0
        target_pose.pose.orientation.y = 0.0
        target_pose.pose.orientation.z = 0.0
        target_pose.pose.orientation.w = 1.0

        self.get_logger().info(f"목표 pose: x={x}, y={y}, z={z}")

        self.moveit2.move_to_pose(target_pose)
        self.moveit2.wait_until_executed()

        # 현재 joint angles 출력 (수정된 부분)
#        current_joint_positions = self.moveit2.joint_positions
#        for name, pos in zip(self.joint_names, current_joint_positions):
#            self.get_logger().info(f"{name}: {pos:.4f} rad")

def main(args=None):
    rclpy.init(args=args)
    node = IKMover()

    try:
        x = float(input("목표 x 좌표 (m): "))
        y = float(input("목표 y 좌표 (m): "))
        z = float(input("목표 z 좌표 (m): "))

        node.move_to_pose(x, y, z)

    except KeyboardInterrupt:
        pass
    except Exception as e:
        node.get_logger().error(f"오류 발생: {e}")

    node.destroy_node()
    rclpy.shutdown()

if __name__ == "__main__":
    main()

