# Exercise 4 - Follow green, stop on blue

import threading
import time
import cv2
import numpy as np
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import signal


class Robot(Node):
    def __init__(self):
        super().__init__('robot')

        self.publisher = self.create_publisher(Twist, '/cmd_vel', 10)

        self.bridge = CvBridge()
        self.sensitivity = 10
        self.min_area = 4000
        self.target_area = 15000

        self.subscription = self.create_subscription(
            Image,
            '/camera/image_raw',
            self.callback,
            10
        )

        self.forward = Twist()
        self.forward.linear.x = 0.2

        self.backward = Twist()
        self.backward.linear.x = -0.2

        self.stop_msg = Twist()

        cv2.namedWindow('camera_Feed', cv2.WINDOW_NORMAL)
        cv2.resizeWindow('camera_Feed', 320, 240)

    def callback(self, data):
        image = self.bridge.imgmsg_to_cv2(data, 'bgr8')
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)

        # Green
        lower_green = np.array([60 - self.sensitivity, 100, 100])
        upper_green = np.array([60 + self.sensitivity, 255, 255])
        green_mask = cv2.inRange(hsv, lower_green, upper_green)

        # Blue
        lower_blue = np.array([120 - self.sensitivity, 100, 100])
        upper_blue = np.array([120 + self.sensitivity, 255, 255])
        blue_mask = cv2.inRange(hsv, lower_blue, upper_blue)

        green_contours, _ = cv2.findContours(
            green_mask, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE
        )

        blue_contours, _ = cv2.findContours(
            blue_mask, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE
        )

        # If blue detected → STOP
        if len(blue_contours) > 0:
            c_blue = max(blue_contours, key=cv2.contourArea)
            if cv2.contourArea(c_blue) > self.min_area:
                print("Blue detected - STOP")
                self.publisher.publish(self.stop_msg)
                return

        # Follow green
        if len(green_contours) > 0:
            c = max(green_contours, key=cv2.contourArea)
            area = cv2.contourArea(c)

            if area > self.min_area:
                if area > self.target_area:
                    print("Too close - moving backward")
                    self.publisher.publish(self.backward)
                else:
                    print("Following green")
                    self.publisher.publish(self.forward)
                return

        # Default stop
        self.publisher.publish(self.stop_msg)

        cv2.imshow('camera_Feed', image)
        cv2.waitKey(3)

    def stop(self):
        self.publisher.publish(self.stop_msg)


def main():
    rclpy.init(args=None)
    robot = Robot()
    rclpy.spin(robot)
    cv2.destroyAllWindows()


if __name__ == '__main__':
    main()