#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from std_srvs.srv import Trigger

class ListenerSubscriber(Node):
    def __init__(self):
        super().__init__('listener_node')
        self.subscription = self.create_subscription(
            String,
            'detected_color',
            self.listener_callback,
            10)
        self.arm_client = self.create_client(Trigger, 'move_arm_to_red')
        self.called = False  # Prevent repeated calls while still seeing red

    def listener_callback(self, msg):
        if msg.data == "red" and not self.called:
            self.get_logger().info('Red detected! Calling arm service...')
            self.called = True  # Prevent multiple calls while still seeing red
            while not self.arm_client.wait_for_service(timeout_sec=1.0):
                self.get_logger().info('Waiting for arm service...')
            req = Trigger.Request()
            future = self.arm_client.call_async(req)
            future.add_done_callback(self.service_response_callback)
        elif msg.data != "red":
            self.called = False  # Reset when no red detected

    def service_response_callback(self, future):
        try:
            response = future.result()
            if response.success:
                self.get_logger().info('Arm moved successfully!')
            else:
                self.get_logger().warn(f'Arm service failed: {response.message}')
        except Exception as e:
            self.get_logger().error(f'Service call failed: {e}')

def main(args=None):
    rclpy.init(args=args)
    node = ListenerSubscriber()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
