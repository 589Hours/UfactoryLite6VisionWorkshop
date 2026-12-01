"""
UITWERKING opdracht 3: Part Picking met AI, variant met het .pt-netwerk

Hetzelfde programma als opdracht3_FruitPickAndPlace.py (zie daar de instellingen bovenin),
maar de fruitherkenning gebruikt FruitDetectorTorch: het YOLOv5-model als PyTorch-bestand (.pt).
Nodig: pip install -r requirements-ml.txt en SimpleFruitsv1iyolov5pytorch.pt in examples/support
(FRUIT_MODEL_PT_FILE in config.py). De eerste keer wordt YOLOv5 van GitHub gedownload.

Start vanuit de map workspace:
    python uitwerkingen/opdracht3_FruitPickAndPlace_pt.py
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # allow running this file directly

from libraries.vision.FruitDetector import FruitDetectorTorch
import opdracht3_FruitPickAndPlace as uitwerking  # staat in dezelfde map


if __name__ == "__main__":
    uitwerking.main(FruitDetectorTorch(conf_threshold=uitwerking.DETECTOR_CONFIDENCE))
