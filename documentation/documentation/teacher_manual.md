# Docentenhandleiding

## Doel van deze handleiding

Deze pagina is een leidraad voor practicumbegeleiders bij de workshop Vision Driven Robotics met de UFactory Lite 6. Hij beschrijft wat je vooraf klaarzet, waar studenten vaak vastlopen en waar je op let bij de opdrachten.

## Voorbereiding per opstelling

| Onderdeel | Controle |
|---|---|
| Robot op montageplaat, voeding en noodstop | Noodstop werkt en is binnen bereik van de student |
| Netwerk | Laptop in subnet `192.168.1.x`, webinterface `<robot-ip>:18333` bereikbaar |
| Klemgripper | Gemonteerd; `gripper_open` opent echt (anders `GRIPPER_INVERTED` in `config.py` omzetten) |
| Camera met 3D-geprinte mount | USB-camera vast op de robot, zie `support/camera_mount` |
| Kalibratietool | Geprint, zie `support/calibration_tool` |
| Werkvlakken | `RobotVisionWorkspaceBricks2Wall.pdf` (opdracht 1) en `RobotVisionWorkspaceV2.pdf` (opdracht 2) geprint op ware grootte |
| Objecten | Stenen 24x12x12 mm voor opdracht 1; kubussen en cilinders in rood en blauw voor opdracht 2, zie `support/objects` |
| Software | Python 3.12, VS Code, `pip install -r requirements.txt` in `workspace` |

Controleer vooraf op elke laptop dat `python -m unittest discover -s tests` (in de map `workspace`) slaagt. Dan zijn Python, OpenCV en de bibliotheek in orde, zonder dat robot of camera nodig zijn.

## Opbouw van de workshop

1. Installatie en robot aansluiten ([install](install.md), [setup](setup.md)).
2. Opdracht 1: robot bewegen in cartesische en gewrichtsruimte, oppakken en een muur bouwen zonder camera.
3. Opdracht 2: camera monteren, markers testen, HSV-waarden bepalen, werkvlak kalibreren, pick-and-place met vision en sorteren op kleur en vorm.

De bijbehorende presentaties (introductie, wereld van robotica, Python, kinematica, vision) sluiten aan bij deze volgorde. Ze staan niet in deze repository.

## Aandachtspunten per opdracht

**Opdracht 1**

- Studenten zetten het IP-adres in `workspace/config.py`. Een verkeerd IP-adres geeft een time-out bij `robot.connect()`.
- Laat de eerste beweging altijd een gewrichtsbeweging naar `home_joint_angles` zijn. Een rechtlijnige beweging vanuit een ongunstige stand kan een foutcode geven.
- Bij 1.6 (muur) is het doel dat alleen de eerste steen handmatig wordt bepaald en de rest wordt berekend. Kijk of studenten een lus met offsets gebruiken in plaats van losse posities.

**Opdracht 2**

- `markerTest.py` moet alle vier markers vinden. Lukt dat niet, dan is de belichting meestal te ongelijk of valt een marker buiten beeld.
- De HSV-waarden in `enums.py` zijn een startpunt; onder andere licht moeten studenten ze opnieuw bepalen met `hsvFilterFromStream.py`.
- Na elke verschuiving van het werkvlak moet `calibrate_workspace.py` opnieuw. Het resultaat komt altijd in `workspace/workspace.json`. Liggen de vier punten op dezelfde plek (de student heeft steeds op Enter gedrukt zonder de robot te verplaatsen), dan slaat het script niets op.
- Pakt de robot net naast het object, controleer dan eerst de kalibratie en daarna `GRASP_Z_OFFSET` en `GRIPPER_YAW_OFFSET` in het script. Grijpt hij structureel te hoog of te laag, dan verschilt de punt van de kalibratietool in hoogte van het grijppunt van de gripper; zie "Grijphoogte instellen" in opdracht 2.
- Voor 2.1 (sorteren) is `MultiplePickAndPlace.py` een volledig voorbeeld. Laat studenten het eerst begrijpen en daarna aanpassen, bijvoorbeeld met andere bakposities of een extra kleur.

## Beoordeling (suggestie)

- Opdracht 1.5: robot pakt meerdere voorwerpen in een lus en eindigt in home.
- Opdracht 1.6: muur staat, posities worden berekend vanuit de eerste steen.
- Opdracht 2.1: objecten worden correct gesorteerd op kleur en op vorm, zonder handmatig ingrijpen.

## Uitwerkingen

Deze repository is openbaar. Bewaar uitwerkingen daarom niet hier, maar in een aparte, besloten map voor begeleiders.

Zie ook de [veelgestelde vragen](faq.md).
