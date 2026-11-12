# SMART 2025: 생성형 AI 휴머노이드 돌봄 로봇 (양팔 URDF · MoveIt 2)

## 1. 대회와 결과

| 항목 | 내용 |
|---|---|
| 대회 | **2025 동양미래 EXPO** (동양미래대학교) |
| 결과 | **대상** (시상 2025-11-28) |
| 일정 | 기획 발표 2025-07-22·23, 제작 2025-08~10, 전시 2025-10-10 무렵 |
| 같은 로봇의 다른 출품 | **제8회 D-tech 공모전** (2025-09-21 무렵) |
| 작품명 | 생성형 인공지능을 탑재한 휴머노이드 돌봄 로봇 (팀 SMART) |

**한 줄 요약**: 사이클로이드 감속기를 쓴 6자유도 양팔 휴머노이드의 URDF와 MoveIt 2 설정, 그리고 MoveIt `move_action`으로 양팔을 움직이는 코드(IK, RRT_Connect 장애물 회피, 조인트 공간 실행기)를 모았다.

## 2. 로봇 구성과 내 역할

| 구성 | 내용 |
|---|---|
| 이동부 | AK70 구동 휠과 라이다를 쓰는 이동 베이스 (팀원 담당, 이 저장소에는 없음) |
| 상체 | 6자유도 팔 2개. 팔마다 회전 관절 6개(`*_shoulder_joint1/2`, `*_elbow_joint`, `*_arm_joint`, `*_wrist_joint1/2`)와 ±0.0001 rad로 사실상 고정된 `*_end_joint` 1개. 수축 사이클로이드 감속기(1축 28:1, 2축 20:1, 3·4축 16:1, D-tech 발표자료 기준). 텐던 구동 손은 계획만 했다 |
| 센서·AI | RealSense D435i, YOLO11 객체 인식, LLM 음성 명령 (비전·LLM·GUI는 팀원 코드라 넣지 않음) |
| SW | ROS 2 Humble, MoveIt 2 (OMPL `RRTConnectkConfigDefault`, KDL IK), ros2_control `JointTrajectoryController` (`mock_components/GenericSystem`) |
| MoveIt 그룹 | `left_arm`, `right_arm`, `dual_arm` (EE `L_end_link` / `R_end_link`, 가상 관절 `world → base_link`) |
| 컨트롤러 | `left_arm_controller`, `right_arm_controller`, `dual_arm_controller`, `joint_state_broadcaster` |

**내 역할 (domon)**: 상체 팔의 모션 플래닝을 맡았다.
- SolidWorks 모델을 URDF로 export하고 ROS 2 패키지로 만들었다 (gadian → einspener → homesweethome → BLUE).
- MoveIt Setup Assistant로 설정 패키지를 만들었다: 그룹, EE, 충돌 행렬, 컨트롤러, `dual_arm` 그룹과 `dual_arm_controller`.
- MoveIt을 구동하는 코드를 썼다.
  - IK 노드: 목표 x 좌표의 부호로 팔을 고른 뒤 RRTConnect로 계획하고 실행한다.
  - 장애물 회피: `CollisionObject` 박스를 넣고 RRT_Connect로 돌아가는 경로를 만든다.
  - 조인트 공간 실행기: `switch_controller`로 단일 팔 컨트롤러와 dual 컨트롤러를 바꿔 가며 쓴다.
  - 작업영역·좌표 마커.
- D-tech 발표 19번 슬라이드 "RRT_Connect 알고리즘을 이용한 장애물 회피 구현"을 맡았다.

## 3. 폴더 구조

| 경로 | 내용 |
|---|---|
| `src/BLUE/` | **최종 EXPO 버전** URDF 패키지 (ament_python, 2025-10-15). `urdf/BLUE.urdf`, `meshes/{visual,collision}/*.STL`, Gazebo(gz) 템플릿 launch |
| `src/BLUE_moveit_config/` | 최종 MoveIt 2 설정 (Setup Assistant 2025-10-15 생성). `demo.launch.py` 등 |
| `scripts/` | 최종 MoveIt 구동·보조 스크립트 (rclpy 단일 파일, 아래 표) |
| `history/` | 이전 버전 스냅샷, 날짜별 폴더 (`COLCON_IGNORE`) |
| `learning/` | 2025-05~08 학습 단계: 단일 팔 `gadian`과 pymoveit2·MoveGroup 연습 스크립트 (`COLCON_IGNORE`) |
| `docs/SOURCES.md` | 파일마다 원본 위치, 소유자, 수정일 |

