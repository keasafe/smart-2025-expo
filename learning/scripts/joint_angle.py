#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from pymoveit2 import MoveIt2
from rclpy.duration import Duration


class JointAngleExecutor(Node):
    def __init__(self):
        super().__init__('joint_angle_executor')

        self.joint_names = [
            "shoulder_joint1",
            "shoulder_joint2",
            "arm_joint",
            "wrist_joint1",
            "wrist_joint2",
            "gripper_joint"
        ]

        self.moveit2 = MoveIt2(
            node=self,
            joint_names=self.joint_names,
            base_link_name="base_link",
            end_effector_name="end_effector",  
            group_name="arm",
            execute_via_moveit=True
        )

        self.run()

    def run(self):
        target_positions = []
        for name in self.joint_names:
            try:
                angle = float(input(f"{name} (rad): "))
                target_positions.append(angle)
            except ValueError:
                self.get_logger().error(" 잘못된 입력입니다. 숫자를 입력해주세요.")
                return

        success = self.moveit2.move_to_configuration(target_positions)

        if success:
            self.get_logger().info(" 움직임 성공!")
        else:
            self.get_logger().error(" 움직임 실패!")


def main():
    rclpy.init()
    node = JointAngleExecutor()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()

