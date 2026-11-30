# Veelgestelde vragen

## Verbinding met de robot

**Mijn programma blijft hangen of geeft een time-out bij `robot.connect()`.**
Controleer het IP-adres in `workspace/config.py` (`ROBOT_IP`) en of je de webinterface `<robot-ip>:18333` in de browser kunt openen. Lukt dat niet, controleer dan het IP-adres van je laptop (subnet `192.168.1.x`, zie [setup](setup.md)) en zet de netwerkverbinding even uit en aan.

**De robot beweegt niet en het programma print `Move failed, code: ...`.**
De robot staat in een foutstatus of de positie is niet bereikbaar. Kijk in de webinterface welke fout er is, en zoek de code op in de [xArm API-codes](https://github.com/xArm-Developer/xArm-Python-SDK/blob/master/doc/api/xarm_api_code.md). Begin een programma altijd met een beweging naar `home_joint_angles`.

**De robot is met de hand te bewegen en reageert niet op mijn programma.**
De robot staat nog in mode 2 (handmatig verplaatsen), bijvoorbeeld na `print_robot_position.py`. Gebruik in je programma `robot.set_mode(0)` en `robot.set_state(0)`.

## Camera

**Ik zie een ander camerabeeld (bijvoorbeeld de webcam van mijn laptop).**
Zet `CAMERA_INDEX` in `workspace/config.py` op 1 of 2.

**`RuntimeError: No camera found` of `Camera 0 gives no images`.**
Controleer de USB-kabel, sluit andere programma's die de camera gebruiken (Teams, de Camera-app) en probeer een andere USB-poort.

**Het beeld is te donker of te licht.**
Pas `CAMERA_BRIGHTNESS` in `config.py` aan (1.0 is ongewijzigd).

## Markers en objectherkenning

**`Workspace markers not found` of `Markers Not Found !`.**
Alle vier markers moeten volledig in beeld zijn. Voorkom schaduwen en glimmend licht op het papier, en verschuif het werkvlak tot `markerTest.py` vier genummerde markers toont.

**Mijn object wordt niet gevonden.**
Bepaal de HSV-waarden opnieuw met `tools/hsvFilterFromStream.py` en gebruik ze in je programma, zie [opdracht 2](assignment_2.md). Rood heeft de optie "Revers HUE" nodig, omdat rood aan beide uiteinden van de hue-schaal ligt.

**Er gaan veel vensters open (`Work`, `Threshold`).**
Dat zijn hulpbeelden van de objectdetector. Zet `SHOW_DETECTOR_WINDOWS = False` in `config.py` om ze uit te zetten.

## Kalibratie en pick-and-place

**`Workspace file contains (almost) identical corner points`.**
De kalibratie is mislukt: de vier punten liggen op dezelfde plek. Voer `tools/calibrate_workspace.py` opnieuw uit en beweeg de kalibratietool echt naar elke marker voordat je op Enter drukt.

**De robot pakt net naast het object.**
Kalibreer het werkvlak opnieuw (het werkvlak kan verschoven zijn). Grijpt de robot te hoog of te laag, pas dan `GRASP_Z_OFFSET` aan; staat de gripper scheef, pas dan `GRIPPER_YAW_OFFSET` aan.

**De gripper gaat open als hij dicht moet.**
Zet `GRIPPER_INVERTED` in `workspace/config.py` om (van `True` naar `False` of andersom).
