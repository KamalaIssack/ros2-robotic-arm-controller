#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from std_msgs.msg import String
from camera_interfaces.action import MoveArm

class ActionClientNode(Node):
    def __init__(self):
        super().__init__('action_client_node')
        self._client = ActionClient(self, MoveArm, 'move_arm')
        self.create_subscription(String, 'detected_color', self.color_cb, 10)
        self.get_logger().info("Action Client initialized")

    def color_cb(self, msg):
        color = msg.data.lower().strip()
        if color in ('red', 'blue', 'green'):
            self.send_goal(color)

    def send_goal(self, position):
        if not self._client.wait_for_server(timeout_sec=2.0):
            self.get_logger().error('Server unavailable')
            return

        goal = MoveArm.Goal()
        goal.position = position

        self.get_logger().info(f"Sending goal: move to {position}")
        send_future = self._client.send_goal_async(
            goal, feedback_callback=self.feedback_cb
        )
        send_future.add_done_callback(self.goal_response_cb)

    def goal_response_cb(self, future):
        goal_handle = future.result()
        if not goal_handle.accepted:
            self.get_logger().error('Goal rejected')
            return
        self.get_logger().info('Arm starting to move...')
        result_future = goal_handle.get_result_async()
        result_future.add_done_callback(self.result_cb)

    def feedback_cb(self, feedback_msg):
        fb = feedback_msg.feedback
        try:
            self.get_logger().info(f"[feedback] {fb.status_message}")
        except AttributeError:
            # older feedback without status_message
            pass

    def result_cb(self, future):
        result = future.result().result
        if result.success:
            self.get_logger().info(result.message)
        else:
            self.get_logger().error(result.message)

def main():
    rclpy.init()
    node = ActionClientNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
