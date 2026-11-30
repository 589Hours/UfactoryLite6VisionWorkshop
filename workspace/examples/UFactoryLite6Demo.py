from xarm.wrapper import XArmAPI
import time
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # allow running this file directly
import config
from libraries.xarm_support import xarm_support

robot_ip = config.ROBOT_IP  # IP-adres aanpassen in workspace/config.py


#define poses
home_pose = xarm_support.xarm_pose(250, 0.0, 400, 180, 0, 180)
left_pose = xarm_support.xarm_pose(250, -200, 400, 180, 0, 180)
right_pose = xarm_support.xarm_pose(250, 200, 400, 180, 0, 180)
poses = [home_pose, left_pose, right_pose, home_pose]


def main():
    arm = XArmAPI(robot_ip)
    arm.connect()

    arm.clean_error()
    arm.motion_enable(True)
    arm.set_mode(0)
    arm.set_state(0)

    for pose in poses:
        print(f"Moving to pose: {pose}")
        #input("Press Enter to continue...")
        code = arm.set_position(*pose.pose(), wait=True)
        if code != 0:
            print(f"Move failed, code: {code}, error_code: {arm.error_code}, warn_code: {arm.warn_code}")
            arm.clean_error()
            arm.clean_warn()
            arm.motion_enable(True)
            arm.set_mode(0)
            arm.set_state(0)


    arm.get_state()
    print(arm.get_state())

    print("Close gripper (pick)")
    xarm_support.gripper_close(arm)
    time.sleep(1)
    print("Open gripper (release)")
    xarm_support.gripper_open(arm)
    xarm_support.gripper_stop(arm)

    arm.disconnect()

if __name__ == "__main__":
    main()