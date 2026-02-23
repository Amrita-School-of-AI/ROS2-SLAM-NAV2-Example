import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
import xacro


def generate_launch_description():
    """
    Navigation launch file — Exercise 3: Autonomous Navigation.

    Launches:
      1. The full Gazebo simulation (robot + world + bridges)
      2. Nav2 stack (AMCL + planner + controller + costmaps + behaviors)
      3. Map server loading a previously saved map
      4. RViz with the navigation display config

    Prerequisites:
      - You must have a saved map (.yaml + .pgm) from Exercise 1
      - Pass the map path as a launch argument

    Usage:
      ros2 launch br2_navigation navigation.launch.py map:=/path/to/your_map.yaml

    In RViz:
      1. Click "2D Pose Estimate" to set the robot's initial position on the map
      2. Click "Nav2 Goal" to send a navigation goal
      3. Watch the robot plan a path and navigate autonomously!
    """

    pkg_dir = get_package_share_directory('br2_navigation')

    # --- Launch Arguments ---

    map_arg = DeclareLaunchArgument(
        'map',
        default_value=os.path.join(pkg_dir, 'maps', 'example_map.yaml'),
        description='Full path to the map .yaml file'
    )

    nav2_params_arg = DeclareLaunchArgument(
        'nav2_params_file',
        default_value=os.path.join(pkg_dir, 'config', 'nav2_params.yaml'),
        description='Path to the Nav2 parameters file'
    )

    # --- Process URDF ---

    xacro_file = os.path.join(pkg_dir, 'description', 'robot.urdf.xacro')
    robot_description = xacro.process_file(xacro_file).toxml()

    # --- World file ---

    world_file = os.path.join(pkg_dir, 'worlds', 'obstacles.sdf')

    # --- Robot State Publisher ---

    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        parameters=[{
            'robot_description': robot_description,
            'use_sim_time': True,
        }],
    )

    # --- Gazebo Sim ---

    gz_sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory('ros_gz_sim'),
                'launch',
                'gz_sim.launch.py',
            )
        ),
        launch_arguments={'gz_args': f'-r {world_file}'}.items(),
    )

    # --- Spawn Robot ---

    gz_spawn = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=[
            '-name', 'nav_bot',
            '-topic', '/robot_description',
            '-x', '0.0',
            '-y', '0.0',
            '-z', '0.1',
        ],
        output='screen',
    )

    # --- Gazebo ↔ ROS 2 Bridge ---

    gz_bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=[
            '/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock',
            '/joint_states@sensor_msgs/msg/JointState[gz.msgs.Model',
            '/cmd_vel@geometry_msgs/msg/Twist]gz.msgs.Twist',
            '/odom@nav_msgs/msg/Odometry[gz.msgs.Odometry',
            '/tf@tf2_msgs/msg/TFMessage[gz.msgs.Pose_V',
            '/scan@sensor_msgs/msg/LaserScan[gz.msgs.LaserScan',
            '/camera/image_raw@sensor_msgs/msg/Image[gz.msgs.Image',
            '/camera/camera_info@sensor_msgs/msg/CameraInfo[gz.msgs.CameraInfo',
        ],
        output='screen',
    )

    # --- Nav2 Bringup ---
    # This launches the entire Nav2 stack:
    #   - map_server (loads the saved map)
    #   - amcl (localization)
    #   - planner_server (global path planning)
    #   - controller_server (local trajectory following)
    #   - behavior_server (recovery behaviors)
    #   - bt_navigator (behavior tree orchestration)
    #   - lifecycle_manager (manages node lifecycles)

    nav2_bringup = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory('nav2_bringup'),
                'launch',
                'bringup_launch.py',
            )
        ),
        launch_arguments={
            'map': LaunchConfiguration('map'),
            'params_file': LaunchConfiguration('nav2_params_file'),
            'use_sim_time': 'true',
            'autostart': 'true',
        }.items(),
    )

    # --- RViz2 with Navigation config ---

    rviz_config = os.path.join(pkg_dir, 'rviz', 'navigation.rviz')
    rviz2 = Node(
        package='rviz2',
        executable='rviz2',
        output='screen',
        arguments=['-d', rviz_config],
        parameters=[{'use_sim_time': True}],
    )

    return LaunchDescription([
        map_arg,
        nav2_params_arg,
        robot_state_publisher,
        gz_sim,
        gz_spawn,
        gz_bridge,
        nav2_bringup,
        rviz2,
    ])
