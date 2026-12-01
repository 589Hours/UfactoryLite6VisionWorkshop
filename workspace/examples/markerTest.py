import cv2
# import the opencv library
import time
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # allow running this file directly
import config
from xarm.wrapper import XArmAPI
from libraries.vision.usbCamera import camera_from_config
from libraries.vision import display  # windows: use display.show instead of cv2.imshow
from libraries.vision.markers_detection import *
from libraries.vision.enums import *
from libraries.xarm_support.xarm_support import *

robot_ip = config.ROBOT_IP  # IP-adres aanpassen in workspace/config.py

def printMenu():
    print("Commands: ")
    print(" q --> Quit")
    print(" p --> Take Photo")

def main():

    robot = XArmAPI(robot_ip)
    robot.connect()

    robot.clean_error()
    robot.motion_enable(True)
    robot.set_mode(0)
    robot.set_state(0)

    print("To home pose")
    moveToJointAngles(robot, home_joint_angles)

    camera = camera_from_config()

    while True:
        printMenu()
        ans = input("Enter Choice: ")
        ans = ans.lower()

        if ans == 'q':  # returns True if "q" is pressed
            moveToJointAngles(robot, home_joint_angles)
            camera.end();
            robot.disconnect()
            time.sleep(0.5)
            break

        if ans == 'p':  # returns True if "q" is pressed
            print("To observation")
            moveToPose(robot, observation_pose)
            image = camera.take_photo(display_photo=False);
            print("Back to home pose")
            moveToJointAngles(robot, home_joint_angles)
            result = False
            result, crop_image = extract_img_markers(image, workspace_ratio=1.0)
            if result:
                display.show("Crop", crop_image)
            else:
                print("Unable to extract image markers")

            result, marker_image = draw_markers(image, workspace_ratio=1.0)
            if result:
                display.show("Marker", marker_image)
            else:
                print("Unable to draw image markers")

            display.wait_key(1)
            time.sleep(1)

if __name__ == "__main__":
    main()