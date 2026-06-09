from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import ExecuteProcess
from ament_index_python.packages import get_package_share_directory
import os

def generate_launch_description():

    pkg_path = get_package_share_directory('agri_tractor_description')
    urdf_path = os.path.join(pkg_path, 'urdf', 'tractor.urdf.xacro')

    return LaunchDescription([

        # 启动 Gazebo
        ExecuteProcess(
            cmd=['gazebo', '--verbose', '-s', 'libgazebo_ros_factory.so'],
            output='screen'
        ),

        # 发布 robot_description
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            parameters=[{
                'robot_description': os.popen(f'xacro {urdf_path}').read()
            }],
            output='screen'
        ),

        # 把机器人 spawn 进 Gazebo
        Node(
            package='gazebo_ros',
            executable='spawn_entity.py',
            arguments=[
                '-topic', 'robot_description',
                '-entity', 'agri_tractor'
            ],
            output='screen'
        )
    ])