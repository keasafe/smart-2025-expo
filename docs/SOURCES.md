# SOURCES: 파일별 원본

약어
- **공유** = 팀 공유 Google Drive 폴더 `2025EXPO/`
- **개인** = domon 개인 Google Drive 루트
- **BK** = 개인 Drive `ros2_ws.zip` (2026-07 백업) 안의 `ros2_ws/src/…`
- **로컬** = `/home/dohyeon/ros2_ws/src/…`
- **ros2_ws.zip** = 공유 `프로그래밍/ros2_ws.zip` (2025-06-30, 393 MB). 필요한 파일만 부분 추출했다.

코드는 원본 바이트 그대로이고 수정한 파일은 없다. 날짜는 파일 수정 시각(KST)이다.

## src/ (최종)

| 저장소 경로 | 원본 | 소유 | 수정일 | 비고 |
|---|---|---|---|---|
| `src/BLUE/` | 개인 `BLUE.zip` | domon | 2025-10-15 00:42–00:56 | BK `ros2_ws/src/BLUE/`와 동일. 공유 `프로그래밍/UPPER_PART copy/BLUE/`(팀원 업로드)와는 `urdf/BLUE.urdf` 2줄만 다르다 (history 참고) |
| `src/BLUE_moveit_config/` | 개인 `BLUE_moveit_config.zip` | domon | 2025-10-15 (Setup Assistant 생성 00:51) | 공유 `UPPER_PART copy/BLUE_moveit_config/`와 바이트 동일 (.DS_Store 제외) |

## scripts/

| 저장소 경로 | 원본 | 소유 | 수정일 | 비고 |
|---|---|---|---|---|
| `scripts/ik_solver.py` | BK `ik_solver111.zip` → `ik_solver.py` | domon | 2025-09-03 21:20 | 최신 양팔 IK |
| `scripts/angle_solver.py` | BK `angle_solver111.zip` → `angle_solver.py` | domon | 2025-09-03 21:16 | 개인 `angle_solver.zip`(10:00)보다 최신 |
| `scripts/attention.py` | BK `attention.py` | domon | 2025-10-19 | 2026년에 만든 같은 이름의 32 KB 파일과는 다른 2025 버전 |
| `scripts/hsh_joint_angle.py` | 공유 `프로그래밍/hsh_joint_angle.zip` | domon | 2025-08-26 | |
| `scripts/hsh_joint_angle_backup.py` | BK `hsh_joint_angle_backup.py` | domon | 2025-09-15 | |
| `scripts/viz_marker.py` | BK `viz_marker.py` | domon | 2025-09-04 | CollisionObject 박스 |
| `scripts/manipulatable_area.py` | 로컬 `manipulatable_area.py` | domon | 2025-09-04 | 공유 `프로그래밍/manipulatable_area.py`, BK와 동일 |
| `scripts/end_effecter_coordinate_qtqt03.py` | BK `end_effecter_coordinate_qtqt03.py` | domon | 2025-08-12 | |
| `scripts/jont_state_node.py` | 로컬 `jont_state_node.py` | domon | 2025-08-20 | BK와 동일 |
| `scripts/marker.py` | 로컬 `marker.py` | domon | 2025-07-18 | BK와 동일 |
| `scripts/yolo_marker.py` | 공유 `프로그래밍/yolo_marker.py` | domon | 2025-07-19 | 하드코딩 모델 경로 (README) |
| `scripts/realsense_process.py` | 공유 `프로그래밍/realsense_process.zip` | domon | 2025-08-20 | 팀 프레임워크 모듈 필요 (README) |

## history/

| 저장소 경로 | 원본 | 소유 | 수정일 | 비고 |
|---|---|---|---|---|
| `history/2025-08-19_einspener/einspener/` | 공유 `프로그래밍/0819/einspener/` | domon | 2025-08-19 | |
| `history/2025-08-19_einspener/einspener_moveit_config/` | 공유 `프로그래밍/0819/einspener_moveit_config/` | domon | 2025-08-19 (생성 16:09) | |
| `history/2025-08-19_einspener/scripts/ik_solver_node_qtqt03.py` | 공유 `프로그래밍/0819/ik_solver_node_qtqt03.py` | domon | 2025-08-19 16:23 | |
| `history/2025-08-20_homesweethome/homesweethome/` | 개인 `0820.zip` → `homesweethome/` | domon | 2025-08-20 17:56–17:59 | ament_python 패키지 |
| `history/2025-08-20_homesweethome/homesweethome_moveit_config/` | 공유 `프로그래밍/homesweethome_moveit_config.zip` | domon | 2025-08-20 18:42 | `0820.zip` 안의 18:02본보다 최신이다. joint_limits, kinematics, moveit_controllers를 수정했다 |
| `history/2025-08-30_homesweethome-urdf_teammate-uploaded/homesweethome.urdf` | 공유 `프로그래밍/homesweethome.urdf` | **teammate-uploaded copy** (domon 작업) | 2025-08-30 | 0820본에서 관절 한계, effort, velocity를 바꿨다 |
| `history/2025-09-02_homesweethome_dual_moveit_config/homesweethome_dual_moveit_config/` | 공유 `프로그래밍/homesweethome_dual_moveit_config.zip` | domon | 2025-09-01 16:34 생성, 09-02 16:31 최종 수정 | |
| `history/2025-09-03_angle_solver_v1/angle_solver.py` | 개인 `angle_solver.zip` | domon | 2025-09-03 10:00 | |
| `history/2025-10-17_BLUE-urdf_teammate-uploaded/BLUE.urdf` | 공유 `프로그래밍/UPPER_PART copy/BLUE/urdf/BLUE.urdf` | **teammate-uploaded copy** (domon 작업) | 2025-10-17 | `L_arm_joint` upper와 `R_arm_joint` lower를 ±2.0944에서 ±2.2689로 바꿨다 |

