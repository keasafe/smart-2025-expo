from moveit_configs_utils import MoveItConfigsBuilder
from moveit_configs_utils.launches import generate_moveit_rviz_launch


def generate_launch_description():
    moveit_config = MoveItConfigsBuilder("gadian", package_name="gadian_moveit_config").to_moveit_configs()
    return generate_moveit_rviz_launch(moveit_config)
