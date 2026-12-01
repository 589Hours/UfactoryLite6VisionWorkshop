"""
UITWERKING opdracht 3: Part Picking met AI, variant via Roboflow

Hetzelfde programma als opdracht3_FruitPickAndPlace.py (zie daar de instellingen bovenin),
maar de fruitherkenning gebruikt FruitDetectorRoboflow: het model bij de Roboflow-webservice.
Nodig: pip install -r requirements-ml.txt en internet. Sleutel en project staan in config.py
(ROBOFLOW_API_KEY, ROBOFLOW_PROJECT, ROBOFLOW_VERSION). Elke foto gaat naar Roboflow, dus dit is trager.

Start vanuit de map workspace:
    python uitwerkingen/opdracht3_FruitPickAndPlace_roboflow.py
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # allow running this file directly

from libraries.vision.FruitDetector import FruitDetectorRoboflow
import opdracht3_FruitPickAndPlace as uitwerking  # staat in dezelfde map


if __name__ == "__main__":
    uitwerking.main(FruitDetectorRoboflow(conf_threshold=uitwerking.DETECTOR_CONFIDENCE))
