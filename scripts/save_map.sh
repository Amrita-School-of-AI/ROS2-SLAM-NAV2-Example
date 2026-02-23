#!/bin/bash
# ============================================================
# Save Map Script
# ============================================================
#
# Saves the current SLAM map to a file.
#
# Usage:
#   ./save_map.sh                       # saves to maps/my_map
#   ./save_map.sh my_custom_map_name    # saves to maps/my_custom_map_name
#
# This creates two files:
#   - <name>.pgm  — the map image (grayscale: white=free, black=occupied, grey=unknown)
#   - <name>.yaml — metadata (resolution, origin, thresholds)
#
# Prerequisites:
#   - SLAM Toolbox must be running (slam.launch.py)
#   - The /map topic must be publishing
# ============================================================

set -e

# Get the directory where this script lives
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Default map name
MAP_NAME="${1:-my_map}"

# Save directory (the maps/ folder in the package)
# When running from the workspace, save to the source maps/ directory
MAPS_DIR="${SCRIPT_DIR}/../maps"
mkdir -p "${MAPS_DIR}"

MAP_PATH="${MAPS_DIR}/${MAP_NAME}"

echo ""
echo "╔══════════════════════════════════════════════════╗"
echo "║          Saving SLAM Map                         ║"
echo "╠══════════════════════════════════════════════════╣"
echo "║  Map name: ${MAP_NAME}"
echo "║  Save path: ${MAP_PATH}"
echo "╚══════════════════════════════════════════════════╝"
echo ""

# Use nav2_map_server's map_saver_cli to save the current map
ros2 run nav2_map_server map_saver_cli -f "${MAP_PATH}" --ros-args -p use_sim_time:=true

echo ""
echo "✅ Map saved successfully!"
echo ""
echo "Files created:"
echo "  📄 ${MAP_PATH}.pgm   (map image)"
echo "  📄 ${MAP_PATH}.yaml  (map metadata)"
echo ""
echo "To use this map for navigation:"
echo "  ros2 launch br2_navigation navigation.launch.py map:=${MAP_PATH}.yaml"
echo ""
