import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import ExecuteProcess, SetEnvironmentVariable
from launch_ros.actions import Node

def generate_launch_description():
    pkg_share_dir = get_package_share_directory('full_system_pkg')
    
    # 1. Graphics Fix
    vbox_fix = SetEnvironmentVariable('LIBGL_ALWAYS_SOFTWARE', '1')

    # 2. Simulator
    gazebo_sim = ExecuteProcess(cmd=['gz', 'sim', '-r', 'empty.sdf'], output='screen')

    # 3. URDF/Robot State Publisher
    urdf_file = os.path.join(pkg_share_dir, 'urdf', 'robot.urdf')
    with open(urdf_file, 'r') as infp:
        robot_desc = infp.read()

    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{'robot_description': robot_desc}]
    )

    # 4. Spawn & Bridge
    spawn_robot = Node(package='ros_gz_sim', executable='create', arguments=['-topic', 'robot_description', '-name', 'my_robot'])
    bridge_node = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=[
            '/cmd_vel@geometry_msgs/msg/Twist@gz.msgs.Twist',
            '/scan@sensor_msgs/msg/LaserScan@gz.msgs.LaserScan'
        ],
        output='screen'
    )

    # 5. Core Nodes
    server_node = Node(package='full_system_pkg', executable='server', name='robot_base_server')
    publisher_node = Node(package='full_system_pkg', executable='publisher', name='sensor_publisher')

    return LaunchDescription([
        vbox_fix,
        gazebo_sim,
        robot_state_publisher,
        spawn_robot,
        bridge_node,
        server_node,
        publisher_node
    ])
