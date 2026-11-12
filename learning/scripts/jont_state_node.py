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

        # arm + wrist 조인트만
        self.joint_names = [
            'fixed_frame',
            'shoulder_joint',
            'arm_joint1',
            'arm_joint2',
            'arm_joint3',
            'wrist_joint1',
            'wrist_joint2'
        ]

        # 움직임을 표현할 각도
        self.angle = 0.0

    def timer_callback(self):
        msg = JointState()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.name = self.joint_names

        positions = []
        for idx, name in enumerate(self.joint_names):
            if "fixed" in name:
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

