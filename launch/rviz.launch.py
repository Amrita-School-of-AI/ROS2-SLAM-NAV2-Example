import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node
import xacro


def generate_launch_description():
    """
    Standalone RViz launch — inspect the robot model visually.

    This is the simplest launch file: no simulation, no Gazebo.
    It just shows the robot URDF in RViz with interactive joint sliders.
    Use this to verify your robot description looks correct.
    """

    pkg_dir = get_package_share_directory('br2_navigation')

    # Process xacro → URDF
    xacro_file = os.path.join(pkg_dir, 'description', 'robot.urdf.xacro')
    robot_description = xacro.process_file(xacro_file).toxml()

    # Robot State Publisher — converts joint states to TF transforms
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        parameters=[{'robot_description': robot_description}],
    )

    # Joint State Publisher GUI — sliders to move each joint manually
    joint_state_publisher_gui = Node(
        package='joint_state_publisher_gui',
        executable='joint_state_publisher_gui',
        output='screen',
    )

    # RViz2
    rviz_config = os.path.join(pkg_dir, 'rviz', 'view_robot.rviz')
    rviz2 = Node(
        package='rviz2',
        executable='rviz2',
        output='screen',
        arguments=['-d', rviz_config],
    )

    return LaunchDescription([
        robot_state_publisher,
        joint_state_publisher_gui,
        rviz2,
    ])
