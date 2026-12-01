"""
Hulpfuncties om debugvensters en -meldingen van de vision-bibliotheek aan of uit te zetten.

De instellingen komen uit workspace/config.py (SHOW_DETECTOR_WINDOWS, SHOW_MARKER_DEBUG).
Zonder config.py staan de detectorvensters aan en de markerdebug uit.
"""
from libraries.vision import display

try:
    import config as _config
    SHOW_DETECTOR_WINDOWS = getattr(_config, 'SHOW_DETECTOR_WINDOWS', True)
    SHOW_MARKER_DEBUG = getattr(_config, 'SHOW_MARKER_DEBUG', False)
except ImportError:
    SHOW_DETECTOR_WINDOWS = True
    SHOW_MARKER_DEBUG = False


def show_detector_window(name, img):
    if SHOW_DETECTOR_WINDOWS:
        display.show(name, img)


def show_marker_window(name, img):
    if SHOW_MARKER_DEBUG:
        display.show(name, img)


def marker_log(*args):
    if SHOW_MARKER_DEBUG:
        print(*args)
