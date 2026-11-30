"""
Show how relative workspace positions are converted to robot coordinates.

Reads the calibration from workspace.json (see tools/calibrate_workspace.py) and prints the
robot pose for the corners and the center of the workspace. The robot does not move.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # allow running this file directly
import config

from libraries.vision.Workspace import Workspace


def main():
    workspace = Workspace()
    try:
        workspace.load(config.WORKSPACE_FILE)
    except (OSError, ValueError) as e:
        raise SystemExit(f"{e}\nRun tools/calibrate_workspace.py first.")

    for name, x_rel, y_rel in [("marker 1 (upper left)", 0, 0), ("marker 2 (upper right)", 0, 1),
                               ("marker 3 (lower right)", 1, 1), ("marker 4 (lower left)", 1, 0),
                               ("center", 0.5, 0.5), ("x_rel=0.25, y_rel=0.25", 0.25, 0.25)]:
        print(f"{name:24s} -> {workspace.get_pose(x_rel, y_rel, 0.0)}")


if __name__ == "__main__":
    main()
