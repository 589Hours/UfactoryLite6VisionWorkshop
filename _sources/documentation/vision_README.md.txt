# Vision-bibliotheek

Functies en klassen voor camerabeeld, markerdetectie, objectherkenning en het omrekenen van beeldposities naar robotposities. Importeer ze vanuit de map `workspace`:

```python
from libraries.vision.usbCamera import usbCamera, camera_from_config
from libraries.vision.markers_detection import extract_img_markers, draw_markers
from libraries.vision.ObjectDetector import ObjectDetector
from libraries.vision.FruitDetector import FruitDetector
from libraries.vision.Workspace import Workspace
from libraries.vision.enums import *
from libraries.vision import display
```

Overzicht van de bestanden:

| Bestand | Inhoud |
|---------|--------|
| [usbCamera.py](./usbCamera.py) | USB-camera met livestream en foto's |
| [display.py](./display.py) | Vensters tonen vanuit één thread (vervangt `cv2.imshow`/`cv2.waitKey`) |
| [markers_detection.py](./markers_detection.py) | Herkennen van de vier werkvlakmarkers |
| [ObjectDetector.py](./ObjectDetector.py) | Objecten zoeken op kleur en vorm |
| [FruitDetector.py](./FruitDetector.py) | Fruit herkennen met een neuraal netwerk (YOLOv5, opdracht 3) |
| [Workspace.py](./Workspace.py) | Werkvlak: relatieve beeldpositie naar robotpositie |
| [image_functions.py](./image_functions.py) | Beeldbewerking, contouren, weergave |
| [CalibrationObject.py](./CalibrationObject.py) | Cameraparameters (intrinsics) |
| [math_functions.py](./math_functions.py) | Hoeken en afstanden |
| [transform_functions.py](./transform_functions.py) | Euler-hoeken, quaternions en matrices |
| [enums.py](./enums.py) | Kleuren, objecttypes en morfologie-instellingen |
| [debug.py](./debug.py) | Debugvensters aan/uit via `config.py` |

---

## usbCamera.py

### `usbCamera(cameraIndex=0, display_stream=True, frame_name="Stream", rotate_frame=False, calibration=None)`

Opent de camera en leest in een aparte thread continu beelden, in het tempo van de camera zelf (zo raakt de buffer van de driver nooit vol met oude beelden). Is `display_stream` waar, dan wordt het livebeeld in een venster getoond. Met `rotate_frame` wordt het beeld 180° gedraaid. Met `calibration` (een `CalibrationObject`) worden foto's gecorrigeerd voor lensvervorming. Geeft de camera binnen 5 seconden geen beeld, dan volgt een `RuntimeError`. De camerathread leest alleen beelden; de livestream en foto's worden getoond via `display.py`.

| Methode | Beschrijving |
|---------|--------------|
| `take_photo(display_photo=True, frame_name="Photo", fresh=True)` | Geeft een kopie van het beeld terug en toont het eventueel. Met `fresh=True` wacht de functie op een beeld dat na de aanroep is gemaakt, zodat een foto direct na een robotbeweging niet de situatie van tijdens de beweging toont |
| `display_photo(frame_name="Photo")` | Toont de laatst genomen foto opnieuw |
| `enable_crosshair(enable)` | Zet een hulpkruis in het midden van de livestream aan of uit (alleen in de weergave, niet in de foto) |
| `set_brightness(waarde)`, `set_contrast(waarde)`, `set_saturation(waarde)` | Helderheid, contrast en verzadiging (1.0 = ongewijzigd) |
| `end()` | Stopt de thread, sluit de vensters en geeft de camera vrij. Roep dit altijd aan aan het einde |

```python
camera = usbCamera(0)
image = camera.take_photo(display_photo=False)
camera.end()
```

### `camera_from_config(display_stream=True, frame_name="Stream")`

Maakt een `usbCamera` met de instellingen uit `workspace/config.py`: `CAMERA_INDEX`, helderheid, contrast, verzadiging en (als `UNDISTORT = True`) lenscorrectie met `CAMERA_INTRINSICS_FILE`. Alle voorbeelden en tools gebruiken deze functie.

```python
camera = camera_from_config()
image = camera.take_photo()
camera.end()
```

---

## display.py

OpenCV-vensters zijn niet thread-safe: onder Windows hoort een venster bij de thread die het maakte, en het reageert alleen als diezelfde thread `cv2.waitKey()` aanroept. De livestream van de camera moet doorlopen terwijl je programma wacht op `input()` of op een robotbeweging. Daarom worden alle vensters door één achtergrondthread getoond. Gebruik in programma's met de camera deze functies in plaats van die van OpenCV:

