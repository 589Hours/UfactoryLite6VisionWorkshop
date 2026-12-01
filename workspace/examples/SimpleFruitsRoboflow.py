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


# Camera with the settings from config.py (CAMERA_INDEX, brightness, contrast, saturation)
camera = camera_from_config(display_stream=False)

while(True):
    frame = camera.take_photo(display_photo=False, fresh=False)
    cv2.imshow('Original', frame)
    image = frame

    # infer on a local image
    predictions = model.predict(frame, confidence=40, overlap=30).json()

    for bounding_box in predictions['predictions']:
        x0 = bounding_box['x'] - bounding_box['width'] / 2
        x1 = bounding_box['x'] + bounding_box['width'] / 2
        y0 = bounding_box['y'] - bounding_box['height'] / 2
        y1 = bounding_box['y'] + bounding_box['height'] / 2

        start_point = (int(x0), int(y0))
        end_point = (int(x1), int(y1))
        cv2.rectangle(image, start_point, end_point, color=(255, 0, 0), thickness=1)

        cv2.putText(
            image,
            bounding_box["class"],
            (int(x0), int(y0) - 10),
            fontFace=cv2.FONT_HERSHEY_SIMPLEX,
            fontScale=0.6,
            color=(255, 255, 255),
            thickness=2
        )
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