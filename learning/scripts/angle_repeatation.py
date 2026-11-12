import rclpy
from rclpy.node import Node
from pymoveit2 import MoveIt2
from rclpy.duration import Duration
import time


class JointAngleExecutor(Node):
    def __init__(self):
        super().__init__('joint_angle_executor')

        # SRDF에 정의된 그룹의 관절 이름 순서
        self.joint_names = [
            "shoulder_joint",
            "arm_joint1",
            "arm_joint2",
            "arm_joint3",
            "wrist_joint",
            "gripper_joint"
        ]

        # MoveIt2 인터페이스 초기화
        self.moveit2 = MoveIt2(
            node=self,
            joint_names=self.joint_names,
            base_link_name="base_link",
            end_effector_name="wrist_Link",  
            group_name="arm",
            use_move_group_action=True  
        )

        self.get_logger().info("JointAngleExecutor 노드가 시작되었습니다.")
        self.timer = self.create_timer(4.0, self.run_cycle) 
        self.current_index = 0

        self.goal_positions = [
            [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],  # 첫 번째 자세
            [-0.15, -0.6, 1.2, 1.6, -1.0, 0.3]  # 두 번째 자세
        ]

    def run_cycle(self):
        # 현재 목표 각도 출력
        target = self.goal_positions[self.current_index]
        self.get_logger().info(f" 목표 자세 #{self.current_index + 1} 실행 중: {target}")

        # 계획 및 실행
        success = self.moveit2.move_to_configuration(target)

        

        # 다음으로 전환
        self.current_index = (self.current_index + 1) % len(self.goal_positions)


def main():
    rclpy.init()
    node = JointAngleExecutor()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()

