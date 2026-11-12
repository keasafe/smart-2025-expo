#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from rclpy.duration import Duration
from rclpy.time import Time

from tf2_ros import Buffer, TransformListener, LookupException, ConnectivityException, ExtrapolationException

# ===== 필요에 맞게 수정 =====
BASE_FRAME_CANDIDATES = ["base_link", "world", "map"]   # TF 루트 후보
LEFT_EE_LINK  = "L_end_link"    # SRDF에 정의된 왼팔 EE 링크명
RIGHT_EE_LINK = "R_end_link"    # SRDF에 정의된 오른팔 EE 링크명
LOOKUP_TIMEOUT_SEC = 0.8        # TF 조회 타임아웃
TOTAL_WAIT_SEC = 2.0            # 전체 대기 시간(토픽 늦게 뜰 때)
# ===========================

class DualEEPoseOnce(Node):
    def __init__(self):
        super().__init__("ee_pose_once")

        # tf2 buffer + listener
        self.tf_buffer = Buffer()
        self.tf_listener = TransformListener(self.tf_buffer, self)

    def _try_lookup(self, base_frame: str, target_link: str):
        try:
            tf = self.tf_buffer.lookup_transform(
                base_frame, target_link, Time(), timeout=Duration(seconds=LOOKUP_TIMEOUT_SEC)
            )
            t = tf.transform.translation
            r = tf.transform.rotation
            return (t.x, t.y, t.z), (r.x, r.y, r.z, r.w)
        except (LookupException, ConnectivityException, ExtrapolationException) as e:
            return None, None

    def _detect_base_frame(self) -> str:
        # 후보 프레임들 중에서, 둘 중 하나 EE로 TF가 되는 첫 프레임 선택
        for bf in BASE_FRAME_CANDIDATES:
            pL, _ = self._try_lookup(bf, LEFT_EE_LINK)
            pR, _ = self._try_lookup(bf, RIGHT_EE_LINK)
            if pL or pR:
                return bf
        # 모두 실패하면 첫 후보 반환
        return BASE_FRAME_CANDIDATES[0]

    def run_once(self):
        base_frame = self._detect_base_frame()
        self.get_logger().info(f"기준 프레임(base_frame): {base_frame}")

        # TF가 늦게 뜰 수 있으니 TOTAL_WAIT_SEC 동안 재시도
        end_time = self.get_clock().now() + Duration(seconds=TOTAL_WAIT_SEC)
        left_pos = left_quat = right_pos = right_quat = None

        while rclpy.ok() and self.get_clock().now() < end_time:
            if left_pos is None:
                left_pos, left_quat = self._try_lookup(base_frame, LEFT_EE_LINK)
            if right_pos is None:
                right_pos, right_quat = self._try_lookup(base_frame, RIGHT_EE_LINK)

            if left_pos or right_pos:
                break
            rclpy.spin_once(self, timeout_sec=0.05)

        # 로그 한 번만 출력
        if left_pos:
            self.get_logger().info(
                f"[LEFT] {LEFT_EE_LINK} @ {base_frame}: "
                f"x={left_pos[0]:.3f}, y={left_pos[1]:.3f}, z={left_pos[2]:.3f}"
            )
        else:
            self.get_logger().warn(f"[LEFT] {LEFT_EE_LINK} 변환을 얻지 못했습니다.")

        if right_pos:
            self.get_logger().info(
                f"[RIGHT] {RIGHT_EE_LINK} @ {base_frame}: "
                f"x={right_pos[0]:.3f}, y={right_pos[1]:.3f}, z={right_pos[2]:.3f}"
            )
        else:
            self.get_logger().warn(f"[RIGHT] {RIGHT_EE_LINK} 변환을 얻지 못했습니다.")

def main(args=None):
    rclpy.init(args=args)
    node = DualEEPoseOnce()
    try:
        # 한 번만 수행 후 종료
        node.run_once()
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == "__main__":
    main()
