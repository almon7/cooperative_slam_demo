from launch import LaunchDescription  # type: ignore
from launch.actions import TimerAction
from launch_ros.actions import Node


def generate_launch_description():
    # Environment node
    environment_node = Node(
        package="robot_exploration",
        executable="environment_node",
        name="environment_node",
        output="screen",
    )

    # Robot 1
    robot1_node = Node(
        package="robot_exploration",
        executable="robot_node",
        name="robot_1",
        output="screen",
        arguments=["1"],
    )

    # Robot 2
    robot2_node = Node(
        package="robot_exploration",
        executable="robot_node",
        name="robot_2",
        output="screen",
        arguments=["2"],
    )

    # Visualization node
    viz_node = Node(
        package="robot_exploration",
        executable="visualization_node",
        name="visualization_node",
        output="screen",
    )

    # RViz2
    rviz_node = Node(
        package="rviz2",
        executable="rviz2",
        name="rviz2",
        arguments=["-d", "/workspace/src/rviz_config.rviz"],
        output="screen",
    )

    return LaunchDescription(
        [
            environment_node,
            TimerAction(period=1.0, actions=[robot1_node]),
            TimerAction(period=1.5, actions=[robot2_node]),
            TimerAction(period=2.0, actions=[viz_node]),
            TimerAction(period=3.0, actions=[rviz_node]),
        ]
    )
