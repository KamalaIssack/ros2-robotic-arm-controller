#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from std_srvs.srv import Trigger
import time
from Arm_Lib import Arm_Device

# Get DOFBOT object
Arm = Arm_Device()
time.sleep(.1)
Arm.Arm_serial_set_torque(1)

class ArmServiceNode(Node):
    def __init__(self):
        super().__init__('arm_service_node')
        self.srv = self.create_service(Trigger, 'move_arm_to_red', self.move_arm_callback)
        self.get_logger().info("Arm service is ready!")

    def move_arm_callback(self, request, response):
        # Simulate/perform arm movement
        self.get_logger().info("Striking a straight pose to indicate the observance of the red color!")
        angles = [87, 90, 90, 90, 90, 160]  # joint angles
        move_time_ms = 10000
        Arm.Arm_serial_servo_write6_array(angles, move_time_ms)
        time.sleep(move_time_ms / 1000.0 + 0.05)  # Wait for the move to finish.

        # Fill out response (required)
        response.success = True
        response.message = "Struck a pose to acknowledge the presence of the red color."
        return response

def main(args=None):
    rclpy.init(args=args)
    node = ArmServiceNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
