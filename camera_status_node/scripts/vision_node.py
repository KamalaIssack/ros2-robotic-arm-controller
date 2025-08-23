#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
import cv2
import numpy as np
from std_msgs.msg import String

def find_working_camera(indices=[0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20]):
    """
    Try to open each index in 'indices' until you find one that returns
    a valid frame. Returns an opened cv2.VideoCapture or raises.
    """
    for idx in indices:
        cap = cv2.VideoCapture(idx)
        if cap.isOpened():
            ret, frame = cap.read()
            if ret:
                print(f"[VisionNode] Camera found at index {idx}")
                return cap
        cap.release()
    raise RuntimeError(
        "No working camera found on any of: " +
        ", ".join(str(i) for i in indices)
    )

class VisionNode(Node):
    def __init__(self):
        super().__init__('vision_node')

        # --- auto-detect camera ---
        try:
            self.cap = find_working_camera(indices=[0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20])
        except RuntimeError as e:
            self.get_logger().error(str(e))
            rclpy.shutdown()
            return

        self.publisher = self.create_publisher(String, 'detected_color', 10)
        self.timer = self.create_timer(2.0, self.timer_callback)
        self.get_logger().info("VisionNode started, publishing on 'detected_color'")

    def timer_callback(self):
        ret, frame = self.cap.read()
        if not ret:
            self.get_logger().error("Could not read frame from camera.")
            return

        frame, color_name = self.get_color(frame)

        msg = String()
        if 'name' in color_name:
            msg.data = color_name['name']
            self.publisher.publish(msg)
            self.get_logger().info(f'Publishing color: "{msg.data}"')
        else:
            msg.data = 'none'
            self.publisher.publish(msg)
            self.get_logger().info("No color detected in ROI.")

        cv2.imshow("Vision Result", frame)
        cv2.waitKey(1)

    def get_color(self, frame):
        """
        Draws a green 6cm×6cm window centered in the image (based on
        prior calibration of 80px == 3cm) and returns both the frame
        with the rectangle and a dict containing 'name' if red is detected.
        """
        color_name = {}

        # 1) resize to fixed resolution
        frame = cv2.resize(frame, (640, 480))

        # 2) compute pixels-per-cm from previous 80px==3cm calibration
        old_roi_px = 360 - 280    # = 80 px
        old_roi_cm = 3.0          # that covered 3 cm
        px_per_cm = old_roi_px / old_roi_cm  # ≈ 26.67 px/cm

        # 3) desired new ROI size: 6cm × 6cm
        new_roi_cm = 6.0
        new_px = int(px_per_cm * new_roi_cm)  # ≈ 160 px

        # 4) center coordinates
        h, w = frame.shape[:2]
        cx, cy = w // 2, h // 2
        half = new_px // 2
        x1, y1 = cx - half, cy - half
        x2, y2 = cx + half, cy + half

        # 5) convert to HSV and crop ROI
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        roi = hsv[y1:y2, x1:x2]

        # 6) draw the green rectangle on the BGR frame for display
        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)

        # 7) red‐detection masks
        lower_red1 = np.array([0, 100, 100])
        upper_red1 = np.array([10, 255, 255])
        lower_red2 = np.array([156, 100, 100])
        upper_red2 = np.array([180, 255, 255])

        mask1 = cv2.inRange(roi, lower_red1, upper_red1)
        mask2 = cv2.inRange(roi, lower_red2, upper_red2)
        red_mask = cv2.bitwise_or(mask1, mask2)

        red_px = cv2.countNonZero(red_mask)
        total_px = red_mask.size
        self.get_logger().info(f"Red pixels: {red_px}, Total: {total_px}")

        # 8) decide if 'red' is present
        if red_px > total_px * 0.2:
            color_name['name'] = 'red'

        return frame, color_name

def main(args=None):
    rclpy.init(args=args)
    node = VisionNode()
    # if camera failed during init, node.cap won't exist
    if not hasattr(node, 'cap') or node.cap is None:
        return

    try:
        rclpy.spin(node)
    finally:
        node.cap.release()
        cv2.destroyAllWindows()
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
