# br2_navigation

**Learn SLAM, SLAM Toolbox & Nav2 in ROS 2 Jazzy — A hands-on beginner guide.**

A self-contained ROS 2 package that teaches Simultaneous Localization and Mapping (SLAM), obstacle detection, and autonomous navigation through three progressive exercises. No prior SLAM or navigation experience required.

## What You'll Learn

| Exercise | Concepts | Tools |
|----------|----------|-------|
| **1. Map Creation** | SLAM, occupancy grids, scan matching, loop closure | SLAM Toolbox, teleop_twist_keyboard |
| **2. Obstacle Detection** | Lidar sensing, costmaps, sensor topics, camera | RViz, ros2 topic echo |
| **3. Autonomous Navigation** | Localization (AMCL), path planning, path following | Nav2, RViz Nav2 Goal tool |

## Prerequisites

### ROS 2 Jazzy Installation

You need a working ROS 2 Jazzy desktop installation. Follow the [official guide](https://docs.ros.org/en/jazzy/Installation.html) if you haven't installed it yet.

### Required Packages

Install the additional packages needed for this project:

```bash
sudo apt update
sudo apt install -y \
  ros-jazzy-slam-toolbox \
  ros-jazzy-navigation2 \
  ros-jazzy-nav2-bringup \
  ros-jazzy-nav2-map-server \
  ros-jazzy-nav2-amcl \
  ros-jazzy-nav2-lifecycle-manager \
  ros-jazzy-teleop-twist-keyboard \
  ros-jazzy-ros-gz-sim \
  ros-jazzy-ros-gz-bridge \
  ros-jazzy-xacro \
  ros-jazzy-joint-state-publisher-gui \
  ros-jazzy-robot-state-publisher \
  ros-jazzy-rviz2
```

## Build

```bash
# Navigate to your ROS 2 workspace
cd ~/Documents/Job/Amrita/ROS2/Book-Workspace

# Build the package
colcon build --packages-select br2_navigation

# Source the workspace
source install/setup.bash
```

> **Tip:** Add `source ~/Documents/Job/Amrita/ROS2/Book-Workspace/install/setup.bash` to your `~/.bashrc` so you don't have to source it every time.

## Package Structure

```
br2_navigation/
├── CMakeLists.txt                              # Build configuration
├── package.xml                                 # Package metadata & dependencies
├── README.md                                   # This file
│
├── description/                                # Robot model (URDF/Xacro)
│   ├── robot.urdf.xacro                        # ← Top-level (includes all below)
│   ├── robot_core.urdf.xacro                   #   Chassis + wheels + caster
│   ├── lidar.urdf.xacro                        #   2D lidar sensor
│   ├── camera.urdf.xacro                       #   RGB camera sensor
│   └── gazebo_control.urdf.xacro               #   Diff-drive plugin + joint states
│
├── config/                                     # Configuration files
│   ├── slam_toolbox_online_async.yaml           # SLAM Toolbox async config
│   ├── slam_toolbox_online_sync.yaml            # SLAM Toolbox sync config
│   └── nav2_params.yaml                        # Full Nav2 stack config
│
├── launch/                                     # Launch files
│   ├── rviz.launch.py                          # View robot model (no sim)
│   ├── gazebo.launch.py                        # Gazebo simulation + RViz
│   ├── slam.launch.py                          # Exercise 1: SLAM mapping
│   └── navigation.launch.py                    # Exercise 3: Nav2 navigation
│
├── rviz/                                       # RViz display configurations
│   ├── view_robot.rviz                         # Basic robot view
│   ├── slam.rviz                               # SLAM mapping view
│   └── navigation.rviz                         # Navigation view
│
├── worlds/                                     # Gazebo simulation worlds
│   ├── obstacles.sdf                           # Walled room with obstacles
│   └── empty.sdf                               # Empty ground plane
│
├── maps/                                       # Saved maps go here
│   └── .gitkeep
│
└── scripts/
    └── save_map.sh                             # Save map from SLAM
```

## Robot Description

The robot (`nav_bot`) is a simple differential-drive mobile base designed for indoor navigation:

```
                   ┌─────────────┐
                   │   LIDAR     │  ← 360° 2D laser scanner
                   │  (red cyl)  │
                   ├─────────────┤
         ┌─────┐  │             │  ┌─────┐
         │WHEEL│──│   CHASSIS   │──│WHEEL│  ← Drive wheels (rear)
         │ (L) │  │  (blue box) │  │ (R) │
         └─────┘  │             │  └─────┘
                   │  ┌───┐     │
                   │  │CAM│     │  ← Camera (front)
                   └──┴───┴─────┘
                      ◯           ← Caster wheel (front)
```

### Specifications

| Component | Shape | Size | Notes |
|-----------|-------|------|-------|
| Chassis | Box | 0.30 × 0.30 × 0.15 m | 5 kg |
| Drive wheels (×2) | Cylinder | r=0.05, w=0.04 m | Rear-mounted |
| Caster | Sphere | r=0.025 m | Front, low friction |
| Lidar | Cylinder | r=0.04, h=0.03 m | Top-mounted |
| Camera | Box | 0.02 × 0.04 × 0.02 m | Front-mounted |

### Sensors

| Sensor | Topic | Type | Rate | Range |
|--------|-------|------|------|-------|
| 2D Lidar | `/scan` | `sensor_msgs/LaserScan` | 10 Hz | 0.3–12 m, 360° |
| Camera | `/camera/image_raw` | `sensor_msgs/Image` | 30 Hz | 640×480 |

### TF Frame Tree

```
map → odom → base_footprint → base_link
                                ├── left_wheel
                                ├── right_wheel
                                ├── caster_wheel
                                ├── lidar_link
                                └── camera_link → camera_optical_frame
```

- **map → odom**: Published by SLAM Toolbox (during mapping) or AMCL (during navigation)
- **odom → base_footprint**: Published by the Gazebo diff_drive plugin
- **base_footprint → base_link**: Fixed transform (robot body above ground)

## Quick Test: View the Robot

Before diving into exercises, verify the robot model loads correctly:

```bash
ros2 launch br2_navigation rviz.launch.py
```

You should see:
- The blue chassis with two dark wheels and a white caster
- A red lidar cylinder on top
- A black camera at the front
- Joint sliders to test wheel rotation

## Quick Test: Gazebo Simulation

Test the robot in Gazebo:

```bash
ros2 launch br2_navigation gazebo.launch.py
```

In a **separate terminal**, drive the robot with the keyboard:

```bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard
```

**Controls:**
| Key | Action |
|-----|--------|
| `i` | Forward |
| `,` | Backward |
| `j` | Turn left |
| `l` | Turn right |
| `k` | Stop |
| `q`/`z` | Increase/decrease max speeds |

---

## Exercise 1: Map Creation with SLAM Toolbox

**Goal:** Build a map of the simulated environment using SLAM.

### What is SLAM?

SLAM (Simultaneous Localization and Mapping) solves the chicken-and-egg problem of robotics:
- To know **where you are**, you need a **map**
- To build a **map**, you need to know **where you are**

SLAM solves both simultaneously by:
1. Taking lidar scans at each position
2. Matching overlapping scans to estimate movement
3. Building an occupancy grid map (white = free, black = occupied, grey = unknown)
4. Detecting loop closures to correct accumulated errors

### Step 1: Launch SLAM

```bash
ros2 launch br2_navigation slam.launch.py
```

This launches:
- **Gazebo** with the obstacles world (10×10m room with walls and objects)
- **SLAM Toolbox** in online async mode
- **RViz** showing the map being built

### Step 2: Drive the Robot

In a **new terminal**:

```bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard
```

**Mapping tips:**
- Drive slowly and steadily
- Cover the entire room systematically
- Revisit areas to trigger **loop closure** (corrects drift)
- Watch the map build in RViz in real-time!

### Step 3: Save the Map

Once you've mapped the entire room, open a **new terminal**:

```bash
# Navigate to the package source directory
cd ~/Documents/Job/Amrita/ROS2/Material/br2_navigation

# Save the map
bash scripts/save_map.sh my_first_map
```

This creates:
- `maps/my_first_map.pgm` — the map image
- `maps/my_first_map.yaml` — metadata (resolution, origin)

### Step 4: Explore the Map

Open the `.pgm` file in any image viewer to see your map! The colors mean:
- **White** = Free space (robot can go here)
- **Black** = Occupied (walls/obstacles)
- **Grey** = Unknown (unexplored areas)

### Step 5 (Bonus): Compare Async vs Sync SLAM

Try synchronous SLAM and compare the results:

```bash
# First, save your async map as above

# Then launch with sync config:
ros2 launch br2_navigation slam.launch.py \
  slam_params_file:=$(ros2 pkg prefix br2_navigation)/share/br2_navigation/config/slam_toolbox_online_sync.yaml
```

Map the same area again and compare:
- **Async**: Faster, uses less CPU, good enough for most cases
- **Sync**: More accurate, processes every scan, higher CPU usage

### Understanding the SLAM Config

Open `config/slam_toolbox_online_async.yaml` to learn what each parameter does. Key parameters:

| Parameter | Value | What it does |
|-----------|-------|-------------|
| `resolution` | 0.05 | Each pixel = 5cm × 5cm |
| `max_laser_range` | 12.0 | Max lidar distance used for mapping |
| `minimum_travel_distance` | 0.5 | Move 50cm before adding a new scan |
| `do_loop_closing` | true | Correct errors when revisiting areas |

### ROS 2 Topics to Explore

While SLAM is running, try these in a **new terminal**:

```bash
# List all active topics
ros2 topic list

# See the map being published
ros2 topic echo /map --once

# Watch lidar scans
ros2 topic echo /scan --once

# Check the robot's position
ros2 topic echo /odom --once

# View the TF tree
ros2 run tf2_tools view_frames
```

---

## Exercise 2: Obstacle & Object Detection

**Goal:** Understand how the robot perceives its environment through sensors.

### Understanding Lidar Data

The lidar sends out laser beams in a 360° circle and measures how far each beam travels before hitting something. This data arrives as a `LaserScan` message on `/scan`.

#### Visualize in RViz

1. Launch the Gazebo simulation:
   ```bash
   ros2 launch br2_navigation gazebo.launch.py
   ```

2. In RViz, the lidar points appear as red dots around the robot. Each dot represents where a laser beam hit an obstacle.

3. Add more displays in RViz:
   - Click "Add" → "By topic" → `/scan` → "LaserScan" (if not already visible)
   - Change the **Size** to see individual points better
   - Change **Color Transformer** to "Intensity" to see distance-based colors

#### Inspect Raw Data

```bash
# See the raw lidar data
ros2 topic echo /scan --once
```

Key fields in a LaserScan message:
- `angle_min`, `angle_max`: Scan range (-π to π for 360°)
- `range_min`, `range_max`: Valid distance range (0.3–12m)
- `ranges[]`: Array of distances (one per beam)
- `intensities[]`: Signal strength of each return

### Understanding Costmaps

Costmaps are the bridge between raw sensor data and navigation decisions. They convert lidar points into a grid that says "how dangerous is it to be here?"

#### Types of Costmaps

1. **Global Costmap** — covers the entire known map
   - Uses the saved map (static layer)
   - Adds real-time lidar detections (obstacle layer)
   - Inflates obstacles with a safety buffer (inflation layer)

2. **Local Costmap** — small rolling window around the robot
   - Only uses real-time lidar data
   - Updates fast for reactive obstacle avoidance

#### Costmap Colors (in RViz)

| Color | Cost | Meaning |
|-------|------|---------|
| Purple/Blue | 0 | Free space, safe to drive |
| Cyan/Green | Low | Near an obstacle, be careful |
| Yellow/Red | High | Very close to obstacle |
| Magenta | 254 | Lethal — obstacle is here! |

#### See Costmaps in Action

Launch the navigation stack (even without a proper map, the costmaps will show):

```bash
ros2 launch br2_navigation navigation.launch.py
```

In RViz, you'll see:
- The **global costmap** overlaid on the map
- The **local costmap** as a colorful grid around the robot
- Obstacles inflated with a buffer zone

### Understanding the Camera

The camera provides visual information. While not directly used for SLAM or navigation in this project, it demonstrates:

The camera feed is available on `/camera/image_raw`:

```bash
# View the camera feed
ros2 run rqt_image_view rqt_image_view /camera/image_raw
```

Or enable the **Camera** display in RViz (it's included but disabled by default in the SLAM and navigation configs).

### Key Topics for Obstacle Detection

| Topic | Type | What it shows |
|-------|------|--------------|
| `/scan` | LaserScan | Raw lidar distances |
| `/global_costmap/costmap` | OccupancyGrid | Where obstacles are (whole map) |
| `/local_costmap/costmap` | OccupancyGrid | Where obstacles are (around robot) |
| `/camera/image_raw` | Image | What the robot "sees" |

---

## Exercise 3: Autonomous Navigation with Nav2

**Goal:** Load a saved map and have the robot navigate autonomously to goals.

### What is Nav2?

Nav2 (Navigation 2) is the ROS 2 navigation framework. It provides everything a robot needs to move from point A to point B:

```
  ┌──────────────────────────────────────────────┐
  │                BT Navigator                   │
  │     (orchestrates the navigation flow)        │
  ├────────────────┬─────────────────────────────┤
  │                │                              │
  │  ┌─────────┐  │  ┌──────────┐  ┌──────────┐ │
  │  │ Planner │  │  │Controller│  │ Behavior │ │
  │  │ Server  │  │  │  Server  │  │  Server  │ │
  │  │(NavFn)  │  │  │  (DWB)   │  │(recovery)│ │
  │  └────┬────┘  │  └────┬─────┘  └────┬─────┘ │
  │       │       │       │              │        │
  │  Global Path  │  Velocity Cmds   Spin/Backup  │
  │       │       │       │              │        │
  │  ┌────┴───────┴───────┴──────────────┴─────┐ │
  │  │           Costmap Servers                │ │
  │  │     (global + local costmaps)            │ │
  │  └────────────────┬────────────────────────┘ │
  │                   │                           │
  │  ┌────────────────┴──────────────────────┐   │
  │  │        AMCL (Localization)             │   │
  │  │   + Map Server (loads saved map)       │   │
  │  └───────────────────────────────────────┘   │
  └──────────────────────────────────────────────┘
```

### Prerequisites

You need a saved map from Exercise 1. If you skipped Exercise 1, you can map the environment now using:

```bash
# Launch SLAM
ros2 launch br2_navigation slam.launch.py

# Drive and map (in separate terminal)
ros2 run teleop_twist_keyboard teleop_twist_keyboard

# Save map (in another terminal)
cd ~/Documents/Job/Amrita/ROS2/Material/br2_navigation
bash scripts/save_map.sh my_map
```

### Step 1: Launch Navigation

```bash
ros2 launch br2_navigation navigation.launch.py \
  map:=$(pwd)/maps/my_map.yaml
```

> **Note:** Replace `my_map.yaml` with the name you used when saving.

This launches:
- **Gazebo** with the obstacles world
- **Map Server** loading your saved map
- **AMCL** for localization
- **Nav2** stack (planner + controller + behaviors)
- **RViz** with the navigation config

### Step 2: Set Initial Pose

AMCL needs to know roughly where the robot starts on the map:

1. In RViz, click the **"2D Pose Estimate"** button in the toolbar
2. Click on the map where the robot currently is
3. Drag to set the orientation (direction the robot faces)
4. The green particle cloud should converge around the robot

### Step 3: Send a Navigation Goal

1. In RViz, click the **"Nav2 Goal"** button in the toolbar
2. Click on the map where you want the robot to go
3. Drag to set the desired final orientation
4. Watch the robot:
   - Plan a global path (green line)
   - Follow the path while avoiding obstacles
   - Arrive at the goal!

### Step 4: Observe What's Happening

While the robot navigates, watch these in RViz:
- **Green line**: The planned global path
- **Global costmap**: Shows obstacle costs across the whole map
- **Local costmap**: The colorful grid around the robot for real-time avoidance
- **Robot movement**: Following the path smoothly

In separate terminals, you can also watch:

```bash
# See the planned path
ros2 topic echo /plan --once

# Watch velocity commands being sent
ros2 topic echo /cmd_vel

# Check AMCL's position estimate
ros2 topic echo /amcl_pose --once
```

### Step 5: Try Different Goals

- Send the robot to different corners of the room
- Place it near obstacles and watch it navigate around them
- Try sending a goal on the other side of a wall — watch it find a path through the door!

### Understanding the Nav2 Config

Open `config/nav2_params.yaml` to explore. Key sections:

| Section | What it configures |
|---------|--------------------|
| `amcl` | Localization — particle filter settings |
| `planner_server` | Global path planning (NavFn / A*) |
| `controller_server` | Local trajectory following (DWB) |
| `global_costmap` | Map + lidar + inflation for planning |
| `local_costmap` | Real-time lidar + inflation for avoidance |
| `behavior_server` | Recovery behaviors (spin, backup, wait) |
| `bt_navigator` | Behavior tree orchestration |

---

## Key ROS 2 Concepts

### Topics

Topics are one-way data streams. Nodes **publish** data to topics, and other nodes **subscribe** to read it.

```
Gazebo → /scan → SLAM Toolbox → /map → RViz
Gazebo → /odom → AMCL
keyboard → /cmd_vel → Gazebo (diff_drive plugin)
```

### TF (Transforms)

TF maintains a tree of coordinate frames. It answers "where is frame B relative to frame A?"

- `map` — The fixed world frame (origin of your map)
- `odom` — Tracks robot movement from its start position (drifts over time)
- `base_footprint` — Robot's position on the ground
- `base_link` — Robot's body center
- `lidar_link` — Where the lidar is mounted
- `camera_link` — Where the camera is mounted

### Services

Services are request/response interactions (like function calls):

```bash
# Save the current map
ros2 service call /map_saver/save_map nav2_msgs/srv/SaveMap "{map_topic: '/map', map_url: 'my_map'}"
```

---

## Troubleshooting

### "Transform timeout waiting for transform"

This usually means a TF publisher isn't running. Check:
```bash
ros2 run tf2_tools view_frames
```
Make sure you see the full chain: `map → odom → base_footprint → base_link`

### SLAM map looks broken or has artifacts

- Drive more slowly
- Make sure you're doing loop closures (revisit areas)
- Check that `use_sim_time: true` is set everywhere

### Nav2 robot doesn't move after setting a goal

1. Did you set the **initial pose** first? (2D Pose Estimate button)
2. Check the Nav2 lifecycle manager logs — all nodes should be "active"
3. Make sure the map file path is correct

### Gazebo runs slowly

- Close unnecessary applications
- Try the empty world: `ros2 launch br2_navigation gazebo.launch.py world:=empty`
- Reduce the lidar sample count in `lidar.urdf.xacro`

### "No laser scan received"

Make sure the Gazebo bridge is running. Check:
```bash
ros2 topic list | grep scan
ros2 topic echo /scan --once
```

### Can't see the map in RViz

- Make sure the Fixed Frame is set to `map` (not `base_link`)
- Check that a Map display is added and subscribed to `/map`
- For navigation: ensure `Durability Policy` is `Transient Local` for the map topic

---

## Useful Commands Reference

```bash
# ─── Launch Commands ───
ros2 launch br2_navigation rviz.launch.py              # View robot model
ros2 launch br2_navigation gazebo.launch.py             # Gazebo simulation
ros2 launch br2_navigation slam.launch.py               # Exercise 1: SLAM
ros2 launch br2_navigation navigation.launch.py \       # Exercise 3: Navigation
  map:=/path/to/map.yaml

# ─── Teleop ───
ros2 run teleop_twist_keyboard teleop_twist_keyboard    # Keyboard control

# ─── Save Map ───
cd ~/Documents/Job/Amrita/ROS2/Material/br2_navigation
bash scripts/save_map.sh my_map_name

# ─── Diagnostics ───
ros2 topic list                                         # See all topics
ros2 topic echo /scan --once                            # One lidar scan
ros2 topic echo /odom --once                            # Robot position
ros2 topic hz /scan                                     # Scan rate
ros2 run tf2_tools view_frames                          # TF tree diagram
ros2 run rqt_image_view rqt_image_view                  # Camera viewer
```

## Next Steps

After completing these exercises, consider exploring:

1. **3D SLAM** with RGB-D cameras or 3D lidar
2. **Multi-robot navigation** with Nav2 namespaces
3. **Custom behavior trees** for complex navigation logic
4. **Dynamic obstacles** (moving objects in the Gazebo world)
5. **ROS 2 lifecycle nodes** — understanding managed nodes
6. **Explore the Nav2 source code** — [Nav2 GitHub](https://github.com/ros-planning/navigation2)
7. **SLAM Toolbox advanced features** — serialized mapping, merging maps

## References

- [SLAM Toolbox Documentation](https://github.com/SteveMacenski/slam_toolbox)
- [Nav2 Documentation](https://docs.nav2.org/)
- [ROS 2 Jazzy Tutorials](https://docs.ros.org/en/jazzy/Tutorials.html)
- [Articubot One](https://github.com/joshnewans/articubot_one) — Reference project
