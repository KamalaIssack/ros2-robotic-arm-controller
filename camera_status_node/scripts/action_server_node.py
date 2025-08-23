#!/usr/bin/env python3
import time
import rclpy
from rclpy.node import Node
from rclpy.action import ActionServer
from camera_interfaces.action import MoveArm
from Arm_Lib import Arm_Device

class ActionServerNode(Node):
    def __init__(self):
        super().__init__('action_server_node')
        self.arm = Arm_Device()
        time.sleep(0.5)
        self.arm.Arm_serial_set_torque(1)

        self._server = ActionServer(
            self,
            MoveArm,
            'move_arm',
            self.execute_callback
        )
        self.get_logger().info("Action Server ready")

    def execute_callback(self, goal_handle):
        cmd = goal_handle.request.position
        self.get_logger().info(f'Executing move to: {cmd}')

        # initial feedback
        fb = MoveArm.Feedback()
        fb.status_message = f"Starting move to {cmd}"
        # optional: publish a dummy angle vector if you kept that field
        try:
            fb.current_joint_angles = [0.0]*6
        except AttributeError:
            pass
        goal_handle.publish_feedback(fb)

        # choose a target and move
        move_time_ms = 5000
        if cmd == 'red':
            target_angles = [90, 60, 60, 60, 90, 160]
        else:
            target_angles = [90, 90, 90, 90, 90, 160]

        self.arm.Arm_serial_servo_write6_array(target_angles, move_time_ms)

        # simple progress feedback while waiting
        steps = 5
        for i in range(steps):
            time.sleep(move_time_ms/1000.0/steps)
            fb.status_message = f"Moving... {int((i+1)/steps*100)}%"
            goal_handle.publish_feedback(fb)

        # done
        goal_handle.succeed()
        result = MoveArm.Result()
        result.success = True
        result.message = f"Arm moved to {cmd}"
        return result

def main():
    rclpy.init()
    node = ActionServerNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()

