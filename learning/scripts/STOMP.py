#!/usr/bin/env python3
import rclpy
from rclpy.node import Node

import math
import time
from geometry_msgs.msg import Pose
from moveit_msgs.action import MoveGroup
from moveit_msgs.msg import MotionPlanRequest, Constraints, PositionConstraint
from rclpy.action import ActionClient
from shape_msgs.msg import SolidPrimitive
from geometry_msgs.msg import PoseStamped

def rpy_to_quaternion(roll, pitch, yaw):
    qx = math.sin(roll/2) * math.cos(pitch/2) * math.cos(yaw/2) - math.cos(roll/2) * math.sin(pitch/2) * math.sin(yaw/2)
    qy = math.cos(roll/2) * math.sin(pitch/2) * math.cos(yaw/2) + math.sin(roll/2) * math.cos(pitch/2) * math.sin(yaw/2)
    qz = math.cos(roll/2) * math.cos(pitch/2) * math.sin(yaw/2) - math.sin(roll/2) * math.sin(pitch/2) * math.cos(yaw/2)
    qw = math.cos(roll/2) * math.cos(pitch/2) * math.cos(yaw/2) + math.sin(roll/2) * math.sin(pitch/2) * math.sin(yaw/2)
    return qx, qy, qz, qw


class UserInputRRTPlanner(Node):
    def __init__(self):
        super().__init__('user_input_rrt_planner')
        self.move_group_client = ActionClient(self, MoveGroup, '/move_action')

        while not self.move_group_client.wait_for_server(timeout_sec=1.0):
            self.get_logger().info('/move_action 서버 대기 중...')

        self.joint_names = [
            "shoulder_joint",
            "arm_joint1",
            "arm_joint2",
            "arm_joint3",
            "wrist_joint1",
            "wrist_joint2"
        ]

    def move_to_pose(self, x, y, z):
        goal = MoveGroup.Goal()
        goal.request.group_name = "arm"
        goal.request.pipeline_id = "ompl"
        goal.request.planner_id = "RRTConnectkConfigDefault"
        goal.request.allowed_planning_time = 5.0
        goal.request.max_velocity_scaling_factor = 0.3
        goal.request.max_acceleration_scaling_factor = 0.3
        goal.request.num_planning_attempts = 5

        pose = PoseStamped()
        pose.header.frame_id = "base_link"
        pose.pose.position.x = x
        pose.pose.position.y = y
        pose.pose.position.z = z

        qx, qy, qz, qw = rpy_to_quaternion(0, 0, 0)
        pose.pose.orientation.x = qx
        pose.pose.orientation.y = qy
        pose.pose.orientation.z = qz
        pose.pose.orientation.w = qw

        pos_constraint = PositionConstraint()
        pos_constraint.header.frame_id = "base_link"
        pos_constraint.link_name = "wrist_Link2"  # IK 해상도가 가능한 마지막 링크 이름 사용
        pos_constraint.target_point_offset.x = 0.0
        pos_constraint.target_point_offset.y = 0.0
        pos_constraint.target_point_offset.z = 0.0
        pos_constraint.constraint_region.primitives.append(SolidPrimitive(
            type=SolidPrimitive.BOX, dimensions=[0.001, 0.001, 0.001]
        ))
        pos_constraint.constraint_region.primitive_poses.append(pose.pose)
        pos_constraint.weight = 1.0

        constraints = Constraints()
        constraints.position_constraints.append(pos_constraint)

        goal.request.goal_constraints.append(constraints)

        self.get_logger().info(f"RRTConnect 이동 요청: x={x:.3f}, y={y:.3f}, z={z:.3f}")
        future = self.move_group_client.send_goal_async(goal)
        future.add_done_callback(self.goal_response_callback)

    def goal_response_callback(self, future):
        goal_handle = future.result()
        if not goal_handle.accepted:
            self.get_logger().warn("Goal 거부됨.")
            return
        self.get_logger().info("Goal 수락됨. 실행 중...")
        result_future = goal_handle.get_result_async()
        result_future.add_done_callback(self.result_callback)

    def result_callback(self, future):
        result = future.result().result
        if result.error_code.val == 1:
            self.get_logger().info("플래닝 및 실행 성공!")
        else:
            self.get_logger().warn(f"실패 - error_code={result.error_code.val}")


def main():
    rclpy.init()
    node = UserInputRRTPlanner()

    try:
        while rclpy.ok():
            x = float(input("목표 x 좌표 (m): "))
            y = float(input("목표 y 좌표 (m): "))
            z = float(input("목표 z 좌표 (m): "))
            node.move_to_pose(x, y, z)
            time.sleep(1.0)
    except KeyboardInterrupt:
        pass

    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()

