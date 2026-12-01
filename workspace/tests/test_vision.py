"""
Offline tests for the vision library: no robot and no camera needed.

Run from the workspace folder:
    python -m unittest discover -s tests -v
"""
import math
import os
import sys
import unittest

WORKSPACE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, WORKSPACE_DIR)

import cv2
import numpy as np

from libraries.vision import debug
debug.SHOW_DETECTOR_WINDOWS = False  # no windows during tests
debug.SHOW_MARKER_DEBUG = False

from libraries.vision.enums import ColorHSV, ObjectType
from libraries.vision.image_functions import get_contour_angle, threshold_hsv
from libraries.vision.markers_detection import (extract_img_markers, draw_markers, complicated_sort_markers,
                                                Marker, PotentialMarker)
from libraries.vision.ObjectDetector import ObjectDetector
from libraries.vision.Workspace import Workspace
from libraries.xarm_support.xarm_support import xarm_pose

IMAGES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'images')
TEST_IMAGES = ['workspace_red_square_1.png', 'workspace_red_square_2.png']


def load_image(name):
    img = cv2.imread(os.path.join(IMAGES_DIR, name))
    assert img is not None, name
    return img


def contour_of_rectangle(width, height, rotation):
    img = np.zeros((400, 400), np.uint8)
    box = cv2.boxPoints(((200, 200), (width, height), rotation)).astype(np.int32)
    cv2.fillPoly(img, [box], 255)
    return cv2.findContours(img, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)[-2][0]


def angle_difference(a, b, period):
    return abs((a - b + period / 2) % period - period / 2)


class TestMarkers(unittest.TestCase):
    def test_markers_found(self):
        for name in TEST_IMAGES:
            with self.subTest(image=name):
                found, im_work = extract_img_markers(load_image(name), workspace_ratio=1.0)
                self.assertTrue(found)
                self.assertEqual(im_work.shape[:2], (400, 400))
                found, _ = draw_markers(load_image(name), workspace_ratio=1.0)
                self.assertTrue(found)

    def test_no_markers_in_empty_image(self):
        found, _ = extract_img_markers(np.full((480, 640, 3), 255, np.uint8))
        self.assertFalse(found)


class TestMarkerSorting(unittest.TestCase):
    @staticmethod
    def marker(x, y, identifiant):
        marker = Marker(PotentialMarker((x, y), 10))
        marker.identifiant = identifiant
        return marker

    def test_five_candidates_tries_every_anchor_marker(self):
        # Regression test: with more than four candidates only the first type-A marker was tried
        corners = [self.marker(100, 100, "A"), self.marker(300, 100, "B"),
                   self.marker(300, 300, "B"), self.marker(100, 300, "B")]
        extra = self.marker(180, 200, "A")  # e.g. a round object that looks like a marker
        result = complicated_sort_markers([extra] + corners, workspace_ratio=1.0)
        self.assertIsNotNone(result)
        self.assertEqual([m.get_center() for m in result], [(100, 100), (300, 100), (300, 300), (100, 300)])

    def test_four_of_five_same_type_are_sorted(self):
        # Without a single anchor marker the four corners must still come back in order 1-2-3-4
        corners = [self.marker(300, 300, "B"), self.marker(100, 100, "B"),
                   self.marker(100, 300, "B"), self.marker(300, 100, "B")]
        result = complicated_sort_markers(corners + [self.marker(700, 650, "B")], workspace_ratio=1.0)
        self.assertEqual([m.get_center() for m in result], [(100, 100), (300, 100), (300, 300), (100, 300)])


class TestObjectDetector(unittest.TestCase):
    def detect(self, name, obj_type, color):
        detector = ObjectDetector(obj_type=obj_type, obj_color=color, workspace_ratio=1.0, ret_image_bool=True)
        return detector.extract_object_with_hsv(load_image(name))

    def test_red_object_any(self):
        for name in TEST_IMAGES:
            with self.subTest(image=name):
                status, pose, obj_type, obj_color, _ = self.detect(name, ObjectType.ANY, ColorHSV.RED)
                self.assertTrue(status)
                self.assertEqual(obj_color, "RED")
                self.assertEqual(obj_type, ObjectType.SQUARE)
                self.assertTrue(0.0 <= pose.x <= 1.0 and 0.0 <= pose.y <= 1.0)

    def test_red_object_square(self):
        # Regression test: ObjectType.SQUARE used to never find anything
        for name in TEST_IMAGES:
            with self.subTest(image=name):
                status, _, obj_type, _, _ = self.detect(name, ObjectType.SQUARE, ColorHSV.RED)
                self.assertTrue(status)
                self.assertEqual(obj_type, ObjectType.SQUARE)

    def test_square_is_not_a_circle(self):
        for name in TEST_IMAGES:
            with self.subTest(image=name):
                status, _, _, _, _ = self.detect(name, ObjectType.CIRCLE, ColorHSV.RED)
                self.assertFalse(status)


class TestContourAngle(unittest.TestCase):
    def test_square_angle(self):
        for rotation in range(0, 180, 5):
            angle = math.degrees(get_contour_angle(contour_of_rectangle(80, 80, rotation)))
            self.assertLessEqual(angle_difference(angle, rotation, 90), 2.0, rotation)
            self.assertTrue(-45.5 <= angle <= 45.5)

    def test_rectangle_short_side(self):
        # The angle is the direction of the short side (where the gripper should close)
        for rotation in range(0, 180, 5):
            angle = math.degrees(get_contour_angle(contour_of_rectangle(120, 60, rotation)))
            self.assertLessEqual(angle_difference(angle, rotation + 90, 180), 2.0, rotation)
            self.assertTrue(-90.5 <= angle <= 90.5)


