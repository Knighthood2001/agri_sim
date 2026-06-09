# # 1. 首先启动 controller_manager 和 joint_state_broadcaster。
# # 2. 通过 ExecuteProcess 执行一段 Python 代码来等待 2 秒，确保上述两个节点有足够时间启动。
# # 3. 再通过另一个 ExecuteProcess 执行 Python 代码来检查 controller_manager 是否准备好（通过调用 controller_manager/describe_controllers 服务）。只有当检查通过后，才会启动后续的 gazebo、robot_state_publisher、spawn_entity.py 以及两个控制器。


# from launch import LaunchDescription
# from launch_ros.actions import Node
# from launch.actions import ExecuteProcess
# from ament_index_python.packages import get_package_share_directory
# import os
# import time


# def generate_launch_description():

#     pkg_path = get_package_share_directory('agri_tractor_description')
#     urdf_path = os.path.join(pkg_path, 'urdf', 'tractor.urdf.xacro')

#     # 启动 controller_manager
#     controller_manager_node = Node(
#         package='controller_manager',
#         executable='ros2_control_node',
#         parameters=[os.path.join(pkg_path, 'config', 'ros2_control.yaml')],
#         output='screen'
#     )

#     # 启动 joint_state_broadcaster
#     joint_state_broadcaster_spawner = Node(
#         package='controller_manager',
#         executable='spawner',
#         arguments=['joint_state_broadcaster', '--controller-manager', '/controller_manager'],
#         output='screen'
#     )

#     def check_controller_manager_ready():
#         # 简单通过等待一段时间来确保 controller_manager 和 joint_state_broadcaster 启动完成
#         time.sleep(2)
#         try:
#             from rclpy.node import Node
#             import rclpy
#             rclpy.init()
#             node = Node('controller_checker')
#             client = node.create_client('controller_manager/describe_controllers', 'controller_manager_msgs/srv/DescribeControllers')
#             while not client.wait_for_service(timeout_sec=1.0):
#                 node.get_logger().info('service not available, waiting again...')
#             request = client.service_type.Request()
#             future = client.call_async(request)
#             rclpy.spin_until_future_complete(node, future)
#             node.destroy_node()
#             rclpy.shutdown()
#             return future.result() is not None
#         except Exception as e:
#             print(f"Error checking controller manager: {e}")
#             return False


#     def launch_remaining(context):
#         if check_controller_manager_ready():
#             return [
#                 # 启动 Gazebo
#                 ExecuteProcess(
#                     cmd=['gazebo', '--verbose', '-s', 'libgazebo_ros_factory.so'],
#                     output='screen'
#                 ),
#                 # 发布 robot_description
#                 Node(
#                     package='robot_state_publisher',
#                     executable='robot_state_publisher',
#                     parameters=[{
#                         'robot_description': os.popen(f'xacro {urdf_path}').read()
#                     }],
#                     output='screen'
#                 ),
#                 # 把机器人 spawn 进 Gazebo
#                 Node(
#                     package='gazebo_ros',
#                     executable='spawn_entity.py',
#                     arguments=[
#                         '-topic', 'robot_description',
#                         '-entity', 'agri_tractor'
#                     ],
#                     output='screen'
#                 ),
#                 # ============================================
#                 # 启动后轮速度控制器
#                 # ============================================
#                 Node(
#                     # ROS2 官方包：controller_manager
#                     package="controller_manager",
#                     # 可执行程序：spawner
#                     # 作用：
#                     #   通过 ROS2 service 调用 controller_manager
#                     #   请求加载 + 启动一个 controller
#                     executable="spawner",
#                     # 启动参数
#                     arguments=[
#                         # 控制器的名字（必须和 ros2_control.yaml 中一致）
#                         "rear_wheel_velocity_controller",
#                         # 指定 controller_manager 的服务命名空间
#                         "--controller-manager", "/controller_manager",
#                         "--ros-args", "--log-level", "debug"      #可以输出更详细的调试信息
#                     ],
#                     output="screen",
#                 ),
#                 # 加载 front steering position controller
#                 Node(
#                     package="controller_manager",
#                     executable="spawner",
#                     arguments=[
#                         "front_steering_position_controller",
#                         "--controller-manager", "/controller_manager"
#                     ],
#                     output="screen",
#                 )
#             ]
#         else:
#             return []


#     return LaunchDescription([
#         controller_manager_node,
#         joint_state_broadcaster_spawner,
#         ExecuteProcess(
#             cmd=['python3', '-c', 'import time; time.sleep(2)'],
#             output='screen'
#         ),
#         ExecuteProcess(
#             cmd=['python3', '-c', 'import sys; from launch_ros.substitutions import FindPackageShare; import os; pkg_path = FindPackageShare("agri_tractor_description").find("agri_tractor_description"); urdf_path = os.path.join(pkg_path, "urdf", "tractor.urdf.xacro"); try: from rclpy.node import Node; import rclpy; rclpy.init(); node = Node("controller_checker"); client = node.create_client("controller_manager/describe_controllers", "controller_manager_msgs/srv/DescribeControllers"); while not client.wait_for_service(timeout_sec = 1.0): node.get_logger().info("service not available, waiting again..."); request = client.service_type.Request(); future = client.call_async(request); rclpy.spin_until_future_complete(node, future); result = future.result(); node.destroy_node(); rclpy.shutdown(); if result is not None: sys.exit(0); else: sys.exit(1)'],
#             output='screen',
#             on_exit=[
#                 # 启动 Gazebo
#                 ExecuteProcess(
#                     cmd=['gazebo', '--verbose', '-s', 'libgazebo_ros_factory.so'],
#                     output='screen'
#                 ),
#                 # 发布 robot_description
#                 Node(
#                     package='robot_state_publisher',
#                     executable='robot_state_publisher',
#                     parameters=[{
#                         'robot_description': os.popen(f'xacro {urdf_path}').read()
#                     }],
#                     output='screen'
#                 ),
#                 # 把机器人 spawn 进 Gazebo
#                 Node(
#                     package='gazebo_ros',
#                     executable='spawn_entity.py',
#                     arguments=[
#                         '-topic', 'robot_description',
#                         '-entity', 'agri_tractor'
#                     ],
#                     output='screen'
#                 ),
#                 # ============================================
#                 # 启动后轮速度控制器
#                 # ============================================
#                 Node(
#                     # ROS2 官方包：controller_manager
#                     package="controller_manager",
#                     # 可执行程序：spawner
#                     # 作用：
#                     #   通过 ROS2 service 调用 controller_manager
#                     #   请求加载 + 启动一个 controller
#                     executable="spawner",
#                     # 启动参数
#                     arguments=[
#                         # 控制器的名字（必须和 ros2_control.yaml 中一致）
#                         "rear_wheel_velocity_controller",
#                         # 指定 controller_manager 的服务命名空间
#                         "--controller-manager", "/controller_manager"
#                     ],
#                     output="screen",
#                 ),
#                 # 加载 front steering position controller
#                 Node(
#                     package="controller_manager",
#                     executable="spawner",
#                     arguments=[
#                         "front_steering_position_controller",
#                         "--controller-manager", "/controller_manager"
#                     ],
#                     output="screen",
#                 )
#             ]
#         )
#     ])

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
    controller_yaml = os.path.join(bringup_pkg, 'config', 'tractor_controllers.yaml')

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