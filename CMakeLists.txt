cmake_minimum_required(VERSION 3.5)
project(br2_navigation)

find_package(ament_cmake REQUIRED)

# Install all resource directories
install(DIRECTORY
  description
  config
  launch
  rviz
  worlds
  maps
  DESTINATION share/${PROJECT_NAME}
)

# Install scripts as executables
install(PROGRAMS
  scripts/save_map.sh
  DESTINATION lib/${PROJECT_NAME}
)

ament_package()
