# Opdracht 2: Part picking and placing with vision

In deze opdracht gaan we aan de slag met het oppakken en plaatsen van objecten met behulp van vision. De objecten worden herkend door de camera op basis van kleur en vorm.

## Voorbereidingen
### Montage van de camera
Monteer de camera op de aangegeven positie zoals te zien is in de onderstaande afbeeldingen.
![image](../images/camera_mount1.jpg)   

![image](../images/camera_mount2.jpg)   


### Maken van een workspace
Druk het bestand `RobotVisionWorkspaceV2.pdf` (te vinden in de map `support/workspace`) af met een printer en positioneer de workspace onder de robot.

### Testen van de camera met de workspace
Start het programma `markerTest.py` (map `workspace/examples`, zie ook [examples_README.md](examples_README.md)) en bestudeer de weergegeven afbeeldingen. Controleer of alle markers correct worden herkend. Zie onderstaande afbeelding voor een voorbeeld.

![image](../images/object_detector_markers.png)
Als dit niet correct wordt weergegeven, verschuif dan de workspace zodat alle markers correct worden herkend.

Fixeer de workspace (met tape) zodat deze niet meer verschuift.

## Objectparameters bepalen
De objectparameters bestaan uit de HSV-kleurwaarden en de vorm van het object.

### Kleurspectra van de op te pakken objecten bepalen
Leg een object op de workspace zodat de camera het kan waarnemen.
Start de tool `hsvFilterFromStream.py` (map `workspace/tools`, zie ook [tools_README.md](tools_README.md)) en bepaal voor elk object de juiste HSV-kleurwaarden. Verplaats de sliders totdat alleen het object zichtbaar is en de achtergrond wordt uitgesloten.

:::{tip}
Werk zorgvuldig en kijk goed wat er gebeurt bij het verplaatsen van elke afzonderlijke slider.
:::

Hieronder is een voorbeeld voor de kleur rood weergegeven.
![image](../images/hsv_source_image.png)
  - Orgineel beeld

![image](../images/hsv_sliders_red.png)
  - Slider instellingen

Noteer deze waarden zorgvuldig, aangezien ze later gebruikt worden voor het herkennen van de objecten.

:::{tip}
Verschuif de objecten over de gehele workspace om te controleren of de kleurwaarden consistent worden herkend.
:::

### Testen van de kleurspectra
Start het programma `ObjectDetectorTest.py` (map `workspace/examples`) om te controleren of de objecten correct worden herkend.

Je kunt het type object en de kleur aanpassen in de code om te testen of de objecten correct worden herkend.

Zoek het volgende codefragment in `ObjectDetectorTest.py` en pas het aan om het gewenste object en kleur te testen.

```python
detector = ObjectDetector(
    obj_type=OBJECT_TYPE, obj_color=OBJECT_COLOR,
    workspace_ratio=1.0,
    ret_image_bool=True,
    )
```
De waardes voor `OBJECT_TYPE` en `OBJECT_COLOR` zijn bovenin het programma gedefineerd.
```python
OBJECT_TYPE = ObjectType.ANY
OBJECT_COLOR = ColorHSV.BLUE
```

De volgende `obj_type`-waarden zijn gedefinieerd (zie `libraries/vision/enums.py`):
```python
class ObjectType:
    SQUARE = 4
    CIRCLE = -1
    ANY = 0
```
De volgende `obj_color`-waarden zijn gedefinieerd:
```python
class ColorHSV:
    """
    MIN HSV, MAX HSV, Invert Hue (bool)
    """
    BLUE = [90, 100, 85], [125, 255, 255], False
    RED = [15, 80, 75], [170, 255, 255], True
    GREEN = [40, 60, 75], [85, 255, 255], False
    ANY = [0, 50, 100], [179, 255, 255], False
```
Je kunt ook eigen kleurwaarden gebruiken door een tuple van de vorm `([MIN_H, MIN_S, MIN_V], [MAX_H, MAX_S, MAX_V], Invert_Hue)` op te geven. Zie het voorbeeld hieronder.

```python
detector = ObjectDetector(
    obj_type=ObjectType.ANY,  obj_color=([15, 80, 75], [170, 255, 255], True),
    workspace_ratio=1.0,
    ret_image_bool=True,
    )
```

In onderstaande afbeelding kun je zien hoe een object wordt herkend op basis van de kleurwaarden die je hebt ingesteld.
![image](../images/object_detector_results.png)

De waarden die de objectdetector geeft zijn relatief, in % t.o.v. marker 1 in de workspace. Marker 1 dient als referentiepunt voor de kalibratie van de workspace. Later worden deze waarden omgerekend naar absolute coördinaten in de workspace (ten opzichte van de robot).

