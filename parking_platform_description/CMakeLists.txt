cmake_minimum_required(VERSION 3.0.2)
project(parking_platform_description)

find_package(catkin REQUIRED COMPONENTS
  rospy
  geometry_msgs
  nav_msgs
  tf
)

catkin_package(
  CATKIN_DEPENDS rospy geometry_msgs nav_msgs tf
)

catkin_install_python(PROGRAMS
  scripts/targeted_park.py
  DESTINATION ${CATKIN_PACKAGE_BIN_DESTINATION}
)

install(DIRECTORY launch urdf worlds
  DESTINATION ${CATKIN_PACKAGE_SHARE_DESTINATION}
)
