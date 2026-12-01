"""
Test the fruit detection of assignment 3 (Part Picking met AI).

The robot goes to the observation pose. Press p to take a photo: the program shows the
markers and the detected fruit, and prints the position of each piece of fruit in the
workspace and in robot coordinates. The robot does not pick anything.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # allow running this file directly

import config
from xarm.wrapper import XArmAPI

from libraries.vision.usbCamera import camera_from_config
from libraries.vision import display  # windows: use display.show instead of cv2.imshow
from libraries.vision.markers_detection import draw_markers
from libraries.vision.FruitDetector import FruitDetector, draw_detections
from libraries.vision.Workspace import Workspace
from libraries.xarm_support.xarm_support import *

CONF_THRESHOLD = 0.5   # only show detections with at least this confidence (0..1)


def printMenu():
    print("Commands: ")
    print(" q --> Quit")
    print(" p --> Take Photo")


def main():
    detector = FruitDetector(conf_threshold=CONF_THRESHOLD)

    workspace = Workspace()
    try:
        workspace.load(config.WORKSPACE_FILE)
    except (OSError, ValueError) as e:
        print(f"{e}\nNo robot coordinates; run tools/calibrate_workspace.py first.")
        workspace = None

    robot = XArmAPI(config.ROBOT_IP)
    robot.connect()
    robot.clean_error()
    robot.motion_enable(True)
    robot.set_mode(0)
    robot.set_state(0)

    print("To home pose")
    moveToJointAngles(robot, home_joint_angles)
    camera = camera_from_config()
    print("To observation pose")
    observation_pose.moveTo(robot)

    try:
        while True:
            printMenu()
            ans = input("Enter Choice: ").lower()
            if ans == 'q':
                break
            if ans != 'p':
                continue

            image = camera.take_photo(display_photo=False)
            found, im_markers = draw_markers(image, workspace_ratio=1.0)
            display.show("Markers", im_markers)
            if not found:
                print("Workspace markers not found")

            if found:
                found, detections = detector.detect_in_workspace(image)
            else:
                detections = detector.detect(image)
            display.show("Fruit", draw_detections(image, detections))

            if not detections:
                print("No fruit found")
            for d in detections:
                print(d)
                if workspace is not None and d.workspace_pos is not None:
                    x, y, z = workspace.to_robot(*d.workspace_pos)
                    print(f"    robot: x={x:.1f}, y={y:.1f}, z={z:.1f} (z = workspace surface)")
    finally:
        moveToJointAngles(robot, home_joint_angles)
        camera.end()
        robot.disconnect()


if __name__ == "__main__":
    main()
