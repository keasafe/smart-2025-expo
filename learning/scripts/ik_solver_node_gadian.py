#!/usr/bin/env python3
import rclpy
from rclpy.node import Node

import math
import time
from geometry_msgs.msg import PoseStamped, Pose
from moveit_msgs.action import MoveGroup
from moveit_msgs.msg import Constraints, PositionConstraint, OrientationConstraint
from shape_msgs.msg import SolidPrimitive
from rclpy.action import ActionClient


def rpy_to_quaternion(roll, pitch, yaw):
    qx = math.sin(roll/2) * math.cos(pitch/2) * math.cos(yaw/2) - math.cos(roll/2) * math.sin(pitch/2) * math.sin(yaw/2)
    qy = math.cos(roll/2) * math.sin(pitch/2) * math.cos(yaw/2) + math.sin(roll/2) * math.cos(pitch/2) * math.sin(yaw/2)
    qz = math.cos(roll/2) * math.cos(pitch/2) * math.sin(yaw/2) - math.sin(roll/2) * math.cos(pitch/2) * math.cos(yaw/2)
    qw = math.cos(roll/2) * math.cos(pitch/2) * math.cos(yaw/2) + math.sin(roll/2) * math.sin(pitch/2) * math.sin(yaw/2)
    return qx, qy, qz, qw


class GadianRRTPlanner(Node):
    def __init__(self):
        super().__init__('gadian_rrt_planner')

        # MoveGroup ActionClient
        self.move_group_client = ActionClient(self, MoveGroup, '/move_action')
        while not self.move_group_client.wait_for_server(timeout_sec=1.0):
            self.get_logger().info('/move_action 서버 대기 중...')

    def plan_and_execute(self, x, y, z):
        pose = PoseStamped()
        pose.header.frame_id = 'base_link'
        pose.pose.position.x = x
        pose.pose.position.y = y
        pose.pose.position.z = z

        qx, qy, qz, qw = rpy_to_quaternion(0.0, 0.0, 0.0)
        pose.pose.orientation.x = qx
        pose.pose.orientation.y = qy
        pose.pose.orientation.z = qz
        pose.pose.orientation.w = qw

        goal_msg = MoveGroup.Goal()
        goal_msg.request.group_name = "arm"
        goal_msg.request.planner_id = "RRTConnectkConfigDefault"
        goal_msg.request.num_planning_attempts = 3
        goal_msg.request.allowed_planning_time = 10.0
        goal_msg.request.max_velocity_scaling_factor = 0.2
        goal_msg.request.max_acceleration_scaling_factor = 0.2

        constraints = Constraints()
        constraints.name = "goal_constraints"

        pos_constraint = PositionConstraint()
        pos_constraint.header.frame_id = 'base_link'
        pos_constraint.link_name = 'wrist_Link2'  # 엔드이펙터 링크
        pos_constraint.target_point_offset.x = 0.0
        pos_constraint.target_point_offset.y = 0.0
        pos_constraint.target_point_offset.z = 0.0
        pos_constraint.constraint_region.primitives = [SolidPrimitive(
            type=SolidPrimitive.BOX,
            dimensions=[0.01, 0.01, 0.01]
        )]
        pos_constraint.constraint_region.primitive_poses = [pose.pose]
        pos_constraint.weight = 1.0

        orientation_constraint = OrientationConstraint()
        orientation_constraint.header.frame_id = 'base_link'
        orientation_constraint.link_name = 'wrist_Link2'
        orientation_constraint.orientation = pose.pose.orientation
        orientation_constraint.absolute_x_axis_tolerance = 0.1
        orientation_constraint.absolute_y_axis_tolerance = 0.1
        orientation_constraint.absolute_z_axis_tolerance = 3.14
        orientation_constraint.weight = 1.0

        constraints.position_constraints.append(pos_constraint)
        constraints.orientation_constraints.append(orientation_constraint)
        goal_msg.request.goal_constraints.append(constraints)

        self.get_logger().info("목표 전송 중...")
        send_goal_future = self.move_group_client.send_goal_async(goal_msg)
        send_goal_future.add_done_callback(self.goal_response_callback)

    def goal_response_callback(self, future):
        goal_handle = future.result()
        if not goal_handle.accepted:
            self.get_logger().warn("Goal 거부됨!")
            return

        self.get_logger().info("Goal 수락됨, 결과 대기 중...")
        get_result_future = goal_handle.get_result_async()
        get_result_future.add_done_callback(self.get_result_callback)

    def get_result_callback(self, future):
        result = future.result().result
        if result.error_code.val == 1:
            self.get_logger().info("플래닝 및 실행 성공!")
        else:
            self.get_logger().warn(f"실패: error_code={result.error_code.val}")

def main():
    rclpy.init()
    node = GadianRRTPlanner()

    try:
        while rclpy.ok():
            x = float(input("목표 x 좌표 (m): "))
            y = float(input("목표 y 좌표 (m): "))
            z = float(input("목표 z 좌표 (m): "))
            node.plan_and_execute(x, y, z)
            time.sleep(1.0)  # 연속 입력 방지
    except KeyboardInterrupt:
        pass

    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
