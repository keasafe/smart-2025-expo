#!/usr/bin/env python3
# ROS 2 Humble + MoveIt2
# 방법 B: MoveGroup 액션 요청에 "조인트 목표 + 속도/가속도 스케일"을 코드에서 고정 설정

import math
from typing import List, Optional

import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient

from moveit_msgs.action import MoveGroup
from moveit_msgs.msg import (
    MotionPlanRequest,
    Constraints,
    JointConstraint,
    MoveItErrorCodes,
)

PLANNER_ID = "RRTConnectkConfigDefault"
PIPELINE_ID = "ompl"
PLANNING_TIME = 10.0
PLANNING_ATTEMPTS = 3
JOINT_TOL_RAD = math.radians(0.5)   # 각 조인트 목표 허용 오차

JOINT_GROUPS = {
    "left_arm": [
        "L_shoulder_joint1",
        "L_shoulder_joint2",
        "L_elbow_joint",
        "L_arm_joint",
        "L_wrist_joint1",
        "L_wrist_joint2",
    ],
    "right_arm": [
        "R_shoulder_joint1",
        "R_shoulder_joint2",
        "R_elbow_joint",
        "R_arm_joint",
        "R_wrist_joint1",
        "R_wrist_joint2",
    ],
}


class JointSpaceMoveGroupExecutor(Node):
    def __init__(self):
        super().__init__("joint_space_movegroup_executor")

        self.client = ActionClient(self, MoveGroup, "/move_action")
        self.get_logger().info("MoveGroup 액션 서버 연결 대기 중...")
        while not self.client.wait_for_server(timeout_sec=1.0):
            self.get_logger().info("... /move_action 준비 대기")
        self.get_logger().info("MoveGroup 액션 서버 연결됨.")

    def select_arm(self) -> Optional[str]:
        print("\n=== 팔 선택 ===")
        print("[L] left_arm  /  [R] right_arm  /  [Q] 종료")
        choice = input("선택: ").strip().lower()
        if choice == "l":
            return "left_arm"
        if choice == "r":
            return "right_arm"
        if choice == "q":
            return None
        print("잘못된 입력입니다. L / R / Q 중에서 선택하세요.")
        return self.select_arm()

    def ask_joint_targets_deg(self, joint_names: List[str]) -> Optional[List[float]]:
        print("\n=== 관절 각도 입력 (deg) ===")
        print("조인트 순서:", ", ".join(joint_names))
        print("힌트: 잘못 입력하면 'q' 입력으로 취소할 수 있습니다.")
        targets_rad: List[float] = []
        for name in joint_names:
            raw = input(f"{name} (deg): ").strip()
            if raw.lower() == "q":
                print("입력을 취소했습니다.")
                return None
            try:
                deg = float(raw)
                rad = math.radians(deg)
            except ValueError:
                print("잘못된 입력입니다. 숫자를 입력하거나 'q'로 취소하세요.")
                return None
            targets_rad.append(rad)
        return targets_rad

    def build_goal_joint(self,
                         group_name: str,
                         joint_names: List[str],
                         target_positions_rad: List[float],
                         plan_only: bool = False) -> MoveGroup.Goal:
        goal = MoveGroup.Goal()
        req: MotionPlanRequest = goal.request

        req.group_name = group_name
        req.pipeline_id = PIPELINE_ID
        req.planner_id = PLANNER_ID
        req.allowed_planning_time = PLANNING_TIME
        req.num_planning_attempts = PLANNING_ATTEMPTS

        # 가속도,속도 설정
        req.max_velocity_scaling_factor = 0.3
        req.max_acceleration_scaling_factor = 0.3

        # 현재 로봇 상태에서 시작
        req.start_state.is_diff = True

        # Joint goal 제약 구성
        jcs: List[JointConstraint] = []
        for name, pos in zip(joint_names, target_positions_rad):
            jc = JointConstraint()
            jc.joint_name = name
            jc.position = float(pos)
            jc.tolerance_above = JOINT_TOL_RAD
            jc.tolerance_below = JOINT_TOL_RAD
            jc.weight = 1.0
            jcs.append(jc)

        cnst = Constraints()
        cnst.name = "joint_goal"
        cnst.joint_constraints = jcs
        req.goal_constraints = [cnst]

        goal.planning_options.plan_only = bool(plan_only)
        return goal

    def send_and_wait(self, goal: MoveGroup.Goal) -> bool:
        send_future = self.client.send_goal_async(goal)
        rclpy.spin_until_future_complete(self, send_future)
        gh = send_future.result()
        if gh is None or not gh.accepted:
            self.get_logger().warn("목표가 거부되었거나 GoalHandle 획득 실패")
            return False

        res_future = gh.get_result_async()
        rclpy.spin_until_future_complete(self, res_future)
        res_wrap = res_future.result()
        if res_wrap is None:
            self.get_logger().warn("결과 수신 실패")
            return False

        code = res_wrap.result.error_code.val
        if code == MoveItErrorCodes.SUCCESS:
            self.get_logger().info("플래닝/실행 성공")
            return True
        else:
            self.get_logger().warn(f"실패: MoveItErrorCodes={code}")
            return False

    def run(self):
        while rclpy.ok():
            arm = self.select_arm()
            if arm is None:
                self.get_logger().info("프로그램 종료")
                break

            if arm not in JOINT_GROUPS:
                self.get_logger().error(f"알 수 없는 그룹: {arm}")
                continue

            joint_names = JOINT_GROUPS[arm]
            targets = self.ask_joint_targets_deg(joint_names)
            if targets is None:
                continue

            targets_deg = [math.degrees(r) for r in targets]
            self.get_logger().info(
                f"[{arm}] 목표(deg): " +
                ", ".join(f"{n}={v:.2f}°" for n, v in zip(joint_names, targets_deg))
            )

            goal = self.build_goal_joint(
                group_name=arm,
                joint_names=joint_names,
                target_positions_rad=targets,
                plan_only=False,
            )
            ok = self.send_and_wait(goal)
            if not ok:
                self.get_logger().warn("실패. 파라미터/충돌/도달범위 등을 점검하세요.")

            again = input("\n계속하시겠습니까? (y=계속 / 기타=종료): ").strip().lower()
            if again != "y":
                self.get_logger().info("프로그램 종료")
                break


def main():
    rclpy.init()
    node = JointSpaceMoveGroupExecutor()
    try:
        node.run()
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
