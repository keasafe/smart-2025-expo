import rclpy
from rclpy.node import Node

from std_msgs.msg import Header
from visualization_msgs.msg import Marker

import pyrealsense2 as rs
import numpy as np
from ultralytics import YOLO
import cv2


class YoloRealsenseMarkerNode(Node):
    def __init__(self):
        super().__init__('yolo_realsense_marker_node')

        # YOLO 모델
        self.get_logger().info("Loading YOLO model...")
        self.model = YOLO('/home/dohyeon/yolov10-env/runs/detect/train3/weights/best.pt')

        # RealSense 초기화
        self.pipeline = rs.pipeline()
        config = rs.config()
        config.enable_stream(rs.stream.depth, 640, 480, rs.format.z16, 30)
        config.enable_stream(rs.stream.color, 640, 480, rs.format.bgr8, 30)
        self.profile = self.pipeline.start(config)

        self.depth_sensor = self.profile.get_device().first_depth_sensor()
        self.depth_scale = self.depth_sensor.get_depth_scale()
        self.align = rs.align(rs.stream.color)

        self.depth_intrinsics = self.profile.get_stream(rs.stream.depth).as_video_stream_profile().get_intrinsics()

        # Publisher
        self.marker_pub = self.create_publisher(Marker, 'baseball_marker', 10)

        # Timer
        self.timer = self.create_timer(1.0 / 10.0, self.timer_callback)  # 10Hz

    def timer_callback(self):
        frames = self.pipeline.wait_for_frames()
        aligned_frames = self.align.process(frames)
        depth_frame = aligned_frames.get_depth_frame()
        color_frame = aligned_frames.get_color_frame()

        if not depth_frame or not color_frame:
            return

        color_image = np.asanyarray(color_frame.get_data())

        results = self.model.predict(
            source=color_image,
            conf=0.75,
            show=False,
            verbose=False
        )

        # YOLO 결과 Overlay
        annotated_frame = results[0].plot()

        # Marker 생성 및 Overlay에 3D 좌표 표시
        for i, box in enumerate(results[0].boxes):
            x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
            cx = int((x1 + x2) / 2)
            cy = int((y1 + y2) / 2)

            depth_value = depth_frame.get_distance(cx, cy)
            point_3d = rs.rs2_deproject_pixel_to_point(
                self.depth_intrinsics,
                [cx, cy],
                depth_value
            )

            # Marker 퍼블리시
            marker = Marker()
            marker.header = Header()
            marker.header.frame_id = "camera_link"
            marker.header.stamp = self.get_clock().now().to_msg()

            marker.ns = "baseball"
            marker.id = i
            marker.type = Marker.SPHERE
            marker.action = Marker.ADD
            marker.pose.position.x = point_3d[0]
            marker.pose.position.y = point_3d[1]
            marker.pose.position.z = point_3d[2]
            marker.pose.orientation.w = 1.0
            marker.scale.x = 0.05
            marker.scale.y = 0.05
            marker.scale.z = 0.05
            marker.color.r = 1.0
            marker.color.g = 0.0
            marker.color.b = 0.0
            marker.color.a = 1.0

            self.marker_pub.publish(marker)

            # 화면에 3D 좌표 오버레이
            cv2.putText(
                annotated_frame,
                f"X:{point_3d[0]:.2f} Y:{point_3d[1]:.2f} Z:{point_3d[2]:.2f}",
                (cx, cy - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (0, 255, 0),
                2
            )

        # OpenCV 창 표시
        cv2.imshow('YOLO Detection with Depth', annotated_frame)

        key = cv2.waitKey(1)
        if key == 27 or key == ord('q'):
            self.get_logger().info("Exiting...")
            rclpy.shutdown()

def main(args=None):
    rclpy.init(args=args)
    node = YoloRealsenseMarkerNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.pipeline.stop()
        cv2.destroyAllWindows()
        node.destroy_node()
        rclpy.shutdown()

