# Exercise 3 - Detect green and print message

import threading
import time
import cv2
import numpy as np
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import signal


class ColourIdentifier(Node):
    def __init__(self):
        super().__init__('colour_identifier')

        self.bridge = CvBridge()
        self.sensitivity = 10
        self.min_area = 5000
        self.green_found = False

        self.subscription = self.create_subscription(
            Image,
            '/camera/image_raw',
            self.callback,
            10
        )

        cv2.namedWindow('camera_Feed', cv2.WINDOW_NORMAL)
        cv2.resizeWindow('camera_Feed', 320, 240)

    def callback(self, data):
        image = self.bridge.imgmsg_to_cv2(data, 'bgr8')
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)

        lower_green = np.array([60 - self.sensitivity, 100, 100])
        upper_green = np.array([60 + self.sensitivity, 255, 255])

        mask = cv2.inRange(hsv, lower_green, upper_green)

        contours, _ = cv2.findContours(
            mask, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE
        )

        self.green_found = False

        if len(contours) > 0:
            c = max(contours, key=cv2.contourArea)
            area = cv2.contourArea(c)

            if area > self.min_area:
                self.green_found = True
                print("Green detected!")

                (x, y), radius = cv2.minEnclosingCircle(c)
                cv2.circle(image, (int(x), int(y)), int(radius), (0, 255, 0), 2)

        cv2.imshow('camera_Feed', image)
        cv2.waitKey(3)


def main():
    rclpy.init(args=None)
    node = ColourIdentifier()
    rclpy.spin(node)
    cv2.destroyAllWindows()


if __name__ == '__main__':
    main()