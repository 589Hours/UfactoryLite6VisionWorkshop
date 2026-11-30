import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # allow running this file directly
import config

from libraries.xarm_support.xarm_support import moveToJointAngles, moveToPose

import cv2
# import the opencv library
from xarm.wrapper import XArmAPI

from libraries.vision.usbCamera import camera_from_config
from libraries.vision.markers_detection import *
from libraries.vision.ObjectDetector import ObjectDetector
from libraries.vision.enums import *
from libraries.xarm_support.xarm_support import *

import time

robot_ip = config.ROBOT_IP  # IP-adres aanpassen in workspace/config.py
OBJECT_TYPE = ObjectType.ANY
OBJECT_COLOR = ColorHSV.BLUE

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
            camera.end()
            robot.disconnect()
            time.sleep(0.5)
            cv2.destroyAllWindows()
            break

        if ans == 'p':  # returns True if "q" is pressed
            print("To observation")
            #moveToPose(robot, observation_pose)
            observation_pose.moveTo(robot)

            image = camera.take_photo()
            found, im_markers = draw_markers(image, workspace_ratio=1.0)
            print("Markers found:", found)
            cv2.imshow("Markers debug", im_markers)

            print("Back to home pose")
            moveToJointAngles(robot, home_joint_angles)
            
            detector = ObjectDetector(
                obj_type=OBJECT_TYPE, obj_color=OBJECT_COLOR,
                workspace_ratio=1.0,
                ret_image_bool=True,
            )
            all = False
            if all:
                status, cx_rel_list, cy_rel_list, list_size, angle_list, color_list, object_type_list = detector.extract_all_object_with_hsv(image)
            else:
                status, result_pose, obj_type, obj_color, im_draw = detector.extract_object_with_hsv(image)
                if status:
                    print(result_pose)
                    print(obj_type)
                    print(obj_color)
                    cv2.imshow("Result", im_draw)
                    
                    #realword_pose = workspace.get_pose(result_pose.x, result_pose.y, result_pose.yaw)
                    #print(realword_pose)
            
            cv2.imshow("Camera", image)
            #print("Press any key in an image window to continue")
            cv2.waitKey(1)  # keeps the windows responsive
            #cv2.destroyAllWindows()


if __name__ == "__main__":
    main()