| Functie | In plaats van | Beschrijving |
|---------|---------------|--------------|
| `display.show(name, img)` | `cv2.imshow(name, img)` | Toont een beeld in het venster `name` |
| `display.wait_key(delay=0)` | `cv2.waitKey(delay)` | Wacht op een toets in een van de vensters (in ms; 0 = tot er een toets is ingedrukt of alle vensters dicht zijn). Geeft de toetscode of -1 |
| `display.close(name)` | `cv2.destroyWindow(name)` | Sluit één venster |
| `display.close_all()` | `cv2.destroyAllWindows()` | Sluit alle vensters |

```python
from libraries.vision import display

display.show("Resultaat", image)
display.wait_key(0)
display.close_all()
```

> Gebruik in één programma niet zowel `cv2.imshow` als `display.show`. Programma's zonder livestream, zoals `tools/hsvFilterFromFile.py` en `tools/hsvFilterFromStream.py` (met `display_stream=False`), gebruiken gewoon `cv2.imshow`.

---

## markers_detection.py

Zoekt de vier cirkelvormige markers in de hoeken van het werkvlak. De markers worden gesorteerd als 1 = linksboven, 2 = rechtsboven, 3 = rechtsonder, 4 = linksonder.

| Functie | Beschrijving |
|---------|--------------|
| `extract_img_markers(img, workspace_ratio=1.0)` | Snijdt het werkvlak uit het beeld en rechtt het (perspectief). Geeft `(gelukt, afbeelding)` terug |
| `find_workspace_markers(img, workspace_ratio=1.0)` | Zoekt de vier markers en geeft ze gesorteerd (1 t/m 4) terug, of `None` |
| `get_workspace_transform(img, workspace_ratio=1.0)` | Geeft `(matrix, (breedte, hoogte))`: de perspectieftransformatie van camerapixels naar pixels van het uitgesneden werkvlak, of `(None, None)`. Gebruik met `cv2.perspectiveTransform` |
| `draw_markers(img, workspace_ratio=1.0)` | Tekent de gevonden markers met nummer in een kopie van het beeld. Geeft `(gelukt, afbeelding)` terug |
| `extract_sub_img(img, list_corners, ratio_w_h=1.0)` | Perspectieftransformatie van vier hoekpunten naar een rechthoekig beeld (korte zijde 400 pixels) |
| `find_markers_from_img_thresh(img_thresh, ...)` | Zoekt markerkandidaten in een zwart-wit beeld |
| `sort_markers_detection(list_markers)` | Sorteert vier markers op positie en oriëntatie |
| `complicated_sort_markers(list_markers, workspace_ratio)` | Kiest de beste vier markers als er 5 of 6 kandidaten zijn |

`workspace_ratio` is de verhouding tussen breedte en hoogte van het werkvlak. Hulpklassen: `PotentialMarker` (enkele cirkel) en `Marker` (samengevoegde cirkels met een identiteit "A" of "B").

> Met `SHOW_MARKER_DEBUG = True` in `config.py` toont `extract_img_markers` ook het venster `Thresholded Image` en print het beeldafmetingen.

---

## ObjectDetector.py

### `ObjectDetector(obj_type, obj_color, workspace_ratio=1.0, ret_image_bool=False)`

| Parameter | Betekenis |
|-----------|-----------|
| `obj_type` | `ObjectType.SQUARE`, `ObjectType.CIRCLE` of `ObjectType.ANY` |
| `obj_color` | Kleur uit `ColorHSV` of `ColorHSVPrime`, bijvoorbeeld `ColorHSVPrime.RED` |
| `workspace_ratio` | Breedte/hoogte-verhouding van het werkvlak |
| `ret_image_bool` | Geef een geannoteerd beeld terug |

| Methode | Beschrijving |
|---------|--------------|
| `extract_object_with_hsv(img)` | Volledige pijplijn: werkvlak uitsnijden, kleurfilter, grootste object zoeken. Geeft `(status, pose, objecttype, kleur, beeld)` terug. De positie in `pose.x` en `pose.y` is relatief (0 tot 1) binnen het werkvlak, `pose.yaw` is de hoek |
| `image_preprocess_with_hsv(im_work, use_s_prime=False)` | HSV-drempel gevolgd door een morfologische "open"-bewerking |
| `extract_biggest_blob(im_thresh)` | Zoekt het grootste object en bepaalt middelpunt, hoek, type en kleur (blauw, groen of rood) |
| `relative_pos_from_pixels(x, y)` | Pixelpositie naar relatieve positie (0 tot 1) |
| `get_hsv_parameters()`, `get_img()`, `get_im_thresh()`, `should_ret_image()`, `set_nb_sides(n)` | Hulpmethoden |