### scripts/

| 파일 | 날짜 | 하는 일 |
|---|---|---|
| `ik_solver.py` | 09-03 | **최종 양팔 IK 노드.** 입력한 (x,y,z)에서 x≥0이면 `left_arm`, x<0이면 `right_arm`을 고른다. 위치·자세 제약을 담은 MoveGroup 목표를 RRTConnect로 계획·실행한 뒤 EE 정면 방향으로 8 cm 더 나아간다. 시작할 때 left/right 컨트롤러를 켜고 dual 컨트롤러를 끈다 |
| `angle_solver.py` | 09-03 | **조인트 공간 실행기** (`JointSpaceMoveGroupExecutor`). `dual_arm_controller`만 켜고 `{"left":[deg×6],"right":[deg×6],"speed":s}`로 양팔을 동시에 움직인다 |
| `attention.py` | 10-19 | angle_solver를 바탕으로 만든 제스처 시퀀스(인사 동작 등) |
| `hsh_joint_angle.py` | 08-26 | 첫 조인트 공간 실행기. 팔(L/R)을 고르고 관절 각도를 입력한다 |
| `hsh_joint_angle_backup.py` | 09-15 | `dual_arm` 12관절을 대화형으로 입력한다. 컨트롤러 스위칭 포함 |
| `viz_marker.py` | 09-04 | `/collision_object`에 0.5×0.3×0.7 m 박스 장애물을 발행한다 (RRT_Connect 회피 시험용) |
| `manipulatable_area.py` | 09-04 | 양팔 작업 가능 영역을 z=0.75 m의 반투명 타원 2개로 표시한다 (`/manipulatable_ellipse`) |
| `end_effecter_coordinate_qtqt03.py` | 08-12 | TF로 `L_end_link` / `R_end_link`의 현재 위치·자세를 한 번 출력한다 |
| `jont_state_node.py` | 08-20 | 양팔 14관절에 사인파 가짜 `/joint_states`를 발행한다 (RViz 확인용) |
| `marker.py` | 07-18 | 입력한 좌표에 구 마커를 찍는다 (`/visualization_marker`, `base_link`) |
| `yolo_marker.py` | 07-19 | YOLO와 RealSense depth로 물체의 3D 좌표를 구해 `/baseball_marker`(`camera_link`)로 발행한다 |
| `realsense_process.py` | 08-20 | RealSense·YOLO 결과를 카메라→`base_link` 오프셋으로 변환해 마커를 만든다 (팀 비전 프레임워크에 붙는 모듈) |

### history/

| 폴더 | 내용 |
|---|---|
| `2025-08-19_einspener/` | 첫 양팔 6-DOF: `einspener` URDF 패키지, `einspener_moveit_config` (left_arm/right_arm), `scripts/ik_solver_node_qtqt03.py` (x 부호로 팔을 고르는 RRTConnect IK의 첫 버전) |
| `2025-08-20_homesweethome/` | `homesweethome` URDF 패키지와 `homesweethome_moveit_config` (left_arm/right_arm) |
| `2025-08-30_homesweethome-urdf_teammate-uploaded/` | 팀원이 업로드한 **domon 작업 사본**. 관절 한계·effort·velocity를 고친 `homesweethome.urdf` |
| `2025-09-02_homesweethome_dual_moveit_config/` | `dual_arm` 그룹과 `dual_arm_controller`를 추가한 설정. URDF는 `2025-08-20_homesweethome/homesweethome`을 쓴다 |
| `2025-09-03_angle_solver_v1/` | angle_solver 첫 버전 (같은 날 오전, 개인 Drive 사본) |
| `2025-10-17_BLUE-urdf_teammate-uploaded/` | 팀원이 업로드한 **domon 작업 사본**. `BLUE.urdf`에서 `L_arm_joint` 상한과 `R_arm_joint` 하한만 ±2.0944 → ±2.2689 rad로 넓혔다 |

### learning/

- `gadian/` (06-09)와 `gadian_moveit_config/` (07-06): 단일 6축 팔과 기어 그리퍼, 그룹 `arm`.
- `scripts/`: 각 파일의 최신본.
  - pymoveit2 연습: `ik_solver_node.py`, `angle_repeatation*.py`, `joint_angle.py`.
  - 좌표·마커: `end_effecter_coordinate*.py`, `marker.py`, `jont_state_node.py`.
  - MoveGroup 액션과 RRTConnect: `ik_solver_node_gadian.py`, `STOMP.py`. 이름과 달리 `STOMP.py`도 RRTConnect를 쓴다.
