"""
UITWERKING opdracht 3: Part Picking met AI

Start vanuit de map workspace:
    python uitwerkingen/opdracht3_FruitPickAndPlace.py            (ONNX-model met OpenCV)
    python uitwerkingen/opdracht3_FruitPickAndPlace_pt.py         (variant: .pt-model met PyTorch)
    python uitwerkingen/opdracht3_FruitPickAndPlace_roboflow.py   (variant: Roboflow-webservice)
De varianten gebruiken het programma in dit bestand, alleen met een andere detector.

Werking per stuk fruit:
 1. Naar de observatiepositie, foto maken
 2. Werkvlak uitsnijden met de markers en daarin fruit zoeken (FruitDetector, YOLOv5-model simplefruits)
 3. Beste detectie kiezen (soort, zekerheid)
 4. Positie omrekenen naar robotcoordinaten, met correctie voor parallax
    (de camera ziet de bovenkant van het fruit niet recht van boven)
 5. Boven het fruit, zuiging aan, langzaam zakken tot op het fruit, omhoog
 6. Naar het bakje van die soort, zuiging uit
Opdracht 3.2: TARGET_FRUIT op een soort zetten en MAX_PICKS = 1.
Opdracht 3.3: TARGET_FRUIT = None (alle soorten sorteren).
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # allow running this file directly

import time

import cv2
from xarm.wrapper import XArmAPI

import config
from libraries.vision.usbCamera import camera_from_config
from libraries.vision import display
from libraries.vision.FruitDetector import FruitDetector, draw_detections, image_to_workspace
from libraries.vision.markers_detection import get_workspace_transform
from libraries.vision.Workspace import Workspace
from libraries.xarm_support.xarm_support import *

# -- Wat oppakken
TARGET_FRUIT = None          # "apple", "banana", "orange", of None voor alle soorten
MIN_CONFIDENCE = 0.6         # detecties met een lagere zekerheid negeren
MAX_PICKS = 10               # veiligheidsgrens
DETECTOR_CONFIDENCE = 0.3    # laag; de keuze gebeurt met MIN_CONFIDENCE

# -- Afmetingen (meet je eigen fruit!)
FRUIT_HEIGHT = {             # hoogte van het liggende fruit in mm
    "apple": 70.0,
    "banana": 35.0,
    "orange": 70.0,
}
SUCTION_PRESS = 3.0          # mm lager dan de bovenkant, zodat de zuignap goed afsluit
VACUUM_Z_OFFSET = 0.0        # mm; 0 als het werkvlak met de zuignap is gekalibreerd

# -- Parallax: hoogte van de camera(lens) boven het werkvlak in de observatiepositie (meten!)
CAMERA_HEIGHT = 300.0        # mm

# -- Bewegingen
APPROACH_HEIGHT = 40.0       # mm boven het fruit stoppen
SLOW_SPEED = 20              # mm/s voor het laatste stuk omlaag
ROLL, PITCH, YAW = 180, 0, 0 # zuignap recht naar beneden; de draaiing maakt bij een zuignap niet uit

# -- Bakjes per soort (robotcoordinaten in mm), buiten het werkvlak
BINS = {
    "apple": (190.0, -200.0, 200.0),
    "banana": (250.0, -200.0, 200.0),
    "orange": (310.0, -200.0, 200.0),
}


def look(camera, detector):
    """Foto maken, werkvlak uitsnijden en daarin fruit zoeken. Geeft (detecties, nadir) terug;
    nadir is het punt recht onder de camera als relatieve werkvlakpositie (of None zonder markers)."""
    image = camera.take_photo(display_photo=False)
    matrix, size = get_workspace_transform(image)
    if matrix is None:
        print("Workspace markers not found")
        display.show("Camera", image)
        return [], None
    # Uitgesneden en rechtgetrokken werkvlak, hetzelfde beeld als extract_img_markers() geeft
    im_work = cv2.warpPerspective(image, matrix, size)
    detections = detector.detect_workspace_image(im_work)
    display.show("Camera", image)
    display.show("Fruit", draw_detections(im_work, detections))
    # Aanname: de camera kijkt (ongeveer) recht naar beneden, dus het midden van het beeld ligt recht onder de camera
    h, w = image.shape[:2]
    nadir = image_to_workspace((w / 2, h / 2), matrix, size)
    return detections, nadir


def choose(detections):
    """Kies de zekerste detectie van de gewenste soort, of None."""
    for d in detections:  # al gesorteerd: zekerste eerst
        if d.confidence < MIN_CONFIDENCE:
            continue
        if TARGET_FRUIT is not None and d.label != TARGET_FRUIT:
            continue
        if d.label not in BINS:
            continue
        return d
    return None


def fruit_position(workspace, detection, nadir):
    """
    Robotpositie (x, y) van het midden van het fruit en z van de bovenkant.

    Parallax: het midden van het kader hoort bij het midden van het fruit, op halve hoogte boven het papier.
    Vanuit de camera gezien lijkt dat punt verder van het punt recht onder de camera te liggen dan het is.
    Op het papier geprojecteerd ligt het een factor CAMERA_HEIGHT / (CAMERA_HEIGHT - h) te ver naar buiten.
    """
    height = FRUIT_HEIGHT[detection.label]
    x, y, z_table = workspace.to_robot(*detection.workspace_pos)
    if nadir is not None:
        nx, ny, _ = workspace.to_robot(*nadir)
        factor = 1.0 - (height / 2.0) / CAMERA_HEIGHT
        x = nx + (x - nx) * factor
        y = ny + (y - ny) * factor
    z_top = z_table + height + VACUUM_Z_OFFSET
    return x, y, z_top


def move(robot, x, y, z, speed=None):
    kwargs = {} if speed is None else {"speed": speed}
    code = robot.set_position(x, y, z, ROLL, PITCH, YAW, wait=True, **kwargs)
    if code != 0:
        raise RuntimeError(f"Move failed, code: {code}, error_code: {robot.error_code}")


def pick_and_place(robot, workspace, detection, nadir):
    x, y, z_top = fruit_position(workspace, detection, nadir)
    print(f"Pick {detection.label} ({detection.confidence:.2f}) at x={x:.1f}, y={y:.1f}, top z={z_top:.1f}")

    move(robot, x, y, z_top + APPROACH_HEIGHT)
    vacuum_on(robot, wait=False)                           # alvast zuigen tijdens het zakken
    move(robot, x, y, z_top - SUCTION_PRESS, speed=SLOW_SPEED)
    time.sleep(config.GRIPPER_TIME)                        # vacuum laten opbouwen
    move(robot, x, y, z_top + APPROACH_HEIGHT, speed=SLOW_SPEED)

    bx, by, bz = BINS[detection.label]
    move(robot, bx, by, bz)
    vacuum_off(robot)


def main(detector=None):
    """
    :param detector: FruitDetector, FruitDetectorTorch of FruitDetectorRoboflow
                     (standaard FruitDetector: ONNX-model met OpenCV)
    """
    workspace = Workspace()
    try:
        workspace.load(config.WORKSPACE_FILE)
    except (OSError, ValueError) as e:
        raise SystemExit(f"{e}\nRun tools/calibrate_workspace.py first.")
    if detector is None:
        detector = FruitDetector(conf_threshold=DETECTOR_CONFIDENCE)

    robot = XArmAPI(config.ROBOT_IP)
    robot.connect()
    robot.clean_error()
    robot.motion_enable(True)
    robot.set_mode(0)
    robot.set_state(0)

    camera = None
    try:
        moveToJointAngles(robot, home_joint_angles)
        camera = camera_from_config()

        for _ in range(MAX_PICKS):
            observation_pose.moveTo(robot)
            detections, nadir = look(camera, detector)
            for d in detections:
                print("  ", d)
            target = choose(detections)
            if target is None:
                print("No (more) fruit to pick")
                break
            pick_and_place(robot, workspace, target, nadir)
        else:
            print("MAX_PICKS reached")

        vacuum_stop(robot)
        moveToJointAngles(robot, home_joint_angles)
        print("Press any key in an image window to finish")
        display.wait_key(0)
    except RuntimeError as e:
        print(e)
        vacuum_off(robot)
    finally:
        vacuum_stop(robot)
        if camera is not None:
            camera.end()
        robot.disconnect()


if __name__ == "__main__":
    main()