Losse functie: `get_annotated_image_rel_pos(img, list_pos, angle, write_on_top=True)` schrijft positie en hoek als tekst in het beeld.

```python
detector = ObjectDetector(ObjectType.ANY, ColorHSVPrime.RED, workspace_ratio=1.0, ret_image_bool=True)
status, pose, obj_type, obj_color, im_draw = detector.extract_object_with_hsv(image)
```

> `extract_object_with_hsv` toont ook de vensters `Work` (uitgesneden werkvlak) en `Threshold` (kleurfilter). Zet `SHOW_DETECTOR_WINDOWS = False` in `config.py` om ze uit te zetten.

---

## FruitDetector.py

Herkent fruit met het YOLOv5-model `simplefruits` (klassen `apple`, `banana` en `orange`). Het model draait als ONNX-bestand met OpenCV (`cv2.dnn`), dus PyTorch is niet nodig. Het modelbestand staat niet in git; het pad staat in `FRUIT_MODEL_FILE` in `config.py`.

### `FruitDetector(model_file=None, conf_threshold=0.5, nms_threshold=0.45, input_size=416)`

| Methode | Beschrijving |
|---------|--------------|
| `detect(img)` | Zoekt fruit in een camerabeeld. Geeft een lijst `Detection` terug, de zekerste eerst |
| `detect_in_workspace(img, workspace_ratio=1.0)` | Zoekt ook de markers en geeft `(markers_gevonden, detecties)` terug. Alleen fruit binnen het werkvlak; elke detectie heeft dan een `workspace_pos` |
| `detect_workspace_image(im_work)` | Zoekt fruit in het uitgesneden werkvlakbeeld (uitkomst van `extract_img_markers`). Kader en midden zijn in pixels van dat beeld; `workspace_pos` is ingevuld |

Er zijn drie varianten met dezelfde methoden; alleen de manier van herkennen verschilt:

| Klasse | Model | Nodig |
|--------|-------|-------|
| `FruitDetector` | ONNX-bestand (`FRUIT_MODEL_FILE`) met OpenCV | Alleen `requirements.txt` |
| `FruitDetectorTorch(model_file=None, conf_threshold=0.5, ...)` | PyTorch-bestand `.pt` (`FRUIT_MODEL_PT_FILE`) via YOLOv5 en `torch.hub` | `requirements-ml.txt`; de eerste keer internet |
| `FruitDetectorRoboflow(api_key=None, project=None, version=None, conf_threshold=0.5)` | Roboflow-webservice (`ROBOFLOW_*` in `config.py`) | `requirements-ml.txt` en internet |

Een `Detection` heeft de velden `label` (`"apple"`, `"banana"` of `"orange"`), `confidence` (0 tot 1), `box` (`x1, y1, x2, y2` in camerapixels), `center` (`x, y` in camerapixels) en `workspace_pos` (`x_rel, y_rel`, direct te gebruiken in `Workspace.to_robot(*detectie.workspace_pos)`).

| Functie | Beschrijving |
|---------|--------------|
| `draw_detections(img, detections)` | Kopie van het beeld met een kader en label per detectie |
| `image_to_workspace(point, matrix, size)` | Rekent een punt in het camerabeeld om naar een relatieve werkvlakpositie, met de uitkomst van `get_workspace_transform` |

```python
from libraries.vision.FruitDetector import FruitDetector, draw_detections

detector = FruitDetector(conf_threshold=0.6)
found, detections = detector.detect_in_workspace(image)
for d in detections:
    print(d)                                   # bijvoorbeeld: apple 0.87 center=(312, 240) workspace=(0.512, 0.433)
    x, y, z = workspace.to_robot(*d.workspace_pos)
display.show("Fruit", draw_detections(image, detections))
```

---

## Workspace.py

### `Workspace()`

Beschrijft het werkvlak met vier robotposities (de markers 1 t/m 4: `UpperLeftPose`, `UpperRightPose`, `LowerRightPose`, `LowerLeftPose`).

