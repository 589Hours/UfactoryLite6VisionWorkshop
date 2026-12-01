import time

try:
    import config as _config
    GRIPPER_INVERTED = getattr(_config, 'GRIPPER_INVERTED', True)
    GRIPPER_TIME = getattr(_config, 'GRIPPER_TIME', 1.0)
except ImportError:
    GRIPPER_INVERTED = True
    GRIPPER_TIME = 1.0


class xarm_pose:

    def __init__(self, x=0, y=0, z=0, roll=0, pitch=0, yaw=0):
        self.x = x
        self.y = y
        self.z = z
        self.roll = roll
        self.pitch = pitch
        self.yaw = yaw
    def pose(self):
        return (self.x, self.y, self.z, self.roll, self.pitch, self.yaw)
    def __str__(self):
        return f"poseObject(x={self.x}, y={self.y}, z={self.z}, roll={self.roll}, pitch={self.pitch}, yaw={self.yaw})"
    def moveTo(self, robot):
        code = robot.set_position(*self.pose(), wait=True)
        if code != 0:
            print(f"Move failed, code: {code}, error_code: {robot.error_code}, warn_code: {robot.warn_code}")
            robot.clean_error()
            robot.clean_warn()
            robot.motion_enable(True)
            robot.set_mode(0)
            robot.set_state(0)

home_pose = xarm_pose(250, 0.0, 400, 180, 0, 0)
observation_pose = xarm_pose(215, 0.0, 350, 180, 0, 0)
left_pose = xarm_pose(250, -200, 400, 180, 0, 0)
right_pose = xarm_pose(250, 200, 400, 180, 0, 0)

class xarm_jointAngles:

    def __init__(self, joint1=0, joint2=0, joint3=0, joint4=0, joint5=0, joint6=0):
        self.joint1 = joint1
        self.joint2 = joint2
        self.joint3 = joint3
        self.joint4 = joint4
        self.joint5 = joint5
        self.joint6 = joint6

    def angles(self):
        return (self.joint1, self.joint2, self.joint3, self.joint4, self.joint5, self.joint6)

    def __str__(self):
        return f"jointAngles(joint1={self.joint1}, joint2={self.joint2}, joint3={self.joint3}, joint4={self.joint4}, joint5={self.joint5}, joint6={self.joint6})"   

    def moveTo(self, robot):
        code = robot.set_servo_angle(angle=self.angles(), wait=True)
        if code != 0:
            print(f"Move failed, code: {code}, error_code: {robot.error_code}, warn_code: {robot.warn_code}")
            robot.clean_error()
            robot.clean_warn()
            robot.motion_enable(True)
            robot.set_mode(0)
            robot.set_state(0)

home_joint_angles = xarm_jointAngles(0, 0, 90, 0, 90, 0)  # degrees, one value per joint

def moveToPose(robot, pose):
    code = robot.set_position(*pose.pose(), wait=True)
    if code != 0:
        print(f"Move failed, code: {code}, error_code: {robot.error_code}, warn_code: {robot.warn_code}")
        robot.clean_error()
        robot.clean_warn()
        robot.motion_enable(True)
        robot.set_mode(0)
        robot.set_state(0)

def moveToJointAngles(robot, joint_angles):
    code = robot.set_servo_angle(angle=joint_angles.angles(), wait=True)
    if code != 0:
        print(f"Move failed, code: {code}, error_code: {robot.error_code}, warn_code: {robot.warn_code}")
        robot.clean_error()
        robot.clean_warn()
        robot.motion_enable(True)
        robot.set_mode(0)
        robot.set_state(0)


# -- Lite 6 gripper (klemgripper)

def gripper_open(robot, wait=True):
    """Open the Lite 6 gripper (release the object)."""
    if GRIPPER_INVERTED:
        robot.close_lite6_gripper()
    else:
        robot.open_lite6_gripper()
    if wait:
        time.sleep(GRIPPER_TIME)


def gripper_close(robot, wait=True):
    """Close the Lite 6 gripper (grab the object)."""
    if GRIPPER_INVERTED:
        robot.open_lite6_gripper()
    else:
        robot.close_lite6_gripper()
    if wait:
        time.sleep(GRIPPER_TIME)


def gripper_stop(robot):
    """Switch off the gripper motor (the gripper keeps its position)."""
    robot.stop_lite6_gripper()


# -- Lite 6 vacuum gripper (zuignap)
# The vacuum gripper is controlled in the same way as the clamp gripper: the same signal that
# closes the clamp gripper switches the suction on, so GRIPPER_INVERTED also applies here.

def vacuum_on(robot, wait=True):
    """Switch the suction on (grab the object). Same signal as gripper_close()."""
    gripper_close(robot, wait)


def vacuum_off(robot, wait=True):
    """Switch the suction off (release the object). Same signal as gripper_open()."""
    gripper_open(robot, wait)


def vacuum_stop(robot):
    """Switch off the vacuum gripper output at the end of a program. Same as gripper_stop()."""
    gripper_stop(robot)
