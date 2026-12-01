# Opdracht 1: Part picking and placing

:::{important}
Voordat je aan de opdracht begint, dien je de volgende instructies te doorlopen:
- Installatie van de software en workshop bestanden, zie [Installatie instructies](install.md)
- Verbind de Ufactory Lite 6 robot met je computer en zorg dat deze correct is ingesteld, zie [setup instructies](setup.md)
:::

## Opdracht 1.1: Robot testen met de webinterface

Controleer of de robot correct is aangesloten en ingeschakeld. Open de webinterface van de robot door in je browser het IP-adres van de robot in te voeren gevolgd door `:18333`. Bijvoorbeeld:
```
192.168.1.100:18333
```
Vervang `192.168.1.100` door het IP-adres van jouw robot.

Zorg ervoor dat je de robot kunt besturen via de webinterface voordat je verder gaat met de volgende opdrachten.

## Opdracht 1.2: Robot testen met Python programma

Open in Visual Studio Code het voorbeeldprogramma `PositionDemo.py` (map `workspace/examples`, zie ook [examples_README.md](examples_README.md)) en voer het uit om te controleren of de robot correct reageert op de commando's vanuit het Python programma.

:::{note}
Het programma zal naar alle waarschijnlijkheid niet goed functioneren omdat het IP-adres van de robot nog niet correct is ingesteld. Open het bestand `workspace/config.py`, zoek de volgende regel en vervang het IP-adres door het IP-adres van jouw robot:
```python
ROBOT_IP = '192.168.1.193'
```
Alle voorbeeldprogramma's en tools lezen het IP-adres uit dit bestand, dus je hoeft dit maar één keer te doen. Gebruik in je eigen programma's ook `config.ROBOT_IP`:
```python
import config
robot_ip = config.ROBOT_IP
```
:::

Bestudeer het voorbeeldprogramma en let op hoe de commando's naar de robot worden gestuurd. Probeer vervolgens zelf enkele commando's aan te passen en uit te voeren om vertrouwd te raken met het besturen van de robot via Python.

Elk programma bevat in ieder geval de volgende regels:

```python
robot = XArmAPI(robot_ip)
robot.connect()

robot.clean_error()
robot.motion_enable(True)
robot.set_mode(0)
robot.set_state(0)
```

De functies zijn gedocumenteerd in de API documentatie van de XArm robot. Zie [XArm API documentatie](./xarm_api.md).

Om de robot naar een bepaalde positie te bewegen, kun je de functie `robot.set_position(x, y, z, roll, pitch, yaw)` gebruiken. Hierbij zijn `x`, `y` en `z` de coördinaten van de positie en `roll`, `pitch` en `yaw` de oriëntatie van het gereedschap. Bijvoorbeeld:
```python
robot.set_position(200, 0, 100, 0, 0, 0)
```
We noemen deze methode het bewegen naar een positie in de cartesiaanse ruimte.

Je kunt de robot ook via joint coördinaten (gewrichtshoeken) laten bewegen met de functie `robot.set_servo_angle(angle=[j1, j2, j3, j4, j5, j6])`. Hierbij zijn `j1` tot en met `j6` de hoeken van de gewrichten in graden. Bijvoorbeeld:
```python
robot.set_servo_angle(angle=[0, 0, 0, 0, 0, 0])
```
We noemen deze methode het bewegen naar een positie in de gewrichtsruimte.

## Opdracht 1.3: Bewegen naar posities
Teken een voorwerp (dat past in de gripper van de robot) af op de workspace (het witte vel onder de robot).
![image](../images/marked_brick.jpg)
Bepaal vervolgens de coördinaten van een positie boven het voorwerp waar de robot naartoe moet bewegen. Je kunt hierbij gebruik maken van de tool `print_robot_position.py` (map `workspace/tools`, zie ook [tools_README.md](tools_README.md)) om de huidige positie van de robot te printen en de coördinaten te bepalen. Wanneer deze tool gestart is kun je de robot handmatig verplaatsen en de coördinaten aflezen om de gewenste positie te bepalen.

Maak een programma dat de robot naar de eerder bepaalde positie boven het voorwerp beweegt met behulp van de functie `robot.set_position(x, y, z, roll, pitch, yaw)`. Zorg ervoor dat de `z`-waarde hoog genoeg is zodat de robot niet tegen het voorwerp botst. We noemen dit de pick-positie.

