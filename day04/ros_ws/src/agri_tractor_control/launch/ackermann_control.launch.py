from launch import LaunchDescription
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
import os

def generate_launch_description():
    # 自动找到配置文件路径（ROS2 标准写法）
    pkg_path = get_package_share_directory('agri_tractor_control')
    config_file = os.path.join(pkg_path, 'config', 'tractor_params.yaml')

    return LaunchDescription([
        Node(
            package='agri_tractor_control',
            executable='ackermann_controller',  # 👈 跟你 CMake 完全一致
            name='ackermann_controller',
            parameters=[config_file],
            output='screen'
        )
    ])