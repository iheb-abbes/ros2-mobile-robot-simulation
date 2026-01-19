import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from full_interfaces.msg import SystemStatus
from full_interfaces.action import ExecuteTask
from rclpy.qos import qos_profile_sensor_data

class MissionControlNode(Node):
    def __init__(self):
        super().__init__('mission_control_node')
        
        # --- Parameter Reader ---
        self.declare_parameter('max_speed', 0.5)
        self.max_speed = self.get_parameter('max_speed').get_parameter_value().double_value
        self.get_logger().info(f'Mission Control initialized with Max Speed: {self.max_speed} m/s')

        # --- Topic Subscriber ---
        self.subscription = self.create_subscription(
            SystemStatus,
            '/battery_level',
            self.status_callback,
            qos_profile_sensor_data
        )
        
        # --- Action Client ---
        self.action_client = ActionClient(self, ExecuteTask, '/navigate_to_point')
        self.timer_action = self.create_timer(10.0, self.send_goal_if_ready)
        self.goal_sent = False

    def status_callback(self, msg):
        """Callback for receiving battery status updates."""
        if msg.battery_level < 15.0:
            self.get_logger().error(f"CRITICAL: Battery at {msg.battery_level:.1f}%! Aborting mission.")
        else:
            # Check the parameter value every time data comes in
            self.max_speed = self.get_parameter('max_speed').get_parameter_value().double_value
            self.get_logger().info(f'Current Battery Status: {msg.status_message} (Speed: {self.max_speed} m/s)')

    def send_goal_if_ready(self):
        """Sends a navigation goal to the Action Server."""
        if self.goal_sent:
            return
            
        self.get_logger().info('Waiting for Action Server...')
        self.action_client.wait_for_server()
        
        goal_msg = ExecuteTask.Goal()
        goal_msg.target_x = 5.0
        goal_msg.target_y = 2.5
        
        self.get_logger().info(f'Sending Goal: Navigate to ({goal_msg.target_x}, {goal_msg.target_y})')
        
        self.goal_handle_future = self.action_client.send_goal_async(
            goal_msg,
            feedback_callback=self.feedback_callback
        )
        self.goal_handle_future.add_done_callback(self.goal_response_callback)
        self.goal_sent = True # Prevent sending another goal until result is processed

    def goal_response_callback(self, future):
        """Called when the Action Server accepts or rejects the goal."""
        goal_handle = future.result()
        if not goal_handle.accepted:
            self.get_logger().info('Goal rejected by server.')
            self.goal_sent = False
            return

        self.get_logger().info('Goal accepted!')
        self._get_result_future = goal_handle.get_result_async()
        self._get_result_future.add_done_callback(self.get_result_callback)

    def get_result_callback(self, future):
        """Called when the final result of the action is received."""
        result = future.result().result
        if result.complete:
            self.get_logger().info(f'Navigation COMPLETE! Report: {result.final_report}')
        else:
            self.get_logger().info(f'Navigation FAILED. Report: {result.final_report}')
        self.goal_sent = False # Ready to send a new goal

    def feedback_callback(self, feedback_msg):
        """Called periodically to receive progress updates."""
        feedback = feedback_msg.feedback
        self.get_logger().info(f'Feedback: {feedback.distance_remaining:.2f} meters remaining.')


def main(args=None):
    rclpy.init(args=args)
    node = MissionControlNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
