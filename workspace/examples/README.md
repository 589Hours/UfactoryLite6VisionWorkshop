# Voorbeelden

Voorbeeldprogramma's voor de UFactory Lite 6 vision workshop. Start de scripts vanuit de map `workspace`, met de virtuele omgeving (`.venv`) actief:

```powershell
python examples\<scriptnaam>.py
```

Het IP-adres van de robot (`ROBOT_IP`, standaard `192.168.1.193`) en de camera (`CAMERA_INDEX`) stel je één keer in, in `workspace\config.py`. Alle voorbeelden en tools lezen deze waarden.

> **Let op:** de robot beweegt zelfstandig naar de home-, observatie- en rustpositie. Zorg dat het werkgebied vrij is en houd de noodstop binnen bereik.

## Robot

### `UFactoryLite6Demo.py`

Eenvoudige demo: de robot beweegt achtereenvolgens naar de home-, linker- en rechterpositie en terug naar home. Daarna wordt de gripper gesloten (oppakken) en weer geopend (loslaten).

### `ServoAngleDemo.py`

Laat zien hoe `robot.set_servo_angle` werkt, met lage snelheid (20°/s): alle zes gewrichten tegelijk (home), één gewricht met `servo_id`, meerdere gewrichten tegelijk, en hoeken in radialen met `is_radian=True`. Daarna worden de huidige hoeken geprint en gaat de robot terug naar home. Zorg dat het werkgebied vrij is.

### `PositionDemo.py`

Laat zien hoe `robot.set_position` werkt, met lage snelheid (50 mm/s): een absolute pose (x, y, z, roll, pitch, yaw), alleen een deel van de waarden wijzigen, relatieve bewegingen met `relative=True` (zijwaarts, omlaag en draaien om yaw) en terug naar de startpose. Na elke stap wordt de positie geprint. Zorg dat het werkgebied vrij is.

## Camera en markers

### `UFactoryCameraTest.py`

Test de combinatie van robot en camera. De robot gaat naar home, naar de observatiepositie, maakt een foto en gaat terug naar home. Daarna kun je via een menu kiezen:

| Toets | Actie |
|-------|-------|
| `o` | Naar observatiepositie (met hulpkruis in het camerabeeld) |
| `r` | Naar rustpositie |
| `p` | Foto nemen en markers tonen |
| `q` | Terug naar home en afsluiten |

### `markerTest.py`

De robot gaat naar de observatiepositie, maakt een foto en gaat terug naar home. In de foto worden de markers van het werkvlak gedetecteerd. Het venster `Crop` toont het uitgesneden werkvlak en `Marker` toont de gedetecteerde markers. Menu: `p` foto nemen, `q` afsluiten.

## Objectherkenning

### `ObjectDetectorTest.py`

Zoals `markerTest.py`, maar op de foto wordt een object gezocht met `ObjectDetector` (HSV-filter). Het type en de kleur stel je bovenin het script in met `OBJECT_TYPE` en `OBJECT_COLOR`. Positie, type en kleur van het object worden geprint en het resultaat wordt getoond in het venster `Result`. Menu: `p` foto nemen, `q` afsluiten.

## Pick-and-place

### `SinglePickAndPlace.py`

Zoekt een object op het werkvlak (kleur en vorm via `OBJECT_COLOR` en `OBJECT_TYPE` bovenin het script), rekent de positie om met de kalibratie uit `workspace.json` en pakt het object met de gripper op. Daarna wordt het object naar een vaste positie in robotcoördinaten verplaatst. Kalibreer eerst het werkvlak en pas zo nodig de objecthoogte en plaatspositie in het script aan. Na afloop druk je op een toets in een beeldvenster om af te sluiten.

### `MultiplePickAndPlace.py`

Sorteert objecten van het werkvlak in bakjes links van het werkvlak. Welke kleuren en vormen worden gesorteerd staat bovenin het script in `COLORS` en `SHAPES`; standaard rood en blauw, per kleur eerst vierkant en dan de rest (4 bakjes, hart-op-hart 40 mm). Per object maakt de robot een foto, pakt het object met de gripper en legt het in het bijbehorende bakje. Dit herhaalt zich tot er geen object van die kleur en vorm meer ligt (maximaal 10 per combinatie). De bakjespositie staat bovenin het script: `BIN_FIRST_X`, `BIN_Y`, `BIN_Z` en `BIN_PITCH`. Pas deze aan naar jouw opstelling en kalibreer eerst het werkvlak.

### `FruitDetectorTest.py`

Test de fruitherkenning van opdracht 3. De robot gaat naar de observatiepositie en via een menu kun je een foto nemen (`p`). Het programma toont de gevonden markers en het fruit met kader, soort en zekerheid (confidence), en print per stuk fruit de positie in het werkvlak en in robotcoördinaten (als `workspace.json` er is). Met `q` gaat de robot terug naar home en stopt het programma. Het modelbestand moet aanwezig zijn, zie `FRUIT_MODEL_FILE` in `config.py`.

### `SimpleFruits.py`, `SimpleFruitsRoboflow.py`

Fruitherkenning met een model van Roboflow (`simplefruits`) op het livebeeld van de camera. `SimpleFruits.py` stuurt elk beeld naar de Roboflow-webservice en toont het resultaat; `SimpleFruitsRoboflow.py` tekent de gevonden objecten zelf in het beeld. Stoppen kan met een willekeurige toets (met het beeldvenster actief) of door op het kruisje van een venster te klikken. Beide scripts zijn nog niet getest.

### `SimpleFruitsYoloV5.py`

Fruitherkenning met een lokaal YOLOv5-model (`support\SimpleFruitsv1iyolov5pytorch.pt`) op het livebeeld, inclusief weergave van de FPS. Druk op een willekeurige toets (met het beeldvenster actief) of klik op het kruisje van het venster om te stoppen. Dit script is nog niet getest. YOLOv5 wordt bij de eerste start via `torch.hub` van GitHub gedownload (internet nodig). Het modelbestand staat niet in git (te groot); zet `SimpleFruitsv1iyolov5pytorch.pt` zelf in de map `examples\support`.

> De Roboflow-scripts bevatten een API-sleutel in de code. Zet deze liever in een omgevingsvariabele en deel hem niet.

## Werkvlak

### `WorkspaceTestRelativePose.py`

Leest de kalibratie uit `workspace.json` (gemaakt met `tools\calibrate_workspace.py`) en print de robotpositie van de vier hoeken, het midden en het punt x = 0,25, y = 0,25 van het werkvlak. De robot beweegt niet.

## Transformaties en inverse kinematica

### `TransfersAndInverseKinematica\translationinversekinematica.py`

Uitleg-voorbeeld met `pytransform3d` en `ikpy`: transformaties tussen wereld, voetstuk, robot, camera en doos worden opgebouwd en geplot. Daarna worden de gewrichtswaarden berekend met inverse kinematica op basis van `Ned.urdf` (een Niryo Ned-robot, dus niet de Lite 6). Het script moet vanuit zijn eigen map worden gestart, omdat `Ned.urdf` relatief wordt geladen.

## Overige bestanden

| Bestand | Beschrijving |
|---------|--------------|
| `cam_intrinsics.yaml` | Cameraparameters (intrinsics); dezelfde waarden staan in `workspace\camera_intrinsics.json`, dat wordt gebruikt voor lenscorrectie (`UNDISTORT` in `config.py`) |
| `support\` | Plaats hier het getrainde YOLOv5-model (`.pt` en `.onnx`) voor de fruitherkenning; deze bestanden staan niet in git. `FruitDetectorTest.py` en opdracht 3 gebruiken het `.onnx`-bestand |
