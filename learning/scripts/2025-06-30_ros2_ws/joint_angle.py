#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from pymoveit2 import MoveIt2
from rclpy.duration import Duration


class JointAngleExecutor(Node):
    def __init__(self):
        super().__init__('joint_angle_executor')

        # SRDF에 맞춘 관절 이름 (gripper 제외)
        self.joint_names = [
            "shoulder_joint",
            "arm_joint1",
            "arm_joint2",
            "arm_joint3",
            "wrist_joint1",
            "wrist_joint2"
        ]

        # MoveIt2 인터페이스 초기화
        self.moveit2 = MoveIt2(
            node=self,
            joint_names=self.joint_names,
            base_link_name="base_link",
            end_effector_name="wrist_Link2",  # SRDF 기준
            group_name="arm",
            execute_via_moveit=True
        )

        self.get_logger().info("✅ JointAngleExecutor 노드가 시작되었습니다.")
        self.run()

    def run(self):
        target_positions = []
        for name in self.joint_names:
            try:
                angle = float(input(f"{name} (rad): "))
                target_positions.append(angle)
            except ValueError:
                self.get_logger().error("❌ 잘못된 입력입니다. 숫자를 입력해주세요.")
                return

        self.get_logger().info("🎯 목표 각도 전송 중...")
        success = self.moveit2.move_to_configuration(target_positions)

        if success:
            self.get_logger().info("✅ 움직임 성공!")
        else:
            self.get_logger().error("❌ 움직임 실패!")


def main():
    rclpy.init()
    node = JointAngleExecutor()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()

