#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped
from visualization_msgs.msg import MarkerArray, Marker

class VisualizationNode(Node):
    def __init__(self) -> None:
        super().__init__('visualization_node')
        
        # Publishers
        self.robot_viz_pub = self.create_publisher(
            MarkerArray, '/robot_markers', 10)
        
        # Subscribers
        self.robot1_pose = None
        self.robot2_pose = None
        
        self.pose_sub_1 = self.create_subscription(
            PoseStamped, '/robot_1/pose', 
            lambda msg: setattr(self, 'robot1_pose', msg), 10)
        self.pose_sub_2 = self.create_subscription(
            PoseStamped, '/robot_2/pose', 
            lambda msg: setattr(self, 'robot2_pose', msg), 10)
        
        # Timer for visualization updates
        self.viz_timer = self.create_timer(0.1, self.publish_robot_markers)
        
        self.get_logger().info('Visualization node initialized')
    
    def create_robot_marker(self, robot_id: int, pose: PoseStamped) -> Marker:
        """Create a marker for robot visualization"""
        if not pose:
            return None
        
        marker = Marker()
        marker.header = pose.header
        marker.ns = 'robots'
        marker.id = robot_id
        marker.type = Marker.ARROW
        marker.action = Marker.ADD
        
        # Set position
        marker.pose = pose.pose
        
        # Set size
        marker.scale.x = 0.5  # Length
        marker.scale.y = 0.1  # Width
        marker.scale.z = 0.1  # Height
        
        # Set color (red for robot 1, blue for robot 2)
        if robot_id == 1:
            marker.color.r = 1.0
            marker.color.g = 0.0
            marker.color.b = 0.0
        else:
            marker.color.r = 0.0
            marker.color.g = 0.0
            marker.color.b = 1.0
        marker.color.a = 1.0
        
        return marker
    
    def publish_robot_markers(self) -> None:
        """Publish robot visualization markers"""
        marker_array = MarkerArray()
        
        # Robot 1
        marker1 = self.create_robot_marker(1, self.robot1_pose)
        if marker1:
            marker_array.markers.append(marker1)
        
        # Robot 2
        marker2 = self.create_robot_marker(2, self.robot2_pose)
        if marker2:
            marker_array.markers.append(marker2)
        
        if marker_array.markers:
            self.robot_viz_pub.publish(marker_array)

def main(args=None) -> None:
    rclpy.init(args=args)
    
    visualization_node = VisualizationNode()
    rclpy.spin(visualization_node)
    
    visualization_node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()