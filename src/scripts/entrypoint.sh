xhost +local:docker
source /opt/ros/humble/setup.bash
colcon build --packages-select robot_exploration
source install/setup.bash
ros2 launch robot_exploration exploration.launch.py
ros2 run rviz2 rviz2