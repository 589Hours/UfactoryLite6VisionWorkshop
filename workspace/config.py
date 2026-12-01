"""
Centrale instellingen voor de UFactory Lite 6 Vision Workshop.

Pas hier het IP-adres van jouw robot en de camera-index aan. Alle voorbeelden
en tools in deze workspace lezen deze waarden, zodat je ze maar op een plek
hoeft te wijzigen.
"""
import os

# Map van dit bestand (de map "workspace")
WORKSPACE_DIR = os.path.dirname(os.path.abspath(__file__))

# -- Robot
ROBOT_IP = '192.168.1.193'  # Vervang door het IP-adres van jouw robot (zie sticker op de robot)

# -- Gripper (Lite 6 klemgripper)
# De bestaande pick-and-place voorbeelden roepen close_lite6_gripper() aan om te openen en
# open_lite6_gripper() om te sluiten. Staat dit op True, dan blijft dat gedrag behouden.
# Gaat de gripper bij gripper_open() juist dicht, zet dit dan op False.
GRIPPER_INVERTED = True
GRIPPER_TIME = 1.0          # seconden wachten tot de gripper open of dicht is

# -- Fruitherkenning (opdracht 3)
# YOLOv5-model "simplefruits" (appel, banaan, sinaasappel) als ONNX-bestand. Het bestand staat niet in git;
# je begeleider geeft het je. Zet het op deze plek of pas het pad aan.
FRUIT_MODEL_FILE = os.path.join(WORKSPACE_DIR, 'examples', 'support', 'SimpleFruitsv1iyolov5pytorch-simplified.onnx')
# Hetzelfde model als PyTorch-bestand, voor FruitDetectorTorch (pip install -r requirements-ml.txt)
FRUIT_MODEL_PT_FILE = os.path.join(WORKSPACE_DIR, 'examples', 'support', 'SimpleFruitsv1iyolov5pytorch.pt')
# Hetzelfde model bij de Roboflow-webservice, voor FruitDetectorRoboflow (internet nodig)
ROBOFLOW_API_KEY = "K3sks4IiHf1jC7nMw6YN"
ROBOFLOW_PROJECT = "simplefruits"
ROBOFLOW_VERSION = 1

# -- Camera
CAMERA_INDEX = 0            # 0 = eerste USB-camera; probeer 1 of 2 als het beeld niet klopt
CAMERA_BRIGHTNESS = 1.5     # 1.0 = ongewijzigd
CAMERA_CONTRAST = 1.0
CAMERA_SATURATION = 1.0

# Lenscorrectie: corrigeer de tonvervorming van de camera met de intrinsieke
# parameters uit CAMERA_INTRINSICS_FILE. Zet op True nadat je hebt gecontroleerd
# dat de parameters bij jouw camera en resolutie horen.
UNDISTORT = False
CAMERA_INTRINSICS_FILE = os.path.join(WORKSPACE_DIR, 'camera_intrinsics.json')

# -- Werkvlak
# Kalibratiebestand, geschreven door tools/calibrate_workspace.py en gelezen door de voorbeelden
WORKSPACE_FILE = os.path.join(WORKSPACE_DIR, 'workspace.json')

# -- Debug
SHOW_DETECTOR_WINDOWS = True   # toon de vensters "Work" en "Threshold" van de objectdetector
SHOW_MARKER_DEBUG = False      # toon tussenresultaten en meldingen van de markerdetectie
