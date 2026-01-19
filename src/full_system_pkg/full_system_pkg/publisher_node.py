import rclpy
from rclpy.node import Node
from full_interfaces.msg import SystemStatus
from full_interfaces.srv import SystemCheck
import random

class SensorPublisherNode(Node):
    def __init__(self):
        super().__init__('sensor_publisher_node')
        
        # --- Topic Publisher ---
        self.publisher_ = self.create_publisher(SystemStatus, '/battery_level', 10)
        self.timer_topic = self.create_timer(1.0, self.publish_status)
        self.get_logger().info('Battery Status Publisher started.')

        # --- Service Client ---
        self.cli = self.create_client(SystemCheck, '/check_localization')
        while not self.cli.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('Localization Service not available, waiting...')
        self.timer_service = self.create_timer(5.0, self.call_localization_check)

        self.battery_level = 100.0

    def publish_status(self):
        """Publishes a SystemStatus message."""
        msg = SystemStatus()
        msg.component_id = 10
        self.battery_level -= 0.1 # Simulate discharge
        msg.battery_level = self.battery_level
        
        if self.battery_level > 20:
            msg.status_message = "OK"
        else:
            msg.status_message = "LOW - Seeking Charge"
            
        self.publisher_.publish(msg)
        self.get_logger().info(f'Publishing Battery: {msg.battery_level:.1f}% ({msg.status_message})')

    def call_localization_check(self):
        """Calls the localization check service."""
        req = SystemCheck.Request()
        req.component_name = 'LIDAR_unit'
        
        # Call the service asynchronously
        self.future = self.cli.call_async(req)
        self.future.add_done_callback(self.service_response_callback)

    def service_response_callback(self, future):
        """Handles the response from the localization service."""
        try:
            response = future.result()
            if response.success:
                self.get_logger().info(f'Localization Check SUCCESS: {response.info_message}')
            else:
                self.get_logger().warn(f'Localization Check FAILED: {response.info_message}')
        except Exception as e:
            self.get_logger().error(f'Service call failed {e}')


def main(args=None):
    rclpy.init(args=args)
    node = SensorPublisherNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