- `scripts/2025-06-30_ros2_ws/`: 같은 이름 파일의 이전 버전. `ik_solver_node_gadian.py`는 `GetPositionIK` 서비스 방식이고, `joint_angle.py`는 gadian 관절명을 쓴다.

## 4. 버전 계보

| 날짜 | 버전 | 바뀐 점 |
|---|---|---|
| 2025-06-01~09 | `gadian` + 첫 MoveIt 설정 | 단일 팔 URDF export, pymoveit2로 IK와 관절 반복 연습 |
| 2025-06-30 | ros2_ws 스냅샷 | `GetPositionIK` 서비스 기반 IK 노드 |
| 2025-07-06 | `gadian_moveit_config` 재생성 | MoveGroup 액션과 RRTConnect 기반 IK 노드로 전환, `ompl_planning.yaml`·`sensors_3d.yaml` 추가 |
| 2025-08-12 | qtqt03 | 양팔 EE 좌표 확인 스크립트 |
| 2025-08-19 | `einspener` | 첫 양팔 URDF와 MoveIt 설정, x 부호로 팔을 고르는 IK 노드 |
| 2025-08-20 | `homesweethome` | 같은 기구학으로 메시를 다시 export(15개 중 13개 갱신)하고 오른쪽 어깨 관절 이름 오타(`R_shoulder_link1` → `R_shoulder_joint1`)를 고쳤다. 같은 날 18:42에 MoveIt 설정의 가속도 한계, KDL 파라미터, `action_ns`/`default`를 수정했다 |
| 2025-08-26 | `hsh_joint_angle.py` | 조인트 공간 실행기 |
| 2025-08-30 | homesweethome.urdf (팀원 업로드 사본) | 관절 한계 확대, effort·velocity 1.0 → 5.0 |
| 2025-09-02 | `homesweethome_dual_moveit_config` | `dual_arm` 그룹과 `dual_arm_controller` 추가 |
| 2025-09-03 | `ik_solver.py`, `angle_solver.py` | `controller_manager` 스위칭 내장 (IK는 단일 팔 컨트롤러, 조인트 실행기는 dual 컨트롤러) |
| 2025-09-04 | `viz_marker.py`, `manipulatable_area.py` | 장애물 박스(RRT_Connect 회피 시연)와 작업영역 표시 |
| 2025-10-15 | **`BLUE` + `BLUE_moveit_config` (최종)** | 새 CAD로 다시 export했다. 메시 36 MB → 7 MB, 관절 원점·축·관성 변경, effort·velocity 5.0. Setup Assistant로 다시 생성했다 |
| 2025-10-17 | BLUE.urdf (팀원 업로드 사본) | `L/R_arm_joint` 한계 확대 |
| 2025-10-19 | `attention.py` | dual_arm 제스처 시퀀스 |

## 5. 실행 방법 (ROS 2 Humble)

```bash
# 의존성: ros-humble-moveit, ros-humble-ros2-control, ros-humble-ros2-controllers, ros-humble-xacro
cd smart-2025-expo                 # history/, learning/은 COLCON_IGNORE라 빌드되지 않는다
source /opt/ros/humble/setup.bash
rosdep install --from-paths src --ignore-src -y
colcon build
source install/setup.bash

ros2 launch BLUE_moveit_config demo.launch.py   # RViz + move_group + mock ros2_control
ros2 launch BLUE launch.py                      # URDF만 보기 (robot_state_publisher + joint_state_publisher_gui)
```

스크립트는 패키지가 아닌 단일 rclpy 파일이다. `demo.launch.py`를 띄운 다른 터미널에서 실행한다.

```bash
python3 scripts/viz_marker.py      # 박스 장애물 추가 (값을 아무거나 입력해도 고정 좌표 사용)
python3 scripts/ik_solver.py       # 목표 x, y, z(m) 입력 → 팔 선택 → RRTConnect 계획·실행
python3 scripts/angle_solver.py    # dual_arm 조인트 각도 실행
python3 scripts/manipulatable_area.py   # RViz에서 MarkerArray /manipulatable_ellipse 추가
```