| Methode | Beschrijving |
|---------|--------------|
| `load(bestand)` / `save(bestand)` | Inlezen en opslaan van `workspace.json` (gemaakt met `tools\calibrate_workspace.py`). `load` geeft een `ValueError` bij een ongeldige of mislukte kalibratie |
| `to_robot(x_rel, y_rel)` | Rekent een relatieve positie (0 tot 1, `x_rel` van boven naar onder, `y_rel` van links naar rechts) om naar robotcoördinaten `x, y, z` in mm, met bilineaire interpolatie tussen de vier hoeken |
| `get_pose(x_rel, y_rel, yaw_rel=0.0)` | Als `to_robot`, maar geeft een `xarm_pose` terug met de gripper naar beneden (roll 180°, pitch 0°) en een yaw in graden die rekening houdt met de hoek van het object (`yaw_rel`, radialen) en de draaiing van het werkvlak |
| `set(ul, ur, lr, ll)` | Stelt de vier hoekposen in en berekent breedte, hoogte, oorsprong en hoek |
| `get()` | Geeft de vier hoekposen terug (rechtsboven, linksboven, rechtsonder, linksonder) |
| `is_valid()` | Controleert of de vier hoeken echt verschillend zijn |
| `to_json()` / `from_json(tekst)` | De hoekposen (x, y, z) als JSON-tekst |
| `calculate_parameters()` | Berekent breedte, hoogte, oorsprong (`origin`, linksboven) en hoek (`origin.yaw`, radialen) |

```python
import config
workspace = Workspace()
workspace.load(config.WORKSPACE_FILE)
x, y, z = workspace.to_robot(0.25, 0.25)
pose = workspace.get_pose(0.25, 0.25, 0.0)
```

> De oude naam `orgin` werkt nog, maar gebruik in nieuwe code `origin`.

---

## image_functions.py

**Beeldbewerking**

| Functie | Beschrijving |
|---------|--------------|
| `threshold_hsv(img, min_hsv, max_hsv, reverse_hue=False, use_s_prime=False)` | Zwart-wit masker van pixels binnen het HSV-bereik. `reverse_hue` is nodig voor rood |
| `morphological_transformations(im_thresh, morpho_type, kernel_shape, kernel_type)` | Erode, dilate, open of close op een zwart-wit beeld |
| `undistort_image(img, mtx, dist)` | Corrigeert lensvervorming met cameraparameters |
| `resize_img(img, width=None, height=None, inter=...)` | Schaalt een beeld; geef één maat op om de verhouding te behouden |
| `concat_imgs(tuple_imgs, axis=1)` | Voegt beelden samen (0 = onder elkaar, 1 = naast elkaar) |
| `compress_image(img, quality=90)` / `uncompress_image(data)` | Beeld naar JPEG-bytes (geeft `(gelukt, bytes)`) en terug |

**Contouren**

| Functie | Beschrijving |
|---------|--------------|
| `biggest_contours_finder(img, nb_contours_max=3)` | De grootste contouren in een zwart-wit beeld (kleiner dan 400 pixels² wordt genegeerd) |
| `biggest_contour_finder(img)` | De grootste contour |
| `get_contour_barycenter(contour)` | Zwaartepunt `(x, y)` van een contour |
| `get_contour_angle(contour)` | Oriëntatie in radialen, geschikt voor de gripper: bij een (bijna) vierkant de hoek van een zijde (-45° tot 45°), bij een langwerpig object de richting van de korte zijde (-90° tot 90°). Onafhankelijk van de OpenCV-versie |
| `draw_contours(img, contours)` | Tekent contouren in een kopie van het beeld |

**Werkvlak en positie**

| Functie | Beschrijving |
|---------|--------------|
| `extract_img_workspace(img, workspace_ratio=1.0)` | Uitgesneden werkvlak op basis van de markers |
| `relative_pos_from_pixels(img, x_pixels, y_pixels)` | Pixelpositie naar relatieve positie (0 tot 1) |

**Weergave**

| Functie | Beschrijving |
|---------|--------------|
| `show_img(window_name, img, wait_ms=1)` | Toont een beeld en geeft de ingedrukte toets terug |
| `show_and_check_close(window_name, img)` | Toont een beeld; geeft `True` bij `q` of Esc |
| `show_and_wait_close(window_name, img)` | Toont een beeld en wacht tot er een toets wordt ingedrukt |
| `add_annotation_to_image(img, text, write_on_top=True)` | Schrijft tekst in het beeld |

