import rclpy
from rclpy.node import Node
from rclpy.action import ActionServer
from full_interfaces.srv import SystemCheck
from full_interfaces.action import ExecuteTask
import time

class RobotBaseServerNode(Node):
    def __init__(self):
        super().__init__('robot_base_server_node')
        
        # --- Parameter Declaration ---
        self.declare_parameter('max_speed', 0.5)
        self.max_speed = self.get_parameter('max_speed').get_parameter_value().double_value
        self.get_logger().info(f'Server initialized with Max Speed: {self.max_speed} m/s')

        # --- Service Server ---
        self.srv = self.create_service(SystemCheck, '/check_localization', self.system_check_callback)
        self.get_logger().info('Localization Service Server is running.')

        # --- Action Server ---
        self.action_server = ActionServer(
            self,
            ExecuteTask,
            '/navigate_to_point',
            self.execute_goal_callback
        )
        self.get_logger().info('Navigation Action Server is running.')

    def system_check_callback(self, request, response):
        """Handles SystemCheck service requests."""
        self.get_logger().info(f'Incoming Service Request for: {request.component_name}')
        
        # Simulate check logic
        if 'LIDAR' in request.component_name:
            response.success = True
            response.info_message = "LIDAR online and calibrated."
        else:
            response.success = False
            response.info_message = "Component not found or error."
            
        return response

    def execute_goal_callback(self, goal_handle):
        """Executes the received navigation goal."""
        self.get_logger().info(f'Executing Goal: Navigate to ({goal_handle.request.target_x}, {goal_handle.request.target_y})')
        
        # Get current max speed parameter value
        self.max_speed = self.get_parameter('max_speed').get_parameter_value().double_value
        self.get_logger().info(f'Using Max Speed: {self.max_speed} m/s for this mission.')

        target_x = goal_handle.request.target_x
        target_y = goal_handle.request.target_y
        
        distance_total = (target_x**2 + target_y**2)**0.5 # Simple Euclidean distance
        distance_remaining = distance_total
        
        # Loop to simulate movement and send feedback
        while distance_remaining > 0.1:
            if goal_handle.is_cancel_requested:
                goal_handle.canceled()
                self.get_logger().info('Goal canceled by client.')
                return ExecuteTask.Result(complete=False, final_report="Mission canceled.")

            # Decrease distance and send feedback
            distance_remaining -= self.max_speed * 1.0  # Assumes 1 second timer for movement step
            
            feedback_msg = ExecuteTask.Feedback()
            feedback_msg.distance_remaining = max(0.0, distance_remaining)
            goal_handle.publish_feedback(feedback_msg)
            
            self.get_logger().info(f'Publishing Feedback: {distance_remaining:.2f} meters left.')
            time.sleep(1.0) # Wait for 1 second

        goal_handle.succeed()
        result = ExecuteTask.Result()
        result.complete = True
        result.final_report = f"Reached target ({target_x}, {target_y}) successfully."
        self.get_logger().info('Goal succeeded!')
        return result


def main(args=None):
    rclpy.init(args=args)
    node = RobotBaseServerNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