- 세 컨트롤러가 같은 관절의 command interface를 함께 쓰므로 동시에 active일 수 없다. `ik_solver.py`는 left/right를, `angle_solver.py`·`attention.py`·`hsh_joint_angle_backup.py`는 dual을 시작할 때 `/controller_manager/switch_controller`로 켠다. 컨트롤러 셋 다 load된 상태여야 한다.
- `history/`나 `learning/`의 버전을 보려면 해당 폴더의 URDF 패키지와 config 패키지를 함께 별도 워크스페이스 `src/`에 복사해서 빌드한다. `homesweethome_dual_moveit_config`은 `2025-08-20_homesweethome/homesweethome`이 필요하다. learning 스크립트 일부는 [pymoveit2](https://github.com/AndrejOrsula/pymoveit2)가 필요하다 (저장소에 넣지 않음).

## 6. 알려진 문제와 빠진 것

**설정·URDF**
- 패키지 이름 `BLUE`, `BLUE_moveit_config`는 ROS 2 권장 명명 규칙(소문자)에 맞지 않는다. 원본 그대로 두었다.
- `src/`의 BLUE.urdf와 BLUE_moveit_config는 관절 이름 14개, 그룹, 컨트롤러, `$(find BLUE)`가 모두 일치한다(정적 검사). 다만 이 저장소에서 colcon 빌드로 확인하지는 않았다.
- 실제 로봇에 쓰인 것은 팀원 업로드 사본(`history/2025-10-17_…/BLUE.urdf`, 팔 관절 한계 ±2.2689)일 수 있다. `src/`에는 domon 본인 사본(±2.0944)을 넣었다. MoveIt `joint_limits.yaml`에는 위치 한계가 없으므로 위치 한계는 URDF 값을 따른다.
- `BLUE/launch/launch.py`는 없는 `rviz/view.rviz`를 가리킨다. `gz_simulator_launch.py`의 `urdf_file` 기본값 `assembly_robot.urdf`도 템플릿에 남은 값이다. `urdf/robot.sdf`는 URDF를 마지막으로 고치기(00:56) 전인 00:42에 변환한 것이라 Gazebo 경로는 확인하지 않았다.
- 각 URDF 패키지의 `meshes/visual`과 `meshes/collision`은 같은 파일이다 (export 방식 그대로).
- ros2_control 하드웨어는 `mock_components/GenericSystem`(시뮬레이션)뿐이다. 실기 모터 구동은 팀원 코드라 넣지 않았다.
- package.xml과 `.setup_assistant`에 템플릿 maintainer(`ros-industrial`)와 팀 공용 주소가 그대로 남아 있다.

**스크립트 (원본 그대로 두고 여기에만 적는다)**
- `yolo_marker.py`: 모델 경로가 `/home/dohyeon/yolov10-env/runs/detect/train3/weights/best.pt`로 하드코딩되어 있다. 모델 파일은 넣지 않았다.
- `realsense_process.py`: 팀 비전·GUI 프레임워크의 `yoloframework`, `marker.MarkerPublisher`와 `yolo11n.pt`가 필요한데 모두 넣지 않았다. 카메라→base 오프셋(x 0.2 mm, y 140.35 mm, z 1045 mm)은 하드코딩되어 있다.
- `viz_marker.py`: 좌표를 입력받지만 실제로는 고정값 (0.0, -0.3, 0.2)을 쓴다.
- `jont_state_node.py`: 오른팔 첫 관절 이름이 einspener 시절 이름 `R_shoulder_link1`이다. homesweethome과 BLUE에서는 `R_shoulder_joint1`이다.
- `attention.py`: `hello_dicts`는 정의만 되어 있고, `run()`은 `ready_dicts`(영점 자세)만 실행한다.
- `ik_solver.py`의 클래스와 노드 이름 `GadianRRTPlanner` / `gadian_rrt_planner`는 gadian 시절 이름 그대로다.
- `learning/scripts/joint_angle.py` (08-07)은 group `arm`, 관절 `shoulder_joint1 … gripper_joint`를 쓴다. 이 관절명은 gadian과 다르며 대상 URDF는 남아 있지 않다. "qtqt03" 모델의 URDF도 남아 있지 않다.

**넣지 않은 것**
- homesweethome의 SolidWorks 원본 export(ROS 1 catkin 형식, `export.log` 860 KB): 메시가 같고 URDF는 메시 경로만 다르다.
- 같은 날 Setup Assistant가 처음 만든 설정(0820.zip의 18:02본)과 06-09 gadian 설정: 바로 다음 수정본만 넣었다.
- 이동부(AK70·라이다·내비게이션), 비전·LLM·GUI·TCP·모터 드라이버(팀원 코드), 학습된 모델·데이터셋, 발표자료.
- 2026년에 만든 후속 스크립트(`ik_solver_task.py`, `ik_solver_realtime_servo.py` 등)는 다른 프로젝트라 넣지 않았다.
