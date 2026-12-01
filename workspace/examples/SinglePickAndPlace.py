"""
Single Pick and place example.

Steps:
 1. Go to the observation pose and take a photo
 2. Detect the workspace markers
 3. Detect the object (HSV color detection)
 4. Calculate the absolute position relative to the robot using workspace.json
 5. Move 10 mm above the object, open the gripper, move down to the object, close the gripper
 6. Move the object to another position and release it
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # allow running this file directly

import math
import time

import cv2
from xarm.wrapper import XArmAPI

import config
from libraries.vision.usbCamera import camera_from_config
from libraries.vision import display  # windows: use display.show instead of cv2.imshow
from libraries.vision.markers_detection import draw_markers
from libraries.vision.ObjectDetector import ObjectDetector
from libraries.vision.Workspace import Workspace
from libraries.vision.enums import *
from libraries.xarm_support.xarm_support import *

OBJECT_TYPE = ObjectType.ANY
OBJECT_COLOR = ColorHSV.BLUE

APPROACH_HEIGHT = 10.0   # mm above the object
GRASP_Z_OFFSET = 0.0     # mm added to the calibrated workspace height when grasping; see "Grijphoogte instellen"
                         # in assignment 2: the calibration tool tip and the gripper grasp point may differ in height
GRIPPER_ROLL = 180       # gripper pointing down
GRIPPER_PITCH = 0
GRIPPER_YAW_OFFSET = 0.0 #90.0  # deg, correction between object angle and gripper orientation

# Place position (absolute, robot coordinates in mm)
place_x, place_y, place_z = 250.0, -200.0, 150.0


def main():
    workspace = Workspace()
    try:
        workspace.load(config.WORKSPACE_FILE)
    except (OSError, ValueError) as e:
        raise SystemExit(f"{e}\nRun tools/calibrate_workspace.py first.")

    robot = XArmAPI(config.ROBOT_IP)
    robot.connect()
    robot.clean_error()
    robot.motion_enable(True)
    robot.set_mode(0)
    robot.set_state(0)

    camera = None
    try:
        print("To home pose")
        moveToJointAngles(robot, home_joint_angles)

        camera = camera_from_config()

        # 1. Take photo
        print("To observation pose")
        observation_pose.moveTo(robot)
        image = camera.take_photo()
        print("Back to home pose")
        moveToJointAngles(robot, home_joint_angles)

        # 2. Detect markers
        found, im_markers = draw_markers(image, workspace_ratio=1.0)
        display.show("Markers", im_markers)
        display.wait_key(1)
        if not found:
            print("Workspace markers not found")
            return

        # 3. Detect object
        detector = ObjectDetector(
            obj_type=OBJECT_TYPE, obj_color=OBJECT_COLOR,
            workspace_ratio=1.0,
            ret_image_bool=True,
        )
        status, result_pose, obj_type, obj_color, im_draw = detector.extract_object_with_hsv(image)
        if not status:
            print("No object found")
            return
        print("Object", obj_type, obj_color, "relative position:", result_pose)
        display.show("Object", im_draw)
        display.wait_key(1)

        # 4. Absolute position relative to the robot
        obj_x, obj_y, obj_z = workspace.to_robot(result_pose.x, result_pose.y)
        obj_z += GRASP_Z_OFFSET
        print(f"Object absolute position: x={obj_x:.1f}, y={obj_y:.1f}, z={obj_z:.1f}")

        # 5. Pick
        # object angle (rad, in workspace frame) + workspace rotation (rad) -> gripper yaw (deg)
        yaw = -math.degrees(workspace.origin.yaw + result_pose.yaw) + GRIPPER_YAW_OFFSET
        yaw = (yaw + 180.0) % 360.0 - 180.0
        print(f"Gripper yaw: {yaw:.1f} deg")
        above = xarm_pose(obj_x, obj_y, obj_z + APPROACH_HEIGHT, GRIPPER_ROLL, GRIPPER_PITCH, yaw)
        grasp = xarm_pose(obj_x, obj_y, obj_z, GRIPPER_ROLL, GRIPPER_PITCH, yaw)
        above.moveTo(robot)
        gripper_open(robot)
        grasp.moveTo(robot)
        gripper_close(robot)
        above.moveTo(robot)

        # 6. Place
        place_above = xarm_pose(place_x, place_y, place_z, GRIPPER_ROLL, GRIPPER_PITCH, 0)
        place_above.moveTo(robot)
        gripper_open(robot)
        time.sleep(0.5)
        gripper_stop(robot)

        print("Back to home pose")
        moveToJointAngles(robot, home_joint_angles)

        print("Press any key in an image window to finish")
        display.wait_key(0)
    finally:
        if camera is not None:
            camera.end()
        display.close_all()
        robot.disconnect()


if __name__ == "__main__":
    main()
