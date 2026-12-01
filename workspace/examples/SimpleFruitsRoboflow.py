'''
Not tested yet
'''


import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # allow running this file directly
import config  # camera index: CAMERA_INDEX in workspace/config.py
from libraries.vision.usbCamera import camera_from_config  # same camera settings as the other examples
from roboflow import Roboflow
import cv2

rf = Roboflow(api_key="K3sks4IiHf1jC7nMw6YN")
project = rf.workspace().project("simplefruits")
model = project.version(1).model


# Box color per fruit (BGR)
CLASS_COLORS = {"apple": (0, 0, 255), "banana": (0, 220, 255), "orange": (0, 140, 255)}


def draw_label(image, text, x, y, color):
    """Text with a filled background, so it is readable on any image."""
    (w, h), baseline = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)
    y = max(y, h + baseline)  # keep the label inside the image
    cv2.rectangle(image, (x, y - h - baseline), (x + w + 4, y), color, cv2.FILLED)
    cv2.putText(image, text, (x + 2, y - baseline), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1, cv2.LINE_AA)


def draw_prediction(image, bounding_box):
    """Draw one Roboflow prediction: box, center, class with confidence, and center/size in pixels."""
    cx, cy = bounding_box['x'], bounding_box['y']
    w, h = bounding_box['width'], bounding_box['height']
    x0, y0 = int(cx - w / 2), int(cy - h / 2)
    x1, y1 = int(cx + w / 2), int(cy + h / 2)
    color = CLASS_COLORS.get(bounding_box['class'], (0, 255, 0))

    cv2.rectangle(image, (x0, y0), (x1, y1), color, thickness=2)
    cv2.drawMarker(image, (int(cx), int(cy)), color, markerType=cv2.MARKER_CROSS, markerSize=12, thickness=2)

    # Above the box: class and confidence, below the box: center and size in pixels
    draw_label(image, f"{bounding_box['class']} {bounding_box['confidence'] * 100:.0f}%", x0, y0 - 2, color)
    draw_label(image, f"({cx:.0f}, {cy:.0f}) {w:.0f}x{h:.0f}px", x0, min(y1 + 16, image.shape[0] - 1), color)


# Camera with the settings from config.py (CAMERA_INDEX, brightness, contrast, saturation)
camera = camera_from_config(display_stream=False)

while(True):
    frame = camera.take_photo(display_photo=False, fresh=False)
    cv2.imshow('Original', frame)
    image = frame.copy()  # draw on a copy, so 'Original' stays clean

    # infer on a local image
    predictions = model.predict(frame, confidence=40, overlap=30).json()

    for bounding_box in predictions['predictions']:
        draw_prediction(image, bounding_box)
    cv2.imshow('predictions', image)
    if cv2.waitKey(1) != -1:
        break
    # window closed with the X button
    if any(cv2.getWindowProperty(name, cv2.WND_PROP_VISIBLE) < 1 for name in ('Original', 'predictions')):
        break
# After the loop release the camera
camera.end()
cv2.destroyAllWindows()

# visualize your prediction
# model.predict("your_image.jpg", confidence=40, overlap=30).save("prediction.jpg")

# infer on an image hosted elsewhere
# print(model.predict("URL_OF_YOUR_IMAGE", hosted=True, confidence=40, overlap=30).json())