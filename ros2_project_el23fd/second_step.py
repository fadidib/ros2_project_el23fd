# Exercise 2 - Filter green only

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

        filtered = cv2.bitwise_and(image, image, mask=mask)

        cv2.imshow('camera_Feed', filtered)
        cv2.waitKey(3)


def main():
    rclpy.init(args=None)
    node = ColourIdentifier()
    rclpy.spin(node)
    cv2.destroyAllWindows()


if __name__ == '__main__':
    main()