class TestThreshold(unittest.TestCase):
    def test_red_wraps_around_hue(self):
        img = np.zeros((10, 20, 3), np.uint8)
        img[:, :10] = (0, 0, 255)    # pure red, hue 0
        img[:, 10:] = (255, 0, 0)    # pure blue, hue 120
        mask = threshold_hsv(img, *ColorHSV.RED)
        self.assertTrue(np.all(mask[:, :10] == 255))
        self.assertTrue(np.all(mask[:, 10:] == 0))


class TestTransformFunctions(unittest.TestCase):
    def test_euler_round_trip_with_list_input(self):
        # Regression test: euler_from_matrix failed on NumPy 2 (np.array(copy=False))
        from libraries.vision.transform_functions import euler_matrix, euler_from_matrix
        angles = (0.1, -0.2, 0.3)
        matrix = euler_matrix(*angles).tolist()
        for result, expected in zip(euler_from_matrix(matrix), angles):
            self.assertAlmostEqual(result, expected)


class TestFruitDetector(unittest.TestCase):
    def test_decode_maps_back_to_camera_pixels(self):
        from libraries.vision.FruitDetector import decode_yolov5, letterbox
        img = np.zeros((480, 640, 3), np.uint8)
        _, scale, pad = letterbox(img, 416)
        # One strong "banana" at camera pixel (320, 240), 100x50 pixels, plus a weak box that must be dropped
        cx, cy = 320 * scale + pad[0], 240 * scale + pad[1]
        output = np.array([[cx, cy, 100 * scale, 50 * scale, 0.9, 0.1, 0.95, 0.1],
                           [100.0, 100.0, 20.0, 20.0, 0.2, 0.9, 0.1, 0.1]], np.float32)
        detections = decode_yolov5(output, scale, pad, conf_threshold=0.5)
        self.assertEqual(len(detections), 1)
        d = detections[0]
        self.assertEqual(d.label, "banana")
        self.assertAlmostEqual(d.center[0], 320, delta=0.5)
        self.assertAlmostEqual(d.center[1], 240, delta=0.5)
        self.assertAlmostEqual(d.box[2] - d.box[0], 100, delta=0.5)

    def test_marker_centers_map_to_workspace_corners(self):
        from libraries.vision.FruitDetector import image_to_workspace
        from libraries.vision.markers_detection import find_workspace_markers, get_workspace_transform
        for name in TEST_IMAGES:
            with self.subTest(image=name):
                img = load_image(name)
                matrix, size = get_workspace_transform(img)
                self.assertIsNotNone(matrix)
                markers = find_workspace_markers(img)
                expected = [(0, 0), (0, 1), (1, 1), (1, 0)]  # marker 1..4 as (x_rel, y_rel)
                for marker, (x_exp, y_exp) in zip(markers, expected):
                    x_rel, y_rel = image_to_workspace(marker.get_center(), matrix, size)
                    self.assertAlmostEqual(x_rel, x_exp, delta=0.01)
                    self.assertAlmostEqual(y_rel, y_exp, delta=0.01)

    def test_workspace_image_positions(self):
        from libraries.vision.FruitDetector import FruitDetector, Detection
        detector = FruitDetector.__new__(FruitDetector)  # no model needed
        detector.detect = lambda img: [Detection("apple", 0.9, (90, 190, 110, 210), (100.0, 200.0))]
        detections = detector.detect_workspace_image(np.zeros((400, 400, 3), np.uint8))
        self.assertEqual(detections[0].workspace_pos, (0.5, 0.25))  # (x_rel: row, y_rel: column)

    def test_model_runs(self):
        import config
        if not os.path.isfile(config.FRUIT_MODEL_FILE):
            self.skipTest("fruit model not present (not in git)")
        from libraries.vision.FruitDetector import FruitDetector
        detections = FruitDetector().detect(load_image(TEST_IMAGES[0]))
        self.assertIsInstance(detections, list)


class TestWorkspace(unittest.TestCase):
    def make_workspace(self):
        workspace = Workspace()
        workspace.set(xarm_pose(173.6, -116.2, 90.2), xarm_pose(172.2, 128.6, 88.9),
                      xarm_pose(414.0, 116.1, 89.7), xarm_pose(414.3, -110.9, 91.1))
        return workspace

    def test_corners(self):
        workspace = self.make_workspace()
        for (x_rel, y_rel), corner in [((0, 0), workspace.UpperLeftPose), ((0, 1), workspace.UpperRightPose),
                                       ((1, 1), workspace.LowerRightPose), ((1, 0), workspace.LowerLeftPose)]:
            x, y, z = workspace.to_robot(x_rel, y_rel)
            self.assertAlmostEqual(x, corner.x)
            self.assertAlmostEqual(y, corner.y)
            self.assertAlmostEqual(z, corner.z)

    def test_json_round_trip(self):
        workspace = self.make_workspace()
        copy = Workspace()
        self.assertTrue(copy.from_json(workspace.to_json()))
        self.assertAlmostEqual(copy.to_robot(0.5, 0.5)[0], workspace.to_robot(0.5, 0.5)[0])
        self.assertTrue(copy.is_valid())
        self.assertAlmostEqual(copy.orgin.yaw, copy.origin.yaw)

    def test_degenerate_calibration_is_invalid(self):
        workspace = Workspace()
        same = (226.3, 1.4, 467.7)
        workspace.set(xarm_pose(*same), xarm_pose(*same), xarm_pose(*same), xarm_pose(*same))
        self.assertFalse(workspace.is_valid())

    def test_get_pose_points_down(self):
        pose = self.make_workspace().get_pose(0.5, 0.5, 0.0)
        self.assertEqual((pose.roll, pose.pitch), (180, 0))
        self.assertTrue(-180.0 <= pose.yaw < 180.0)


if __name__ == '__main__':
    unittest.main()
