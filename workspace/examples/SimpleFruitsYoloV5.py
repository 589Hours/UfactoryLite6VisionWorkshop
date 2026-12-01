'''
Not tested yet
'''
import torch
import numpy as np
import cv2
#import pafy
import time
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # allow running this file directly
import config  # camera index: CAMERA_INDEX in workspace/config.py
from libraries.vision.usbCamera import camera_from_config  # same camera settings as the other examples

MODEL_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'support', 'SimpleFruitsv1iyolov5pytorch.pt')

#  Run these commands in root of project:
# git clone https://github.com/ultralytics/yolov5.git
# pip install -U -r yolov5/requirements.txt

class ObjectDetection:
    """
    Class implements Yolo5 model to make inferences on a videostraem using OpenCV.
    """

    def __init__(self):
        """
        Initializes the class with youtube url and output file.
        :param url: Has to be as youtube URL,on which prediction is made.
        :param out_file: A valid output file name.
        """
        self.model = self.load_model()
        self.classes = self.model.names
        self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
        print("\n\nDevice Used:", self.device)

    def load_model(self):
        """
        Loads Yolo5 model from pytorch hub.
        :return: Trained Pytorch model.
        """
        model = torch.hub.load('ultralytics/yolov5', 'custom', path=MODEL_PATH,
                       force_reload=False)

        model.conf = 0.50  # confidence threshold (0-1)
        model.iou = 0.65  # NMS IoU threshold (0-1)
        return model

    def score_frame(self, frame):
        """
        Takes a single frame as input, and scores the frame using yolo5 model.
        :param frame: input frame in numpy/list/tuple format.
        :return: Labels and Coordinates of objects detected by model in the frame.
        """
        self.model.to(self.device)
        frame = [frame]
        results = self.model(frame)
        results.print()
        print(results.xyxy[0])
        print(results.pandas().xyxy[0])

        labels, cord = results.xyxyn[0][:, -1], results.xyxyn[0][:, :-1]
        return labels, cord

    def class_to_label(self, x):
        """
        For a given label value, return corresponding string label.
        :param x: numeric label
        :return: corresponding string label
        """
        return self.classes[int(x)]

    def plot_boxes(self, results, frame):
        """
        Takes a frame and its results as input, and plots the bounding boxes and label on to the frame.
        :param results: contains labels and coordinates predicted by model on the given frame.
        :param frame: Frame which has been scored.
        :return: Frame with bounding boxes and labels ploted on it.
        """
        labels, cord = results
        n = len(labels)
        x_shape, y_shape = frame.shape[1], frame.shape[0]
        for i in range(n):
            row = cord[i]
            if row[4] >= 0.2:
                x1, y1, x2, y2 = int(row[0] * x_shape), int(row[1] * y_shape), int(row[2] * x_shape), int(
                    row[3] * y_shape)
                bgr = (0, 255, 0)
                cv2.rectangle(frame, (x1, y1), (x2, y2), bgr, 2)
                cv2.putText(frame, self.class_to_label(labels[i]), (x1, y1), cv2.FONT_HERSHEY_SIMPLEX, 0.9, bgr, 2)

        return frame

    def __call__(self):
        """
        This function is called when class is executed, it runs the loop to read the video frame by frame,
        and write the output into a new file.
        :return: void
        """
        # Camera with the settings from config.py (CAMERA_INDEX, brightness, contrast, saturation)
        camera = camera_from_config(display_stream=False)

        while True:

            start_time = time.perf_counter()
            frame = camera.take_photo(display_photo=False, fresh=False)
            results = self.score_frame(frame)
            frame = self.plot_boxes(results, frame)
            end_time = time.perf_counter()
            fps = 1 / np.round(end_time - start_time, 3)
            cv2.putText(frame, f'FPS: {int(fps)}', (20, 70), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 255, 0), 2)
            cv2.imshow("img", frame)

            # waitKey returns -1 when no key is pressed
            if cv2.waitKey(1) != -1:
                break
            # window closed with the X button
            if cv2.getWindowProperty("img", cv2.WND_PROP_VISIBLE) < 1:
                break

        camera.end()
        cv2.destroyAllWindows()


# Create a new object and execute.
detection = ObjectDetection()
detection()