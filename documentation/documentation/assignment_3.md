# Opdracht 3: Part Picking met AI

In opdracht 2 herkende je objecten met regels die je zelf instelde: een kleurfilter (HSV) en het aantal hoeken van een contour. Dat werkt goed voor kubussen en cilinders met een duidelijke kleur, maar niet voor voorwerpen met wisselende vormen en kleuren, zoals fruit. In deze opdracht gebruik je daarom kunstmatige intelligentie (AI): een neuraal netwerk dat getraind is om fruit te herkennen. Daarna pak je een stuk fruit op met een **vacuümgripper** (zuignap).

:::{important}
Voordat je aan deze opdracht begint, moet opdracht 2 af zijn: de camera is gemonteerd, de markers worden herkend en je weet hoe `SinglePickAndPlace.py` werkt.
:::

## Achtergrond: fruit herkennen met YOLO

Het model heet **simplefruits**. Het is een YOLOv5-netwerk ("You Only Look Once") dat getraind is op een dataset met foto's van drie soorten fruit:

| Klasse | Fruit |
|--------|-------|
| `apple` | appel |
| `banana` | banaan |
| `orange` | sinaasappel |

Het netwerk krijgt een camerabeeld (geschaald naar 416 x 416 pixels) en geeft voor elk gevonden stuk fruit terug:
- een **kader** (bounding box) om het fruit;
- de **klasse**: welke soort fruit het is;
- de **zekerheid** (confidence): een getal tussen 0 en 1 dat aangeeft hoe zeker het netwerk is.

Het netwerk vindt vaak meerdere, overlappende kaders voor hetzelfde stuk fruit. Die worden samengevoegd met *non-maximum suppression* (NMS): van overlappende kaders blijft alleen het zekerste over.

Je hoeft dit niet zelf te programmeren. De klasse `FruitDetector` in `libraries/vision/FruitDetector.py` doet het voor je, zie de [README van de vision-bibliotheek](vision_README.md):

```python
from libraries.vision.FruitDetector import FruitDetector, draw_detections

detector = FruitDetector(conf_threshold=0.5)
found, detections = detector.detect_in_workspace(image)   # found: zijn de markers gevonden?
for d in detections:                                       # zekerste eerst
    print(d.label, d.confidence, d.workspace_pos)
```

`d.workspace_pos` is de positie van het midden van het kader in het werkvlak, op dezelfde manier als bij de `ObjectDetector`. Met `workspace.to_robot(*d.workspace_pos)` reken je die om naar robotcoördinaten.

:::{note}
Een neuraal netwerk herkent alleen wat het heeft geleerd. Het kent alleen appels, bananen en sinaasappels, en het kan zich vergissen. Een rood blokje of een bal kan ook als appel worden gezien. Daarom is de zekerheid belangrijk.
:::

## Voorbereidingen

### Vacuümgripper monteren
Vervang de klemgripper door de vacuümgripper. De vacuümgripper wordt op dezelfde manier aangestuurd als de klemgripper. In de bibliotheek `xarm_support` zijn daarvoor aparte namen beschikbaar, zodat je programma duidelijk leesbaar blijft:

```python
from libraries.xarm_support.xarm_support import vacuum_on, vacuum_off, vacuum_stop

vacuum_on(robot)    # zuigen: object vastpakken (zelfde signaal als gripper_close)
vacuum_off(robot)   # loslaten (zelfde signaal als gripper_open)
vacuum_stop(robot)  # aan het einde van je programma
```

### Modelbestand
Het model staat niet in de repository, omdat het bestand te groot is. Je begeleider geeft je het bestand `SimpleFruitsv1iyolov5pytorch-simplified.onnx`. Zet het in de map `workspace/examples/support`. Het pad staat in `FRUIT_MODEL_FILE` in `workspace/config.py`.

### Werkvlak kalibreren met de zuignap
De hoogtes in `workspace.json` horen bij het gereedschap waarmee je hebt gekalibreerd. De zuignap is anders van lengte dan de kalibratietool in de klemgripper. Kalibreer het werkvlak daarom opnieuw met `calibrate_workspace.py`, en wijs de markers nu aan met het midden van de zuignap. Dan geeft `workspace.to_robot()` direct de hoogte waarop de zuignap het papier raakt.

## Opdracht 3.1: Fruitherkenning testen

Leg een paar stuks fruit op het werkvlak en start `FruitDetectorTest.py` (map `workspace/examples`, zie [examples_README.md](examples_README.md)). Druk op `p` om een foto te maken.

