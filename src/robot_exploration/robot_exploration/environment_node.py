#!/usr/bin/env python3
from geometry_msgs.msg import Point

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import PoseStamped
from visualization_msgs.msg import MarkerArray, Marker
import numpy as np
import math

class EnvironmentNode(Node):
    def __init__(self):
        super().__init__('environment_node')
        
        # Define simple 2D environment with walls and obstacles
        self.walls = [
            # Outer walls (10x10 box)
            ((-5, -5), (-5, 5)),
            ((-5, 5), (5, 5)),
            ((5, 5), (5, -5)),
            ((5, -5), (-5, -5)),
            # Internal obstacles
            ((-2, 0), (0, 0)),
            ((0, 0), (0, 2)),
            ((2, 1), (3, 1)),
            ((3, 1), (3, -1)),
        ]
        
        # Lidar parameters
        self.lidar_range = 3.0
        self.lidar_angle_min = -np.pi
        self.lidar_angle_max = np.pi
        self.lidar_angle_increment = 0.1
        
        # Publishers for lidar data
        self.lidar_pub_1 = self.create_publisher(
            LaserScan, '/robot_1/scan', 10)
        self.lidar_pub_2 = self.create_publisher(
            LaserScan, '/robot_2/scan', 10)
        
        # Publishers for environment visualization
        self.env_viz_pub = self.create_publisher(
            MarkerArray, '/environment_markers', 10)
        
        # Subscribers for robot poses
        self.robot1_pose = None
        self.robot2_pose = None
        
        self.pose_sub_1 = self.create_subscription(
            PoseStamped, '/robot_1/pose', 
            lambda msg: setattr(self, 'robot1_pose', msg), 10)
        self.pose_sub_2 = self.create_subscription(
            PoseStamped, '/robot_2/pose', 
            lambda msg: setattr(self, 'robot2_pose', msg), 10)
        
        # Timer for lidar simulation
        self.lidar_timer = self.create_timer(0.1, self.simulate_lidar)
        
        # Timer for environment visualization
        self.viz_timer = self.create_timer(1.0, self.publish_environment)
        
        self.get_logger().info('Environment node initialized')
    
    def line_intersection(self, p1: tuple, p2: tuple, p3: tuple, p4: tuple) -> tuple | None:
        """Check if line segments (p1,p2) and (p3,p4) intersect"""
        x1, y1 = p1
        x2, y2 = p2
        x3, y3 = p3
        x4, y4 = p4
        
        denom = (x1-x2)*(y3-y4) - (y1-y2)*(x3-x4)
        if abs(denom) < 1e-10:
            return None
        
        t = ((x1-x3)*(y3-y4) - (y1-y3)*(x3-x4)) / denom
        u = -((x1-x2)*(y1-y3) - (y1-y2)*(x1-x3)) / denom
        
        if 0 <= t <= 1 and 0 <= u <= 1:
            x = x1 + t*(x2-x1)
            y = y1 + t*(y2-y1)
            return (x, y)
        
        return None
    
    def cast_ray(self, origin: tuple, angle: float, max_range: float) -> float:
        """Cast a ray from origin at given angle and return distance to nearest obstacle"""
        ray_end = (
            origin[0] + max_range * np.cos(angle),
            origin[1] + max_range * np.sin(angle)
        )
        
        min_distance = max_range
        
        for wall in self.walls:
            intersection = self.line_intersection(origin, ray_end, wall[0], wall[1])
            if intersection:
                distance = np.sqrt((intersection[0] - origin[0])**2 + 
                                 (intersection[1] - origin[1])**2)
                min_distance = min(min_distance, distance)
        
        return min_distance
    
    def simulate_lidar_for_robot(self, robot_pose: PoseStamped) -> LaserScan:
        """Simulate lidar scan for a robot at given pose"""
        if not robot_pose:
            return None
        
        # Extract position and orientation
        x = robot_pose.pose.position.x
        y = robot_pose.pose.position.y
        # Simple quaternion to euler (assuming only z rotation)
        theta = 2 * np.arctan2(robot_pose.pose.orientation.z, 
                              robot_pose.pose.orientation.w)
        
        origin = (x, y)
        
        # Create LaserScan message
        scan = LaserScan()
        scan.header = robot_pose.header
        scan.angle_min = self.lidar_angle_min
        scan.angle_max = self.lidar_angle_max
        scan.angle_increment = self.lidar_angle_increment
        scan.range_min = 0.1
        scan.range_max = self.lidar_range
        
        # Simulate lidar rays
        ranges = []
        angle = self.lidar_angle_min
        while angle <= self.lidar_angle_max:
            world_angle = angle + theta
            distance = self.cast_ray(origin, world_angle, self.lidar_range)
            ranges.append(distance)
            angle += self.lidar_angle_increment
        
        scan.ranges = ranges
        return scan
    
    def simulate_lidar(self) -> None:
        """Simulate and publish lidar data for both robots"""
        # Robot 1
        scan1 = self.simulate_lidar_for_robot(self.robot1_pose)
        if scan1:
            self.lidar_pub_1.publish(scan1)
        
        # Robot 2
        scan2 = self.simulate_lidar_for_robot(self.robot2_pose)
        if scan2:
            self.lidar_pub_2.publish(scan2)
    
    def publish_environment(self) -> None:
        """Publish environment visualization markers"""
        marker_array = MarkerArray()
        
        # Create markers for walls
        for i, wall in enumerate(self.walls):
            marker = Marker()
            marker.header.frame_id = 'map'
            marker.header.stamp = self.get_clock().now().to_msg()
            marker.ns = 'walls'
            marker.id = i
            marker.type = Marker.LINE_STRIP
            marker.action = Marker.ADD
            
            # Add wall endpoints
            p1 = Point()
            p1.x = float(wall[0][0])
            p1.y = float(wall[0][1])
            p1.z = 0.0
            marker.points.append(p1)
            
            p2 = Point()
            p2.x = float(wall[1][0])
            p2.y = float(wall[1][1])
            p2.z = 0.0
            marker.points.append(p2)
            
            marker.scale.x = 0.1  # Line width
            marker.color.r = 0.5
            marker.color.g = 0.5
            marker.color.b = 0.5
            marker.color.a = 1.0
            
            marker_array.markers.append(marker)
        
        self.env_viz_pub.publish(marker_array)

def main(args=None) -> None:
    rclpy.init(args=args)
    
    environment_node = EnvironmentNode()
    rclpy.spin(environment_node)
    
    environment_node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()