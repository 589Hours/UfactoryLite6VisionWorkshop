# Uitwerkingen

Uitwerkingen van de workshopopdrachten, bedoeld voor begeleiders. Start de scripts vanuit de map `workspace`, met de virtuele omgeving actief, net als de voorbeelden:

```powershell
python uitwerkingen\<scriptnaam>.py
```

| Script | Opdracht |
|--------|----------|
| `opdracht2_MultiplePickAndPlace.py` | Opdracht 2.1: Sorteert objecten van het werkvlak in bakjes links van het werkvlak. Welke kleuren en vormen worden gesorteerd staat bovenin het script in `COLORS` en `SHAPES`; standaard rood en blauw, per kleur eerst vierkant en dan de rest (4 bakjes, hart-op-hart 40 mm). Per object maakt de robot een foto, pakt het object met de gripper en legt het in het bijbehorende bakje. Dit herhaalt zich tot er geen object van die kleur en vorm meer ligt (maximaal 10 per combinatie). De bakjespositie staat bovenin het script: `BIN_FIRST_X`, `BIN_Y`, `BIN_Z` en `BIN_PITCH`. Pas deze aan naar jouw opstelling en kalibreer eerst het werkvlak. |
| `opdracht3_FruitPickAndPlace.py` | Opdracht 3.2 en 3.3: fruit herkennen met de `FruitDetector` en met de vacuümgripper oppakken. Voor 3.2 zet je `TARGET_FRUIT` op een soort (bijvoorbeeld `"apple"`) en `MAX_PICKS = 1`; voor 3.3 `TARGET_FRUIT = None`. Controleer `FRUIT_HEIGHT`, `CAMERA_HEIGHT` en `BINS` voor je opstelling. |
| `opdracht3_FruitPickAndPlace_pt.py` | Variant van opdracht 3 met het YOLOv5-model als PyTorch-bestand (`.pt`, `FruitDetectorTorch`). Nodig: `requirements-ml.txt` en `SimpleFruitsv1iyolov5pytorch.pt` in `examples\support`. |
| `opdracht3_FruitPickAndPlace_roboflow.py` | Variant van opdracht 3 via de Roboflow-webservice (`FruitDetectorRoboflow`). Nodig: `requirements-ml.txt` en internet. |

De twee varianten gebruiken het programma uit `opdracht3_FruitPickAndPlace.py` met een andere detector; de instellingen (fruithoogte, bakjes enzovoort) staan dus in dat bestand.