Onderzoek en noteer:
- Wordt elk stuk fruit gevonden, en als de juiste soort?
- Hoe hoog is de zekerheid? Verandert die als je het fruit draait of verschuift?
- Wat gebeurt er als je een kubus of cilinder uit opdracht 2 op het werkvlak legt?
- Wat gebeurt er als fruit half buiten het werkvlak ligt?
- Kies op basis hiervan een minimale zekerheid voor je programma.

## Opdracht 3.2: Eén stuk fruit oppakken

Maak een programma dat **één stuk fruit van een gekozen soort** (bijvoorbeeld een appel) herkent, met de vacuümgripper oppakt en in een bakje naast het werkvlak legt. Liggen er meerdere stuks fruit, dan moet het programma toch de juiste soort pakken. Eindig in de home-positie.

## Opdracht 3.3 (extra): Fruit sorteren

Breid je programma uit zodat al het fruit op het werkvlak wordt opgepakt en per soort in een eigen bakje komt.

## Tips

**Begin met wat je al hebt.**
Neem `SinglePickAndPlace.py` als basis. Vervang de `ObjectDetector` door de `FruitDetector`, en `gripper_open`/`gripper_close` door `vacuum_on`/`vacuum_off`. De draaiing van de gripper (yaw) is bij een zuignap niet belangrijk.

**Kies de juiste detectie.**
`detect_in_workspace()` geeft een lijst, met de zekerste detectie eerst. Loop door de lijst en neem de eerste met de gewenste `label` en een zekerheid boven jouw minimum. Is er geen geschikte detectie, laat het programma dan netjes stoppen in plaats van ergens anders te gaan zuigen.

**Bepaal de hoogte van het fruit.**
`workspace.to_robot()` geeft de hoogte van het papier. De zuignap moet op de **bovenkant** van het fruit komen. Meet de hoogte van jouw fruit (liggend) en zet die in een dictionary:

```python
FRUIT_HEIGHT = {"apple": 70.0, "banana": 35.0, "orange": 70.0}  # mm, meet je eigen fruit
z_top = z_papier + FRUIT_HEIGHT[d.label]
```

**Zuig voorzichtig.**
- Stop eerst ruim boven het fruit (bijvoorbeeld 40 mm) en controleer of de positie klopt.
- Zet de zuiging aan en zak het laatste stuk langzaam, bijvoorbeeld `robot.set_position(x, y, z, 180, 0, 0, speed=20, wait=True)`.
- Druk een paar millimeter in (iets lager dan de bovenkant), zodat de zuignap goed afsluit.
- Wacht even voordat je omhoog gaat, zodat het vacuüm kan opbouwen.
- Zuig op een glad en vlak stuk: bij een appel of sinaasappel bovenop in het midden, bij een banaan in het midden.

**Parallax: de camera kijkt schuin naar het fruit.**
Fruit is hoog vergeleken met de kubussen uit opdracht 2. Ligt het fruit niet recht onder de camera, dan lijkt het verder van het midden te liggen dan het werkelijk is, omdat de camera er schuin op kijkt. Hoe hoger het fruit en hoe verder van het midden, hoe groter de fout (al snel 1 à 2 cm). Merk je dat de robot steeds naar buiten toe mis zuigt, corrigeer dan zo:

- Bepaal het punt recht onder de camera. Als de camera recht naar beneden kijkt, is dat het midden van het camerabeeld. Met `get_workspace_transform()` en `image_to_workspace()` reken je het om naar een werkvlakpositie.
- Het midden van het kader hoort bij het midden van het fruit, op halve hoogte `h` boven het papier. Is `H` de hoogte van de camera boven het papier, dan ligt het echte punt een factor `(1 - h / H)` dichter bij het punt onder de camera:

$$x_{echt} = x_{onder\,camera} + (x_{gemeten} - x_{onder\,camera}) \cdot \left(1 - \frac{h}{H}\right)$$

en hetzelfde voor $y$.

**Test eerst zonder te zuigen.**
Laat de robot eerst alleen boven het fruit stoppen en kijk of de zuignap er recht boven hangt. Pas daarna de beweging omlaag en het zuigen toe.

**Gebruik een nieuwe foto voor elk stuk fruit** (opdracht 3.3), en leg de bakjes buiten het werkvlak, zodat het netwerk het weggelegde fruit niet opnieuw ziet.

**Vensters tonen.**
Gebruik `display.show(...)` uit `libraries.vision.display` en `draw_detections()` om te zien wat het netwerk vindt.

**Werk veilig.**
Houd de noodstop binnen bereik, en zet `vacuum_stop(robot)` aan het einde van je programma (ook als er iets misgaat, bijvoorbeeld in een `finally`-blok).
