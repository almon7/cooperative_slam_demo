#!/usr/bin/env python3
import sys
from typing import Tuple

import numpy as np
import rclpy
from geometry_msgs.msg import PoseStamped, Twist
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from visualization_msgs.msg import Marker, MarkerArray


class RobotNode(Node):
    def __init__(self, robot_id: int) -> None:
        super().__init__(f"robot_{robot_id}")

        self.robot_id = robot_id
        self.position = np.array([0.0, 0.0])
        self.orientation = 0.0
        self.other_robot_pos = np.array([0.0, 0.0])

        # Initialize position based on robot ID
        if robot_id == 1:
            self.position = np.array([-1.0, -1.0])
        else:
            self.position = np.array([1.0, -1.0])

        # Potential field parameters
        self.K_att = 2.0  # Attraction to unexplored areas
        self.K_rep = 4.0  # Repulsion from obstacles
        self.K_robot = 2.0  # Repulsion from other robot
        self.d_obs_influence = 1.0  # Obstacle influence distance
        self.d_robot_influence = 2  # Robot influence distance

        # Velocity limits
        self.max_linear_vel = 0.5
        self.max_angular_vel = 1.0

        # Publishers
        self.vel_pub = self.create_publisher(Twist, f"/robot_{robot_id}/cmd_vel", 10)
        self.pose_pub = self.create_publisher(PoseStamped, f"/robot_{robot_id}/pose", 10)
        self.detected_points_pub = self.create_publisher(MarkerArray, f"/robot_{robot_id}/detected_points", 10)

        # Subscribers
        self.lidar_sub = self.create_subscription(LaserScan, f"/robot_{robot_id}/scan", self.lidar_callback, 10)

        # Subscribe to other robot's position
        other_id = 2 if robot_id == 1 else 1
        self.other_robot_sub = self.create_subscription(
            PoseStamped, f"/robot_{other_id}/pose", self.other_robot_callback, 10
        )

        # Timer for control loop
        self.control_timer = self.create_timer(0.1, self.control_loop)

        # Timer for publishing pose
        self.pose_timer = self.create_timer(0.05, self.publish_pose)

        # Storage for detected obstacles
        self.obstacle_points: list = []
        self.lidar_data: list = []

        self.get_logger().info(f"Robot {robot_id} initialized at position {self.position}")

    def lidar_callback(self, msg: LaserScan):
        """Process lidar data and extract obstacle points"""
        self.obstacle_points = []

        angle = msg.angle_min
        for i, distance in enumerate(msg.ranges):
            if distance <= msg.range_max and distance > msg.range_min:
                # Convert to world coordinates
                x = self.position[0] + distance * np.cos(self.orientation + angle)
                y = self.position[1] + distance * np.sin(self.orientation + angle)
                if distance < self.d_obs_influence:
                    self.obstacle_points.append((x, y))
                self.lidar_data.append((1 if distance < msg.range_max else 0, self.orientation + angle))
            angle += msg.angle_increment

        # Publish detected points for visualization
        self.publish_detected_points()

    def other_robot_callback(self, msg: PoseStamped):
        """Update other robot's position"""
        self.other_robot_pos = np.array([msg.pose.position.x, msg.pose.position.y])

    def calculate_potential_field(self) -> Tuple[float, float]:
        """Calculate resulting force from potential fields"""
        total_force = np.array([0.0, 0.0])

        if self.lidar_data:
            largest_empty_area = {"width": 0, "start_angle": 0.0}
            for i, (is_free, angle) in enumerate(self.lidar_data):
                if not is_free:
                    # Count consecutive empty readings
                    count = 1
                    while i + count < len(self.lidar_data) and not self.lidar_data[i + count][0]:
                        count += 1
                    largest_empty_area = max(
                        largest_empty_area, largest_empty_area.get("width", 0), count
                    )  # type: ignore

        # Attractive force towards unexplored areas (empty lidar readings)
        # For simplicity, we'll use a frontier-based approach
        # Attract to the furthest detected point
        if self.obstacle_points:
            distances = [np.linalg.norm(np.array(p) - self.position) for p in self.obstacle_points]
            furthest_idx = np.argmax(distances)
            furthest_point = np.array(self.obstacle_points[furthest_idx])

            direction = furthest_point - self.position
            if np.linalg.norm(direction) > 0:
                direction = direction / np.linalg.norm(direction)
                total_force += self.K_att * direction

        # Repulsive force from obstacles
        for obstacle in self.obstacle_points:
            obs_vec = self.position - np.array(obstacle)
            distance = np.linalg.norm(obs_vec)

            if distance < self.d_obs_influence and distance > 0:
                direction = obs_vec / distance
                magnitude = self.K_rep * distance
                total_force += magnitude * direction

        # Repulsive force from other robot
        robot_vec = self.position - self.other_robot_pos
        robot_distance = np.linalg.norm(robot_vec)

        if robot_distance < self.d_robot_influence and robot_distance > 0:
            direction = robot_vec / robot_distance
            magnitude = self.K_robot * robot_distance
            total_force += magnitude * direction

        return total_force[0], total_force[1]

    def control_loop(self) -> None:
        """Main control loop using potential fields"""
        # Calculate potential field forces
        fx, fy = self.calculate_potential_field()

        # Convert to velocity commands
        vel_msg = Twist()

        # Linear velocity proportional to force magnitude
        force_magnitude = np.sqrt(fx**2 + fy**2)
        if force_magnitude > 0:
            vel_msg.linear.x = min(self.max_linear_vel, force_magnitude * 0.1)

            # Angular velocity to align with force direction
            desired_angle = np.arctan2(fy, fx)
            angle_error = desired_angle - self.orientation

            # Normalize angle error to [-pi, pi]
            while angle_error > np.pi:
                angle_error -= 2 * np.pi
            while angle_error < -np.pi:
                angle_error += 2 * np.pi

            vel_msg.angular.z = np.clip(angle_error * 2.0, -self.max_angular_vel, self.max_angular_vel)

        # Update position (simple integration for simulation)
        dt = 0.1
        self.position[0] += vel_msg.linear.x * np.cos(self.orientation) * dt
        self.position[1] += vel_msg.linear.x * np.sin(self.orientation) * dt
        self.orientation += vel_msg.angular.z * dt

        # Publish velocity command
        self.vel_pub.publish(vel_msg)

    def publish_pose(self) -> None:
        """Publish current robot pose"""
        pose_msg = PoseStamped()
        pose_msg.header.stamp = self.get_clock().now().to_msg()
        pose_msg.header.frame_id = "map"
        pose_msg.pose.position.x = self.position[0]
        pose_msg.pose.position.y = self.position[1]
        pose_msg.pose.position.z = 0.0

        # Convert orientation to quaternion
        pose_msg.pose.orientation.z = np.sin(self.orientation / 2)
        pose_msg.pose.orientation.w = np.cos(self.orientation / 2)

        self.pose_pub.publish(pose_msg)

    def publish_detected_points(self) -> None:
        """Publish detected obstacle points for visualization"""
        marker_array = MarkerArray()

        for i, point in enumerate(self.obstacle_points):
            marker = Marker()
            marker.header.frame_id = "map"
            marker.header.stamp = self.get_clock().now().to_msg()
            marker.ns = f"robot_{self.robot_id}_obstacles"
            marker.id = i
            marker.type = Marker.SPHERE
            marker.action = Marker.ADD
            marker.pose.position.x = point[0]
            marker.pose.position.y = point[1]
            marker.pose.position.z = 0.0
            marker.scale.x = 0.05
            marker.scale.y = 0.05
            marker.scale.z = 0.05
            marker.color.r = 1.0 if self.robot_id == 1 else 0.0
            marker.color.g = 0.0
            marker.color.b = 0.0 if self.robot_id == 1 else 1.0
            marker.color.a = 0.7
            marker.lifetime.sec = 1

            marker_array.markers.append(marker)

        self.detected_points_pub.publish(marker_array)


def main(args=None) -> None:
    """Main function to initialize the robot node"""
    rclpy.init(args=args)

    # Get robot ID from command line or default to 1

    robot_id = int(sys.argv[1]) if len(sys.argv) > 1 else 1

    robot_node = RobotNode(robot_id)
    rclpy.spin(robot_node)

    robot_node.destroy_node()
    rclpy.shutdown()


if __name__ == "__main__":
    main()
