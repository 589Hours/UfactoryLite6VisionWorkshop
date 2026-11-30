import json
import math
from libraries.xarm_support.xarm_support import xarm_pose


class Workspace:
    """
    Calibrated workspace: the robot poses of the four markers.

    Marker numbering (as seen by the camera from the observation pose):
        1 = UpperLeftPose, 2 = UpperRightPose, 3 = LowerRightPose, 4 = LowerLeftPose

    Relative positions from the ObjectDetector (x_rel: top -> bottom, y_rel: left -> right,
    both 0..1) are converted to robot coordinates with to_robot().
    """

    def __init__(self):

        self.UpperLeftPose = xarm_pose(x=-1000.0, y=-1000.0, z=0.1, roll=0, pitch=0, yaw=0) # 1
        self.UpperRightPose = xarm_pose(x=1000.0, y=-1000.0, z=0.1, roll=0, pitch=0, yaw=0) # 2
        self.LowerRightPose = xarm_pose(x=1000.0, y=500.0, z=0.1, roll=0, pitch=0, yaw=0) # 3
        self.LowerLeftPose = xarm_pose(x=-1000.0, y=500.0, z=0.1, roll=0, pitch=0, yaw=0) # 4
        # Origin = marker 1; yaw in radians = rotation of the upper edge (marker 1 -> 2) relative to the robot y-axis
        self.origin = xarm_pose(x=0, y=0, z=0, roll=180, pitch=0, yaw=0)
        self.width = 0.0
        self.height = 0.0

    @property
    def orgin(self):
        """Old (misspelled) name of origin, kept so existing programs keep working."""
        return self.origin

    def calculate_parameters(self):
        self.origin.x = self.UpperLeftPose.x
        self.origin.y = self.UpperLeftPose.y

        # Upper edge: marker 1 -> marker 2
        a = self.UpperRightPose.x - self.UpperLeftPose.x
        b = self.UpperRightPose.y - self.UpperLeftPose.y
        self.width = math.hypot(a, b)
        self.origin.yaw = math.atan2(a, b)

        # Left edge: marker 1 -> marker 4
        a = self.LowerLeftPose.x - self.UpperLeftPose.x
        b = self.LowerLeftPose.y - self.UpperLeftPose.y
        self.height = math.hypot(a, b)

        self.origin.z = (self.UpperRightPose.z + self.UpperLeftPose.z + self.LowerRightPose.z + self.LowerLeftPose.z) / 4

    def set(self, _upper_left_pose, _upper_right_pose, _lower_right_pose, _lower_left_pose):
        self.LowerRightPose = _lower_right_pose
        self.LowerLeftPose = _lower_left_pose
        self.UpperRightPose = _upper_right_pose
        self.UpperLeftPose = _upper_left_pose
        self.calculate_parameters()

    def get(self):
        return self.UpperRightPose, self.UpperLeftPose, self.LowerRightPose, self.LowerLeftPose

    def is_valid(self, min_size=20.0):
        """True when the four corners are distinct (at least min_size mm apart)."""
        return self.width >= min_size and self.height >= min_size

    def to_json(self):
        poses_json = {}
        for name in ("UpperLeftPose", "UpperRightPose", "LowerRightPose", "LowerLeftPose"):
            pose = getattr(self, name)
            poses_json[name] = {'x': pose.x, 'y': pose.y, 'z': pose.z}
        return json.dumps(poses_json)

    def from_json(self, json_string):
        poses_json = json.loads(json_string)
        try:
            for name in ("UpperLeftPose", "UpperRightPose", "LowerRightPose", "LowerLeftPose"):
                pose = getattr(self, name)
                pose.x = poses_json[name]['x']
                pose.y = poses_json[name]['y']
                pose.z = poses_json[name]['z']
            self.calculate_parameters()
        except KeyError as ke:
            print('Key Not Found in Poses Dictionary:', ke)
            return False
        return True

    def load(self, file_name):
        """Read the workspace from a JSON file. Raises ValueError for an invalid or degenerate file."""
        with open(file_name) as inputfile:
            if not self.from_json(inputfile.read()):
                raise ValueError("Invalid workspace file: " + file_name)
        if not self.is_valid():
            raise ValueError("Workspace file contains (almost) identical corner points, calibrate again: "
                             + file_name)

    def save(self, file_name):
        with open(file_name, 'w') as outfile:
            outfile.write(self.to_json())

    def to_robot(self, x_rel, y_rel):
        """
        Convert a relative workspace position to robot coordinates (mm) by bilinear
        interpolation between the four corner poses.

        :param x_rel: 0 = upper edge (markers 1-2), 1 = lower edge (markers 4-3)
        :param y_rel: 0 = left edge (markers 1-4), 1 = right edge (markers 2-3)
        :return: x, y, z in robot coordinates
        """
        ul, ur = self.UpperLeftPose, self.UpperRightPose
        ll, lr = self.LowerLeftPose, self.LowerRightPose

        def interp(attr):
            top = getattr(ul, attr) + (getattr(ur, attr) - getattr(ul, attr)) * y_rel
            bottom = getattr(ll, attr) + (getattr(lr, attr) - getattr(ll, attr)) * y_rel
            return top + (bottom - top) * x_rel

        return interp('x'), interp('y'), interp('z')

    def get_pose(self, x_rel, y_rel, yaw_rel=0.0, roll=180, pitch=0):
        """
        Robot pose (mm, degrees) for a relative workspace position, with the gripper pointing down.

        :param x_rel: relative position, see to_robot()
        :param y_rel: relative position, see to_robot()
        :param yaw_rel: object angle in the workspace image (radians), as returned by the ObjectDetector
        :return: xarm_pose
        """
        x, y, z = self.to_robot(x_rel, y_rel)
        yaw = -math.degrees(self.origin.yaw + yaw_rel)
        yaw = (yaw + 180.0) % 360.0 - 180.0
        return xarm_pose(x=x, y=y, z=z, roll=roll, pitch=pitch, yaw=yaw)
