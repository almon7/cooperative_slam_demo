run: 
	bash -c "docker compose exec app /bin/bash -c 'cd /workspace && \
	source /opt/ros/humble/setup.bash && \
	source install/setup.bash && \
	ros2 launch robot_exploration exploration.launch.py'"

	bash -c "docker compose exec app /bin/bash -c 'cd /workspace && \
	source /opt/ros/humble/setup.bash && \
	source install/setup.bash && \
	ros2 run rviz2 rviz2'"