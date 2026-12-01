# Workspace Vision Driven Robotics

Deze map bevat de Python-code voor de UFactory Lite 6 Vision Workshop: robot- en camerademo's, vision- en pick-and-placevoorbeelden, kalibratietools en ondersteunende bestanden.

## Mappen en bestanden

| Pad | Inhoud |
|---|---|
| `examples\` | Voorbeelden voor de robot, camera, objectherkenning, pick-and-place en transformaties. |
| `uitwerkingen\` | Uitwerkingen van de opdrachten, voor begeleiders. |
| `tools\` | Hulpprogramma's voor werkvlakkalibratie, camerabeelden, HSV-filters en het uitlezen van robotposities. |
| `libraries\` | Map voor gedeelde workshopcode. |
| `Images\` | Afbeeldingen voor gebruik bij de voorbeelden. |
| `config.py` | Centrale instellingen: IP-adres van de robot, camera-index, lenscorrectie en debugvensters. |
| `workspace.json` | Kalibratieposes van de vier hoeken van het werkvlak (gemaakt met `tools\calibrate_workspace.py`). |
| `camera_intrinsics.json` | Cameraparameters voor de optionele lenscorrectie. |
| `tests\` | Tests van de vision-bibliotheek die zonder robot en camera draaien. |
| `requirements.txt` | Python-afhankelijkheden voor de workshop. |
| `requirements-ml.txt` | Extra afhankelijkheden voor de (nog ongeteste) fruitherkenning met Roboflow en YOLOv5. |

De voorbeelden en tools hebben aanvullende uitleg in [`examples\README.md`](examples/README.md) en [`tools\README.md`](tools/README.md).

## Installatie

Gebruik Python 3.12 en voer de volgende opdrachten uit in PowerShell vanuit deze map:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

In VS Code kun je `.venv` als Python-interpreter selecteren. Zie ook de workshopinstructies voor [software-installatie](../documentation/documentation/install.md).

## Voorbeelden uitvoeren

Voer scripts vanuit de map `workspace` uit, met de virtuele omgeving geactiveerd. Bijvoorbeeld:

```powershell
python examples\UFactoryLite6Demo.py
python tools\captureImage.py
```

Stel vooraf in `config.py` het IP-adres van jouw robot (`ROBOT_IP`) en zo nodig de camera (`CAMERA_INDEX`) in. Sommige voorbeelden bewegen de robot zelfstandig. Houd het werkgebied vrij en zorg dat de noodstop bereikbaar is.

Voor aansluiting en netwerkconfiguratie van de robot, zie de instructies voor het [klaarzetten van de robot](../documentation/documentation/setup.md).

## Tests

De vision-bibliotheek heeft tests die op opgeslagen foto's draaien, zonder robot of camera:

```powershell
python -m unittest discover -s tests -v
```
