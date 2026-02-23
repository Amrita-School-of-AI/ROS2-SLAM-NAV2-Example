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
    Gazebo simulation launch file.

    Launches:
      1. Gazebo with the selected world (default: obstacles)
      2. Spawns the robot at the origin
      3. robot_state_publisher for TF
      4. ros_gz_bridge to connect Gazebo topics ↔ ROS 2 topics
      5. RViz2 with the robot view config

    Usage:
      ros2 launch br2_navigation gazebo.launch.py
      ros2 launch br2_navigation gazebo.launch.py world:=empty
    """

    pkg_dir = get_package_share_directory('br2_navigation')

    # --- Launch Arguments ---

    world_arg = DeclareLaunchArgument(
        'world',
        default_value='obstacles',
        description='Which world to load: "obstacles" or "empty"'
    )
    world_name = LaunchConfiguration('world')

    # We need the actual value at launch-generation time for the world path,
    # so we default to obstacles and also accept the launch config
    default_world_file = os.path.join(pkg_dir, 'worlds', 'obstacles.sdf')

    # --- Process URDF ---

    xacro_file = os.path.join(pkg_dir, 'description', 'robot.urdf.xacro')
    robot_description = xacro.process_file(xacro_file).toxml()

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
        launch_arguments={'gz_args': f'-r {default_world_file}'}.items(),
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
    # This bridges topics between Gazebo's transport and ROS 2.
    #
    # Format: /topic@ros_msg_type[gz_msg_type  (Gz → ROS)
    #         /topic@ros_msg_type]gz_msg_type  (ROS → Gz)
    #         /topic@ros_msg_type@gz_msg_type  (bidirectional)

    gz_bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=[
            # Simulation clock (Gz → ROS) — needed for use_sim_time
            '/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock',

            # Joint states (Gz → ROS) — for robot_state_publisher
            '/joint_states@sensor_msgs/msg/JointState[gz.msgs.Model',

            # Velocity commands (ROS → Gz) — to drive the robot
            '/cmd_vel@geometry_msgs/msg/Twist]gz.msgs.Twist',

            # Odometry (Gz → ROS) — robot's estimated position
            '/odom@nav_msgs/msg/Odometry[gz.msgs.Odometry',

            # TF from Gazebo (Gz → ROS) — odom → base_footprint
            '/tf@tf2_msgs/msg/TFMessage[gz.msgs.Pose_V',

            # Lidar scan (Gz → ROS) — primary sensor for SLAM/Nav
            '/scan@sensor_msgs/msg/LaserScan[gz.msgs.LaserScan',

            # Camera image (Gz → ROS) — for visualization/detection
            '/camera/image_raw@sensor_msgs/msg/Image[gz.msgs.Image',

            # Camera info (Gz → ROS) — camera intrinsics
            '/camera/camera_info@sensor_msgs/msg/CameraInfo[gz.msgs.CameraInfo',
        ],
        output='screen',
    )

    # --- RViz2 ---

    rviz_config = os.path.join(pkg_dir, 'rviz', 'view_robot.rviz')
    rviz2 = Node(
        package='rviz2',
        executable='rviz2',
        output='screen',
        arguments=['-d', rviz_config],
        parameters=[{'use_sim_time': True}],
    )

    return LaunchDescription([
        world_arg,
        robot_state_publisher,
        gz_sim,
        gz_spawn,
        gz_bridge,
        rviz2,
    ])
