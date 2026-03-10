import threading
import sys, time
import cv2
import numpy as np
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist#, Vector3
from sensor_msgs.msg import Image
from cv_bridge import CvBridge, CvBridgeError
from rclpy.exceptions import ROSInterruptException
import signal


class Robot(Node):
    def __init__(self):
        super().__init__('robot')

        # Publisher for robot velocity
        self.publisher = self.create_publisher(Twist, '/cmd_vel', 10)

        # Colour detection flags
        self.green_flag = 0
        self.blue_flag = 0
        self.red_flag = 0

        # Movement flags
        self.move_forward_flag = False
        self.move_backward_flag = False

        # Sensitivity for HSV detection
        self.sensitivity = 10

        # Area thresholds
        self.follow_area = 800
        self.stop_area = 4000

        # Movement messages
        self.forward_msg = Twist()
        self.forward_msg.linear.x = 0.2

        self.backward_msg = Twist()
        self.backward_msg.linear.x = -0.2

        self.stop_msg = Twist()

        # Image subscriber
        self.bridge = CvBridge()
        self.subscription = self.create_subscription(Image, '/camera/image_raw', self.callback, 10)

        self.subscription  # prevent unused variable warning

    def callback(self, data):

        try:
            image = self.bridge.imgmsg_to_cv2(data, 'bgr8')
        except:
            return

        cv2.namedWindow('camera_Feed', cv2.WINDOW_NORMAL)
        cv2.imshow('camera_Feed', image)
        cv2.resizeWindow('camera_Feed', 320, 240)
        cv2.waitKey(3)

        # Convert to HSV
        hsv_image = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)

        # GREEN
        green_lower = np.array([60 - self.sensitivity, 100, 100])
        green_upper = np.array([60 + self.sensitivity, 255, 255])

        # BLUE
        blue_lower = np.array([120 - self.sensitivity, 100, 100])
        blue_upper = np.array([120 + self.sensitivity, 255, 255])

        # RED
        red_lower = np.array([0 - self.sensitivity, 100, 100])
        red_upper = np.array([0 + self.sensitivity, 255, 255])

        # Masks
        green_mask = cv2.inRange(hsv_image, green_lower, green_upper)
        blue_mask = cv2.inRange(hsv_image, blue_lower, blue_upper)
        red_mask = cv2.inRange(hsv_image, red_lower, red_upper)

        # Apply masks
        green_result = cv2.bitwise_and(image, image, mask=green_mask)
        blue_result = cv2.bitwise_and(image, image, mask=blue_mask)
        red_result = cv2.bitwise_and(image, image, mask=red_mask)

        # Find contours
        green_contours, _ = cv2.findContours(
            green_mask, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)

        blue_contours, _ = cv2.findContours(
            blue_mask, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)

        red_contours, _ = cv2.findContours(
            red_mask, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)

        # Reset flags
        self.green_flag = 0
        self.blue_flag = 0
        self.red_flag = 0

        # Detect green
        if len(green_contours) > 0:

            c = max(green_contours, key=cv2.contourArea)

            area = cv2.contourArea(c)

            if area > self.follow_area:

                self.green_flag = 1

                x, y, w, h = cv2.boundingRect(c)
                cv2.rectangle(image, (x, y), (x+w, y+h), (0,255,0), 2)

                if area > self.stop_area:
                    self.move_backward_flag = True
                    self.move_forward_flag = False
                else:
                    self.move_forward_flag = True
                    self.move_backward_flag = False


        # Detect blue (stop condition)
        if len(blue_contours) > 0:

            c = max(blue_contours, key=cv2.contourArea)

            area = cv2.contourArea(c)

            if area > self.follow_area:

                self.blue_flag = 1

                x, y, w, h = cv2.boundingRect(c)
                cv2.rectangle(image, (x, y), (x+w, y+h), (255,0,0), 2)


        # Detect red
        if len(red_contours) > 0:

            c = max(red_contours, key=cv2.contourArea)

            area = cv2.contourArea(c)

            if area > self.follow_area:

                self.red_flag = 1

                x, y, w, h = cv2.boundingRect(c)
                cv2.rectangle(image, (x, y), (x+w, y+h), (0,0,255), 2)


        cv2.imshow("Detection", image)
        cv2.waitKey(3)


    def walk_forward(self):
        self.publisher.publish(self.forward_msg)

    def walk_backward(self):
        # Use what you learnt in lab 3 to make the robot move backwards
        desired_velocity = Twist()


        for _ in range(30):  # Stop for a brief moment
            self.publisher.publish(desired_velocity)
            self.rate.sleep()

    def stop(self):
        # Use what you learnt in lab 3 to make the robot stop
        desired_velocity = Twist()


        self.publisher.publish(desired_velocity)

# Create a node of your class in the main and ensure it stays up and running
# handling exceptions and such
def main():
    def signal_handler(sig, frame):
        robot.stop()
        rclpy.shutdown()

    # Instantiate your class
    # And rclpy.init the entire node
    rclpy.init(args=None)
    robot = Robot()
    


    signal.signal(signal.SIGINT, signal_handler)
    thread = threading.Thread(target=rclpy.spin, args=(robot,), daemon=True)
    thread.start()

    try:
        while rclpy.ok():
            # Publish moves
            #if found green:
            #    if robot is too close:
            #        move robot backward()
            #    else:
            #        robot walk forward()
            pass

    except ROSInterruptException:
        pass

    # Remember to destroy all image windows before closing node
    cv2.destroyAllWindows()

if __name__ == '__main__':
    main()