## Kalibratie van de workspace
Om de workspace correct te kalibreren, gebruik je het script `calibrate_workspace.py` (map `workspace/tools`, zie ook [tools_README.md](tools_README.md)). Dit script helpt bij het instellen van de referentiepunten in de workspace zodat de objectdetector de positie van objecten nauwkeurig kan bepalen.

Plaats in de gripper van de robot een kalibratietool, zie afbeelding hieronder.

![image](../images/calibarion_tool.jpg)

Voer het script `calibrate_workspace.py` uit om de kalibratie van de workspace te starten. Het script zal je begeleiden bij het instellen van de referentiepunten.
Zorg dat je de markers nauwkeurig "aanwijst" met de kalibratietool. De kalibratietool dient loodrecht te worden gehouden tijdens het aanwijzen van de markers; het programma geeft een waarschuwing als dit niet correct gebeurt.

![image](../images/calibration_point.jpg)

Na het succesvol kalibreren van de workspace wordt het JSON-bestand `workspace/workspace.json` aangemaakt met de kalibratiegegevens van de workspace. Een voorbeeld van de inhoud van dit bestand is hieronder weergegeven.

```json
{"UpperLeftPose": {"x": 173.642838, "y": -116.241768, "z": 90.18734}, "UpperRightPose": {"x": 172.243362, "y": 128.624191, "z": 88.854294}, "LowerRightPose": {"x": 413.970306, "y": 116.073051, "z": 89.728302}, "LowerLeftPose": {"x": 414.263641, "y": -110.855942, "z": 91.140907}}
```

:::{note}
Als de workspace verschoven is, moet je de kalibratie opnieuw uitvoeren om ervoor te zorgen dat de objectdetector de juiste posities van de objecten kan bepalen.
:::

### Grijphoogte instellen
De `z`-waarden in `workspace.json` zijn de robotposities waarbij de **punt van de kalibratietool** het papier raakt. De pick-and-place-scripts grijpen op die hoogte plus `GRASP_Z_OFFSET` (bovenin het script, standaard `0.0` mm). Dat klopt alleen als het grijppunt van de gripper even ver onder de robotflens zit als de punt van de kalibratietool. Is dat niet zo, dan grijpt de robot steeds te hoog of te laag.

Zo bepaal je `GRASP_Z_OFFSET`:
1. Leg een object op het werkvlak en zet de robot met de hand zo neer dat de gripper het object goed kan vastpakken (bijvoorbeeld halverwege de hoogte van het object).
2. Lees de `z`-waarde af met `print_robot_position.py` (map `workspace/tools`).
3. `GRASP_Z_OFFSET` = deze `z` min de `z` van het werkvlak op die plek (ongeveer het gemiddelde van de vier `z`-waarden in `workspace.json`).

Een positieve waarde betekent hoger grijpen. Vul dezelfde waarde in bij `SinglePickAndPlace.py` en `MultiplePickAndPlace.py`.

## Testen van enkelvoudige Pick and Place
Met het script `SinglePickAndPlace.py` (map `workspace/examples`, zie ook [examples_README.md](examples_README.md)) test je de enkelvoudige pick-and-place-functionaliteit van de robot. Het script gebruikt de camera en de objectdetector om een object te herkennen, rekent de positie om naar robotcoördinaten met behulp van de eerder gekalibreerde workspace (`workspace.json`), en stuurt vervolgens de robot aan om het object op te pakken en naar de opgegeven locatie te verplaatsen. Zorg ervoor dat de objecten correct zijn gepositioneerd binnen de gekalibreerde workspace voordat je het script uitvoert.

Pas bovenin `SinglePickAndPlace.py` de waarden `OBJECT_TYPE` en `OBJECT_COLOR` aan om het gewenste object en de gewenste kleur te testen. Ze worden gebruikt in het volgende codefragment:

```python
detector = ObjectDetector(
    obj_type=OBJECT_TYPE, obj_color=OBJECT_COLOR,
    workspace_ratio=1.0,
    ret_image_bool=True,
)
```

Bestudeer de werking van het script en probeer te begrijpen hoe de objectdetector en de robot samenwerken om de pick-and-place-taken uit te voeren.

## Opdracht 2.1
Maak een programma dat een aantal willekeurige objecten uitsorteert.
- Kleur: Sorteer de objecten op basis van hun kleur.
- Vorm: Sorteer de objecten op basis van hun vorm (bijvoorbeeld vierkant of rond, zie de klasse `ObjectType` in `libraries/vision/enums.py`).

Het programma moet de objecten detecteren met behulp van de camera en vervolgens de robot aansturen om de objecten naar de juiste locaties te verplaatsen. Je kunt hiervoor het script `SinglePickAndPlace.py` als basis gebruiken. `MultiplePickAndPlace.py` laat zien hoe je meerdere objecten in bakjes sorteert; pas dat aan aan de eisen van de opdracht.

Hieronder enkele voorbeeldafbeeldingen van een pick-and-place-opstelling:

