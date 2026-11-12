#!/usr/bin/env python3
import rclpy
from rclpy.node import Node

import math
from geometry_msgs.msg import PoseStamped, Quaternion
from moveit_msgs.srv import GetPositionIK
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint
from sensor_msgs.msg import JointState

def rpy_to_quaternion(roll, pitch, yaw):
    qx = math.sin(roll/2) * math.cos(pitch/2) * math.cos(yaw/2) - math.cos(roll/2) * math.sin(pitch/2) * math.sin(yaw/2)
    qy = math.cos(roll/2) * math.sin(pitch/2) * math.cos(yaw/2) + math.sin(roll/2) * math.cos(pitch/2) * math.sin(yaw/2)
    qz = math.cos(roll/2) * math.cos(pitch/2) * math.sin(yaw/2) - math.sin(roll/2) * math.sin(pitch/2) * math.cos(yaw/2)
    qw = math.cos(roll/2) * math.cos(pitch/2) * math.cos(yaw/2) + math.sin(roll/2) * math.sin(pitch/2) * math.sin(yaw/2)

    quat = Quaternion()
    quat.x = qx
    quat.y = qy
    quat.z = qz
    quat.w = qw
    return quat

class UserInputIKExecutor(Node):
    def __init__(self):
        super().__init__('user_input_ik_executor')

        self.joint_names = [
            "shoulder_joint",
            "arm_joint1",
            "arm_joint2",
            "arm_joint3",
            "wrist_joint1",
            "wrist_joint2"
        ]

        self.current_joint_state = JointState()
        self.joint_state_ready = False

        self.ik_client = self.create_client(GetPositionIK, '/compute_ik')
        while not self.ik_client.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('/compute_ik 서비스 대기 중...')

        self.trajectory_pub = self.create_publisher(JointTrajectory, '/arm_controller/joint_trajectory', 10)

        self.create_subscription(JointState, '/joint_states', self.joint_state_callback, 10)

    def joint_state_callback(self, msg):
        self.current_joint_state = msg
        self.joint_state_ready = True

    def move_to_input_pose(self, x, y, z):
        pose_stamped = PoseStamped()
        pose_stamped.header.frame_id = 'base_link'
        pose_stamped.pose.position.x = x
        pose_stamped.pose.position.y = y
        pose_stamped.pose.position.z = z

        # 수평 orientation 고정 (RPY: 0, pi, 0)
        quat = rpy_to_quaternion(0.0, 0.0, 0.0)
        pose_stamped.pose.orientation = quat

        request = GetPositionIK.Request()
        request.ik_request.group_name = "arm"
        request.ik_request.pose_stamped = pose_stamped
        request.ik_request.timeout.sec = 2
        request.ik_request.avoid_collisions = True

        # seed state를 항상 초기화 (중립 자세)
        request.ik_request.robot_state.joint_state.name = self.joint_names
        request.ik_request.robot_state.joint_state.position = [0.0] * len(self.joint_names)

        self.get_logger().info(
            f"IK 요청: position x={pose_stamped.pose.position.x:.3f}, "
            f"y={pose_stamped.pose.position.y:.3f}, "
            f"z={pose_stamped.pose.position.z:.3f}"
        )

        future = self.ik_client.call_async(request)
        rclpy.spin_until_future_complete(self, future)

        if future.result() is not None and future.result().error_code.val == 1:
            joint_positions = future.result().solution.joint_state.position
            self.get_logger().info("IK 성공! 관절각:")
            for name, angle in zip(future.result().solution.joint_state.name, joint_positions):
                self.get_logger().info(f"  {name}: {angle:.4f}")

            traj_msg = JointTrajectory()
            traj_msg.joint_names = self.joint_names

            point = JointTrajectoryPoint()
            point.positions = [joint_positions[future.result().solution.joint_state.name.index(j)] for j in self.joint_names]
            point.time_from_start.sec = 2

            traj_msg.points.append(point)
            self.trajectory_pub.publish(traj_msg)
            self.get_logger().info("Trajectory 전송 완료!")

        else:
            self.get_logger().warn("IK 실패!")

def main():
    rclpy.init()
    node = UserInputIKExecutor()

    try:
        while rclpy.ok() and not node.joint_state_ready:
            node.get_logger().info("joint_states 수신 대기 중... (대기 중)")
            rclpy.spin_once(node, timeout_sec=0.5)

        node.get_logger().info("joint_states 수신 완료! 사용자 입력 가능.")

        while rclpy.ok():
            x = float(input("목표 x 좌표 (m): "))
            y = float(input("목표 y 좌표 (m): "))
            z = float(input("목표 z 좌표 (m): "))

            node.move_to_input_pose(x, y, z)

    except KeyboardInterrupt:
        pass

    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()