**Debug**

| Functie | Beschrijving |
|---------|--------------|
| `debug_threshold_color(img, color_hsv)` | Toont het effect van een kleurfilter |
| `debug_markers(img, workspace_ratio=1.0)` | Zelfde als `draw_markers` |

---

## CalibrationObject.py

### `CalibrationObject(mtx, dist)`

Bevat de cameramatrix (`mtx`) en vervormingscoëfficiënten (`dist`).

| Methode | Beschrijving |
|---------|--------------|
| `set_from_values(mtx, dist)`, `set_from_yaml(yaml)`, `set_from_json_file(bestand)`, `set_empty()` | Aanmaken vanuit waarden, vanuit een ingelezen YAML (`mtx`, `dist`), vanuit een JSON-bestand zoals `workspace/camera_intrinsics.json`, of leeg |
| `get_intrinsic_parameters()` | `fx`, `fy`, `cx`, `cy` als dictionary |
| `get_center_position()` / `get_center_position_int()` | Beeldmiddelpunt (`cx`, `cy`), eventueel afgerond |
| `get_cam_mtx_and_dist_coefs()`, `get_camera_info()` | De matrix en vervormingscoëfficiënten |
| `undistort_image(img)` | Corrigeert lensvervorming |
| `meters_to_pixels(length, width, z_offset)` | Rekent een afstand in meters om naar pixels op een bepaalde diepte |
| `is_set()` | `True` als de parameters zijn ingevuld |

Een voorbeeld van de parameters staat in `examples\cam_intrinsics.yaml`.


---

## math_functions.py

| Functie | Beschrijving |
|---------|--------------|
| `get_angle_2_points(x1, y1, x2, y2)` | Hoek van de lijn tussen twee punten in radialen |
| `euclidean_dist(x1, y1, x2, y2)` | Afstand tussen twee punten |
| `euclidean_dist_2_pts(p1, p2)` | Afstand tussen twee `(x, y)`-tuples |
| `euclidean_3d_dist(p1, p2)` | 3D-afstand tussen twee objecten met `x`, `y` en `z` |

---

## transform_functions.py

Transformaties tussen hoeken, quaternions en 4×4-matrices (ongewijzigd overgenomen uit de bekende `transformations`-bibliotheek). De standaard hoekvolgorde is `'sxyz'`.

| Functie | Beschrijving |
|---------|--------------|
| `euler_matrix(ai, aj, ak, axes='sxyz')` | Euler-hoeken naar 4×4-rotatiematrix |
| `euler_from_matrix(matrix, axes='sxyz')` | Rotatiematrix naar Euler-hoeken |
| `euler_from_quaternion(quaternion, axes='sxyz')` | Quaternion naar Euler-hoeken |
| `quaternion_matrix(quaternion)` | Quaternion naar 4×4-matrix |
| `quaternion_from_euler(ai, aj, ak, axes='sxyz')` | Euler-hoeken naar quaternion |
| `concatenate_matrices(*matrices)` | Vermenigvuldigt matrices |
| `euclidian_dist(point_a, point_b)` | Afstand tussen twee punten |

---

## enums.py

**Kleuren voor tekst:** `RED`, `PURPLE`, `ORANGE`, `GREEN`, `BLUE`, `WHITE`, `BLACK` (BGR-tuples).

| Klasse | Waarden | Gebruik |
|--------|---------|---------|
| `ColorHSV` | `BLUE`, `RED`, `GREEN`, `ANY` | HSV-bereik: (min, max, hue omkeren) |
| `ColorHSVPrime` | `BLUE`, `RED`, `GREEN`, `ANY` | Bereiken voor het filter met S' = S × V; gebruikt door `ObjectDetector` |
| `ObjectType` | `SQUARE` (4), `CIRCLE` (-1), `ANY` (0) | Vorm van het object |
| `MorphoType` | `ERODE`, `DILATE`, `OPEN`, `CLOSE` | Morfologische bewerking |
| `KernelType` | `RECT`, `ELLIPSE`, `CROSS` | Vorm van de kernel |
| `Command` | `GET_OBJECT_POS`, `GET_OBJECT_RELATIVE_POS` | Commando-ID's |

De HSV-waarden zijn eigenlijk bedoeld voor een Niryo-opstelling. Gebruik de scripts `tools\hsvFilterFromStream.py` en `tools\hsvFilterFromFile.py` om ze op jouw camera en verlichting af te stemmen.