## learning/

| 저장소 경로 | 원본 | 소유 | 수정일 | 비고 |
|---|---|---|---|---|
| `learning/gadian/` | 공유 `프로그래밍/src/gadian/` | domon | 2025-06-09 | ros2_ws.zip `src/gadian/`과 파일 크기 동일 |
| `learning/gadian_moveit_config/` | 공유 `프로그래밍/src/gadian_moveit_config/` | domon | 2025-07-06 (생성 19:33) | ros2_ws.zip의 06-09본은 넣지 않았다 |
| `learning/scripts/angle_repeatation.py` | 로컬 `angle_repeatation.py` | domon | 2025-06-01 | ros2_ws.zip, BK와 동일 |
| `learning/scripts/end_effecter_coordinate.py` | 로컬 `end_effecter_coordinate.py` | domon | 2025-06-08 | ros2_ws.zip, BK와 동일 |
| `learning/scripts/ik_solver_node.py` | ros2_ws.zip `src/ik_solver_node.py` | domon | 2025-06-09 | pymoveit2 |
| `learning/scripts/angle_repeatation_gadian.py` | ros2_ws.zip `src/angle_repeatation_gadian.py` | domon | 2025-06-09 | |
| `learning/scripts/marker.py` | 공유 `프로그래밍/src/marker.py` | domon | 2025-06-09 | ros2_ws.zip과 동일 |
| `learning/scripts/jont_state_node.py` | ros2_ws.zip `src/jont_state_node.py` | domon | 2025-06-30 | gadian 관절 |
| `learning/scripts/ik_solver_node_gadian.py` | 공유 `프로그래밍/src/ik_solver_node_gadian.py` | domon | 2025-07-06 | MoveGroup 액션과 RRTConnect |
| `learning/scripts/STOMP.py` | BK `STOMP.py` | domon | 2025-07-09 | 이름과 달리 RRTConnect를 쓴다 |
| `learning/scripts/end_effecter_coordinate_gadian.py` | 공유 `프로그래밍/end_effecter_coordinate_gadian.py` | domon | 2025-07-19 | ros2_ws.zip 06-09본과는 EE 링크명 1줄만 달라 06-09본은 넣지 않았다 |
| `learning/scripts/joint_angle.py` | 공유 `프로그래밍/joint_angle.py` | domon | 2025-08-07 | 대상 URDF 미보존 |
| `learning/scripts/2025-06-30_ros2_ws/ik_solver_node_gadian.py` | ros2_ws.zip `src/ik_solver_node_gadian.py` | domon | 2025-06-30 | GetPositionIK 서비스 방식 |
| `learning/scripts/2025-06-30_ros2_ws/joint_angle.py` | ros2_ws.zip `src/joint_angle.py` | domon | 2025-06-30 | gadian 관절 |

## 일부러 넣지 않은 것

| 대상 | 이유 |
|---|---|
| 공유 `프로그래밍/homesweethome.zip` (SolidWorks 원본 export, catkin, `export.log`) | `0820.zip` 패키지와 메시가 같고 URDF는 메시 경로만 다르다 |
| `0820.zip` 안의 `homesweethome_moveit_config` (18:02) | 같은 날 18:42 수정본을 넣었다 |
| ros2_ws.zip의 `gadian_moveit_config` (06-09)와 `src/gadian_moveit_config.zip` | 07-06 재생성본을 넣었다 |
| 공유 `UPPER_PART copy/` 중 BLUE 두 패키지를 뺀 나머지 (`lib/`, `GUI/`, `work_process/`, `app.py`, servo/CAN/TCP, `*.pt`/`*.onnx`/`*.engine`) | 팀원 코드와 모델이다 |
| BK `smart_robot/` | 팀원 앱이고 하드코딩된 API 키가 들어 있다 |
| BK `ik_solver_task.py`, `ik_solver_realtime_servo.py`, `ik_solver.py`·`ik_solver_node.py`(2026), 공유 루트의 2026년 파일(`attention.py` 32 KB, `pick_*.py`, `smart_*.zip` 등) | 2026년 작업이라 이 대회와 관련 없다 |
| 공유 `smart.v1-10.09.yolov11.zip` (524 MB), `1011_train/`, `EXPO_1010/` | 데이터셋과 학습 결과 |
| ros2_ws.zip의 `pymoveit2/`, `moveit2/`와 build/install/log | 외부 코드와 빌드 산출물 |