![image](../images/gepositioneerde_objecten.jpg)

![image](../images/object_detector_camera.png)

![image](../images/object_detector_workspace.png)

### Tips voor opdracht 2.1

**Begin klein en bouw stap voor stap uit.**
Laat eerst één object van één kleur goed oppakken en wegleggen (zoals in `SinglePickAndPlace.py`). Voeg daarna pas een lus, een tweede kleur en de vorm toe. Test na elke stap met de robot.

**Maak van het oppakken en wegleggen een functie.**
Zet de stappen foto, detectie, omrekenen, pakken en wegleggen in één functie, bijvoorbeeld:

```python
def sorteer_een_object(robot, camera, workspace, kleur, vorm, bakje):
    """Pakt één object van deze kleur en vorm en legt het in het bakje.
    Geeft False terug als er geen object (meer) gevonden is."""
    ...
```

Je hoofdprogramma wordt dan een paar lussen die deze functie aanroepen. Zie `sort_one()` in `MultiplePickAndPlace.py` als voorbeeld.

**Maak na elk opgepakt object een nieuwe foto.**
Na het oppakken is de situatie op het werkvlak veranderd, en een object kan zijn verschoven. Hergebruik dus geen oude foto of oude posities.

**Bedenk een stopconditie.**
Als de detector geen object meer vindt (`status` is `False`), ben je klaar met die kleur of vorm. Zet er ook een maximum aantal pogingen in, zodat je programma niet eindeloos doorgaat als er iets misgaat.

**Kies een strategie voor kleur en vorm.**
Er zijn twee handige manieren:
- Zoek gericht per combinatie, bijvoorbeeld eerst `ColorHSV.RED` met `ObjectType.SQUARE`, dan `ColorHSV.RED` met `ObjectType.CIRCLE`, enzovoort.
- Zoek per kleur met `ObjectType.ANY`. De detector geeft dan het grootste object van die kleur, en `obj_type` vertelt je of het vierkant of rond is. Kies daarmee het bakje.

Een kubus ziet de camera van bovenaf als vierkant, een cilinder als cirkel.

**Leg de bakjesposities vast in een dictionary.**
Dan hoef je bij een extra kleur of vorm alleen een regel toe te voegen:

```python
bakjes = {
    ("rood", ObjectType.SQUARE): (190.0, -200.0, 150.0),
    ("rood", ObjectType.CIRCLE): (230.0, -200.0, 150.0),
    # ...
}
```

Bepaal de posities met `print_robot_position.py` en leg de bakjes **buiten** het werkvlak. Anders ziet de camera de weggelegde objecten opnieuw en probeert de robot ze nog een keer te pakken.

**Gebruik je eigen kleurwaarden.**
De waarden in `ColorHSV` zijn een startpunt. Zet de waarden die je met `hsvFilterFromStream.py` hebt bepaald als constanten bovenin je programma, bijvoorbeeld `MIJN_BLAUW = ([95, 100, 80], [125, 255, 255], False)`, en geef die mee als `obj_color`.

**Test de herkenning eerst zonder de robot te laten bewegen.**
Maak met `captureImage.py` een paar foto's van het werkvlak met objecten erop. Laat de `ObjectDetector` daarna op die opgeslagen foto's los (`cv2.imread(...)` in plaats van `camera.take_photo()`). Zo kun je kleuren en vormen snel uitproberen, en zie je met de vensters `Work` en `Threshold` wat de detector ziet.

**Controleer de omrekening naar robotcoördinaten.**
Print de positie die `workspace.to_robot()` teruggeeft voordat de robot beweegt, en vergelijk die met de plek van het object (bijvoorbeeld met `print_robot_position.py`). Met `WorkspaceTestRelativePose.py` zie je welke robotposities bij de hoeken en het midden van het werkvlak horen.

**Werk veilig.**
Laat de robot eerst op een ruime hoogte boven het object stoppen (maak `APPROACH_HEIGHT` tijdelijk groter) en kijk of de positie klopt voordat je naar beneden gaat. Houd de noodstop binnen bereik.

**Vensters tonen.**
Gebruik in programma's met de camera `display.show(...)` en `display.wait_key(...)` uit `libraries.vision.display`, niet `cv2.imshow` en `cv2.waitKey`. Zie de README van de vision-bibliotheek.

**Wordt een object niet gevonden?**
- Kijk in het venster `Threshold` of het object wit is en de achtergrond zwart. Zo niet, pas dan je HSV-waarden aan.
- Is het object wel wit maar wordt het toch niet gevonden? Contouren kleiner dan 400 pixels in het uitgesneden werkvlak worden genegeerd (`biggest_contours_finder` in `image_functions.py`). Een klein object kan daaronder vallen.
- Wordt een kubus als cirkel herkend of andersom? Leg het object niet tegen een ander object of tegen de rand van het werkvlak aan; dan smelten de contouren samen.