Bepaal vervolgens een drop-positie, dat is een positie boven de plek waar het voorwerp neergelegd moet worden. Bepaal deze positie in de gewrichtsruimte met de tool `print_robot_joints.py` (map `workspace/tools`) om de gewrichtshoeken te bepalen. Gebruik vervolgens de functie `robot.set_servo_angle(angle=[j1, j2, j3, j4, j5, j6])` om de robot naar deze positie te bewegen. We noemen dit de drop-positie.

Laat de robot 1-malig tussen de pick-positie en de drop-positie bewegen, en zorg ervoor dat de robot aan het eind in een `home`-positie staat. De home-positie kan bijvoorbeeld worden bereikt met de functie `robot.set_servo_angle(angle=[<zelf parameters hier invullen>])`.

## Opdracht 1.4: Oppakken van voorwerpen
Breid het programma uit zodat de robot het voorwerp kan oppakken. Dit kan bijvoorbeeld door de robot eerst naar de pick-positie te bewegen, vervolgens de gripper te sluiten om het voorwerp vast te grijpen, en daarna naar de drop-positie te bewegen om het voorwerp neer te leggen. Zorg ervoor dat de robot aan het eind weer in de home-positie staat.

De robot gebruikt de Lite 6 klemgripper. Je kunt de gripper sluiten (oppakken) en openen (loslaten) met de functies `gripper_close(robot)` en `gripper_open(robot)` uit de bibliotheek `xarm_support` (zie [xarm_support_README.md](xarm_support_README.md)). Bijvoorbeeld:
```python
from libraries.xarm_support.xarm_support import gripper_open, gripper_close, gripper_stop

gripper_open(robot)    # gripper open voordat je naar beneden beweegt
gripper_close(robot)   # object vastpakken
gripper_open(robot)    # object loslaten
gripper_stop(robot)    # motor van de gripper uitzetten aan het einde
```

:::{tip}
Beweeg eerst naar een positie boven het voorwerp, open de gripper, beweeg dan omlaag en sluit de gripper. Zo stoot de gripper het voorwerp niet weg.
:::

## Opdracht 1.5: Herhalen van het oppakken
Breid het programma verder uit zodat de robot meerdere voorwerpen kan oppakken en verplaatsen. Zorg ervoor dat de robot telkens terugkeert naar de home-positie na het neerleggen van een voorwerp. Je kunt hiervoor bijvoorbeeld een lijst van pick- en drop-posities bijhouden en een lus gebruiken om de robot door deze posities te laten bewegen.

Een voorbeeld van hoe je dit kunt doen:
```python
pick_positions = [(x1, y1, z1, roll1, pitch1, yaw1), (x2, y2, z2, roll2, pitch2, yaw2)]
drop_positions = [(j1_1, j2_1, j3_1, j4_1, j5_1, j6_1), (j1_2, j2_2, j3_2, j4_2, j5_2, j6_2)]

for pick, drop in zip(pick_positions, drop_positions):
    robot.set_position(*pick, wait=True)
    gripper_close(robot)
    robot.set_servo_angle(angle=drop, wait=True)
    gripper_open(robot)
    robot.set_servo_angle(angle=<home_parameters>)
```

## Opdracht 1.6: Bouwen van een muur
Druk de workspace `RobotVisionWorkspaceBricks2Wall.pdf` af en bepaal de posities van de stenen die gebruikt moeten worden om de muur te bouwen.
![image](../images/allignd_bricks.jpg)

Gebruik vervolgens de eerder beschreven methoden om de robot de stenen op te laten pakken en op de juiste plek te plaatsen om een muur te bouwen.

Het programma dient efficiënt de stenen op te pakken en op de juiste plek te plaatsen om een muur te bouwen. Dus alleen de positie van de eerste steen hoeft handmatig bepaald te worden, de rest kan relatief ten opzichte van de eerste steen worden berekend.
![image](../images/complete_wall.jpg)

:::{note}

Het `RobotVisionWorkspaceBricks2Wall.pdf` bestand kun je vinden in de `support/workspace` map van deze workshop. In de `support/objects` map vind je ook bestanden waarmee je stenen (bricks) kunt maken met behulp van een 3D-printer.
:::

### Opdracht 1.6.1: Uitdaging
Maak een programma dat een muur bouwt volgens onderstaande afbeelding.
![image](../images/extended_wall.jpg)