# import the opencv library
import cv2
import logging
import threading
import time
import numpy as np
from PIL import ImageEnhance
from PIL import Image as PILImage

from libraries.vision import display


class usbCamera:
    """
    USB camera that reads frames in a background thread and optionally shows a live stream.

    take_photo() waits for a frame captured after the call, so a photo taken directly
    after a robot movement does not show the scene from before or during the movement.

    The background thread only reads frames. Windows (live stream and photos) are shown
    through libraries.vision.display, because OpenCV windows must all be handled by one thread.
    """

    FIRST_FRAME_TIMEOUT = 5.0  # seconds
    NEW_FRAME_TIMEOUT = 2.0    # seconds
    FRESH_FRAMES = 2           # number of new frames to wait for in take_photo(fresh=True)

    def __init__(self, cameraIndex=0, display_stream=True, frame_name="Stream", rotate_frame=False,
                 calibration=None):
        """
        :param cameraIndex: index of the camera (0 = first camera)
        :param display_stream: show the live stream in a window
        :param frame_name: name of the stream window
        :param rotate_frame: rotate the image 180 degrees
        :param calibration: optional CalibrationObject; photos are then corrected for lens distortion
        """
        self.vid = cv2.VideoCapture(cameraIndex)
        if not self.vid.isOpened():
            self.vid.release()
            for index in range(5):
                if index == cameraIndex:
                    continue
                self.vid = cv2.VideoCapture(index)
                if self.vid.isOpened():
                    logging.warning("Camera %s not available, using camera %s", cameraIndex, index)
                    break
                self.vid.release()
            else:
                raise RuntimeError("No camera found (tried index %s and 0-4)" % cameraIndex)

        self.stream_frame_name = frame_name
        self.display_stream = display_stream
        self.rotate_frame = rotate_frame
        self.calibration = calibration

        self.brightness = 1.0
        self.contrast = 1.0
        self.saturation = 1.0

        self.display_crosshair = False
        self.photo = None
        self.frame = None
        self.frame_count = 0
        self._frame_condition = threading.Condition()

        self.abort = False
        self.abort_ready = False
        self.thread = threading.Thread(target=self.thread_func, daemon=True)
        self.thread.start()

        # Wait for the first frame
        if not self._wait_for_frame(1, self.FIRST_FRAME_TIMEOUT):
            self.end()
            raise RuntimeError("Camera %s gives no images" % cameraIndex)

    def thread_func(self):
        while not self.abort:
            # read() blocks until the camera delivers the next frame. Reading at the camera's
            # own rate keeps the driver buffer empty, so frames are never old.
            ret, orig_frame = self.vid.read()
            if not ret or orig_frame is None:
                time.sleep(0.05)
                continue
            if self.rotate_frame:
                orig_frame = cv2.rotate(orig_frame, cv2.ROTATE_180)
            frame = self.adjust_image(orig_frame)
            with self._frame_condition:
                self.orig_frame = orig_frame
                self.frame = frame
                self.frame_count += 1
                self._frame_condition.notify_all()
            if self.display_stream:
                display_frame = frame
                if self.display_crosshair:
                    # Draw on a copy so photos and marker detection stay free of the overlay
                    display_frame = frame.copy()
                    height = display_frame.shape[0]
                    width = display_frame.shape[1]
                    cv2.line(display_frame, (int(width/2), 0), (int(width/2), height-1), (0, 255, 0), 1)
                    cv2.line(display_frame, (0, int(height/2)), (width-1, int(height/2)), (0, 255, 0), 1)
                display.show(self.stream_frame_name, display_frame)

        self.abort_ready = True

    def _wait_for_frame(self, frame_number, timeout):
        """Wait until frame number frame_number has been read. Returns False on timeout."""
        end_time = time.time() + timeout
        with self._frame_condition:
            while self.frame_count < frame_number:
                remaining = end_time - time.time()
                if remaining <= 0 or self.abort:
                    return False
                self._frame_condition.wait(remaining)
        return True

    def enable_crosshair(self, enable):
        self.display_crosshair = enable

    def end(self):
        self.abort = True
        if self.thread.is_alive() and threading.current_thread() is not self.thread:
            self.thread.join(timeout=2.0)
        # Close all the windows
        display.close_all()
        self.vid.release()

    def take_photo(self, display_photo=True, frame_name="Photo", fresh=True):
        """
        Return a copy of the current camera image.

        :param display_photo: show the photo in a window
        :param frame_name: name of that window
        :param fresh: wait for a frame captured after this call (recommended after a robot movement)
        """
        if fresh:
            with self._frame_condition:
                target = self.frame_count + self.FRESH_FRAMES
            if not self._wait_for_frame(target, self.NEW_FRAME_TIMEOUT):
                logging.warning("No new camera frame received, using the last frame")
        with self._frame_condition:
            if self.frame is None:
                raise RuntimeError("No camera image available")
            self.photo = self.frame.copy()
        if self.calibration is not None:
            self.photo = self.calibration.undistort_image(self.photo)
        if display_photo:
            display.show(frame_name, self.photo)
        return self.photo

    def display_photo(self, frame_name="Photo"):
        if self.photo is not None:
            display.show(frame_name, self.photo)

    def adjust_image(self, img):
        if self.brightness == self.contrast == self.saturation == 1.:
            return img

        im_pil = PILImage.fromarray(img)

        if self.brightness != 1.:
            brightness_filter = ImageEnhance.Brightness(im_pil)
            im_pil = brightness_filter.enhance(self.brightness)

        if self.contrast != 1.:
            contrast_filter = ImageEnhance.Contrast(im_pil)
            im_pil = contrast_filter.enhance(self.contrast)

        if self.saturation != 1.:
            color_filter = ImageEnhance.Color(im_pil)
            im_pil = color_filter.enhance(self.saturation)

        # For reversing the operation:
        im_np = np.asarray(im_pil)
        return im_np

    def set_brightness(self, brightness):
        self.brightness = brightness

    def set_contrast(self, contrast):
        self.contrast = contrast

    def set_saturation(self, saturation):
        self.saturation = saturation


def camera_from_config(display_stream=True, frame_name="Stream"):
    """
    Create a usbCamera with the settings from workspace/config.py
    (CAMERA_INDEX, brightness/contrast/saturation and optional lens correction).
    """
    import config
    calibration = None
    if getattr(config, "UNDISTORT", False):
        from libraries.vision.CalibrationObject import CalibrationObject
        calibration = CalibrationObject.set_from_json_file(config.CAMERA_INTRINSICS_FILE)
    camera = usbCamera(config.CAMERA_INDEX, display_stream=display_stream, frame_name=frame_name,
                       calibration=calibration)
    camera.set_brightness(config.CAMERA_BRIGHTNESS)
    camera.set_contrast(config.CAMERA_CONTRAST)
    camera.set_saturation(config.CAMERA_SATURATION)
    if calibration is not None:
        width = int(camera.vid.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(camera.vid.get(cv2.CAP_PROP_FRAME_HEIGHT))
        if calibration.image_size != (width, height):
            logging.warning("Camera resolution %sx%s does not match the intrinsics (%sx%s); "
                            "lens correction may be inaccurate", width, height, *calibration.image_size)
    return camera
