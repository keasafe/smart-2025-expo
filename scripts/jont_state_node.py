#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
import math

class JointStatePublisher(Node):
    def __init__(self):
        super().__init__('joint_state_publisher')

        # 퍼블리셔 생성
        self.publisher_ = self.create_publisher(JointState, '/joint_states', 10)

        # 퍼블리시 주기 (0.1초마다)
        timer_period = 0.1
        self.timer = self.create_timer(timer_period, self.timer_callback)

        self.get_logger().info('JointStatePublisher 노드 시작됨.')

        # SRDF 그룹에 맞춘 조인트 이름들 (좌/우 팔)
        self.left_arm_joints = [
            'L_shoulder_joint1',
            'L_shoulder_joint2',
            'L_elbow_joint',
            'L_arm_joint',
            'L_wrist_joint1',
            'L_wrist_joint2',
            'L_end_joint'
        ]

        self.right_arm_joints = [
            'R_shoulder_link1',   # URDF에 따라 'R_shoulder_joint1'일 수도 있음
            'R_shoulder_joint2',
            'R_elbow_joint',
            'R_arm_joint',
            'R_wrist_joint1',
            'R_wrist_joint2',
            'R_end_joint'
        ]

        # 전체 퍼블리시 대상 조인트 목록
        self.joint_names = self.left_arm_joints + self.right_arm_joints

        # 움직임을 표현할 각도
        self.angle = 0.0

    def timer_callback(self):
        msg = JointState()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.name = self.joint_names

        positions = []
        for idx, name in enumerate(self.joint_names):
            # end-effector와 같이 보통 고정/더미 역할인 엔드 조인트는 0.0으로 고정
            if 'end' in name.lower():
                positions.append(0.0)
            else:
                positions.append(math.sin(self.angle + idx * 0.1))

        msg.position = positions
        msg.velocity = [0.0] * len(self.joint_names)
        msg.effort = [0.0] * len(self.joint_names)

        self.publisher_.publish(msg)

        self.get_logger().info(
            f'퍼블리시: {["{:.2f}".format(p) for p in msg.position]}'
        )

        self.angle += 0.05

def main(args=None):
    rclpy.init(args=args)
    node = JointStatePublisher()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
