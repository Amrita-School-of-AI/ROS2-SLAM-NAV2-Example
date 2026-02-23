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
    SLAM launch file — Exercise 1: Map Creation.

    Launches:
      1. The full Gazebo simulation (robot + world + bridges)
      2. SLAM Toolbox in online async mode (default)
      3. RViz with the SLAM display config

    The student should:
      1. Launch this file
      2. Open a new terminal and run teleop_twist_keyboard
      3. Drive the robot around to build a map
      4. Save the map using the save_map.sh script

    Usage:
      # Default: online async SLAM
      ros2 launch br2_navigation slam.launch.py

      # Online sync SLAM (for comparison)
      ros2 launch br2_navigation slam.launch.py slam_params_file:=<path_to_sync_yaml>
    """

    pkg_dir = get_package_share_directory('br2_navigation')

    # --- Launch Arguments ---

    slam_params_arg = DeclareLaunchArgument(
        'slam_params_file',
        default_value=os.path.join(pkg_dir, 'config', 'slam_toolbox_online_async.yaml'),
        description='Path to the SLAM Toolbox parameters file'
    )

    slam_mode_arg = DeclareLaunchArgument(
        'slam_mode',
        default_value='online_async',
        description='SLAM mode: online_async or online_sync'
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

    # --- SLAM Toolbox ---
    # This is the core of Exercise 1!
    # SLAM Toolbox subscribes to /scan and /tf, and publishes:
    #   - /map (the occupancy grid being built)
    #   - map → odom TF transform

    slam_toolbox = Node(
        package='slam_toolbox',
        executable='async_slam_toolbox_node',
        name='slam_toolbox',
        output='screen',
        parameters=[
            LaunchConfiguration('slam_params_file'),
            {'use_sim_time': True},
        ],
    )

    # --- RViz2 with SLAM config ---

    rviz_config = os.path.join(pkg_dir, 'rviz', 'slam.rviz')
    rviz2 = Node(
        package='rviz2',
        executable='rviz2',
        output='screen',
        arguments=['-d', rviz_config],
        parameters=[{'use_sim_time': True}],
    )

    return LaunchDescription([
        slam_params_arg,
        slam_mode_arg,
        robot_state_publisher,
        gz_sim,
        gz_spawn,
        gz_bridge,
        slam_toolbox,
        rviz2,
    ])
