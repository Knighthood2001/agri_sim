from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import ExecuteProcess, RegisterEventHandler
from launch.event_handlers import OnProcessStart
from ament_index_python.packages import get_package_share_directory
import os

def generate_launch_description():

    # ====================== 路径 ======================
    tractor_pkg = get_package_share_directory('agri_tractor_description')
    bringup_pkg = get_package_share_directory('agri_sim_bringup')

    urdf_path = os.path.join(tractor_pkg, 'urdf', 'tractor.urdf.xacro')
    controller_yaml = os.path.join(tractor_pkg, 'config', 'ros2_control.yaml')

    # ====================== 1. 启动控制器管理器 ======================
    controller_manager = Node(
        package='controller_manager',
        executable='ros2_control_node',
        parameters=[controller_yaml],
        output='screen'
    )

    # ====================== 2. 启动关节状态广播 ======================
    joint_state_broadcaster = Node(
        package='controller_manager',
        executable='spawner',
        arguments=['joint_state_broadcaster'],
        output='screen'
    )

    # ====================== 3. 等 controller_manager 启动后再运行以下内容 ======================
    gazebo = ExecuteProcess(
        cmd=['gazebo', '--verbose', '-s', 'libgazebo_ros_factory.so'],
        output='screen'
    )

    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{
            'robot_description': os.popen(f'xacro {urdf_path}').read()
        }],
        output='screen'
    )

    spawn_entity = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        arguments=['-topic', 'robot_description', '-entity', 'agri_tractor'],
        output='screen'
    )

    rear_wheel_controller = Node(
        package="controller_manager",
        executable="spawner",
        arguments=["rear_wheel_velocity_controller"],
        output="screen"
    )

    front_steering_controller = Node(
        package="controller_manager",
        executable="spawner",
        arguments=["front_steering_position_controller"],
        output="screen"
    )

    return LaunchDescription([
        controller_manager,
        joint_state_broadcaster,

        # 等 controller_manager 启动后 → 再启动剩下所有（官方标准安全写法）
        RegisterEventHandler(
            OnProcessStart(
                target_action=controller_manager,
                on_start=[
                    gazebo,
                    robot_state_publisher,
                    spawn_entity,
                    rear_wheel_controller,
                    front_steering_controller
                ]
            )
        )
    ])