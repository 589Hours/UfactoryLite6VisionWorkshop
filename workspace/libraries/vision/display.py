"""
Show OpenCV windows from one thread.

OpenCV windows (HighGUI) are not thread-safe. On Windows a window belongs to the thread
that created it, and it only reacts (redraws, keys, closing) when that same thread calls
cv2.waitKey(). The camera shows its live stream while the main program is busy, for example
waiting for input() or for a robot movement. That is why every window is handled by one
background thread in this module.

Use these functions instead of cv2.imshow, cv2.waitKey and cv2.destroyAllWindows in programs
that use the camera:

    from libraries.vision import display

    display.show("Result", image)    # instead of cv2.imshow("Result", image)
    key = display.wait_key(0)        # instead of cv2.waitKey(0)
    display.close_all()              # instead of cv2.destroyAllWindows()

Programs that do not use the camera stream (for example tools/hsvFilterFromFile.py) can keep
using cv2.imshow directly, as long as they do not mix both ways in one program.
"""
import queue
import threading
import time

import cv2

_POLL_MS = 10

_lock = threading.Lock()
_pending_images = {}      # window name -> newest image that still has to be shown
_pending_commands = []    # ("close", name) or ("close_all", event)
_keys = queue.Queue()     # keys pressed in any window
_open_windows = set()     # only read and written by the display thread
_has_windows = False      # copy of bool(_open_windows) for other threads
_thread = None


def _ensure_thread():
    global _thread
    with _lock:
        if _thread is None or not _thread.is_alive():
            _thread = threading.Thread(target=_run, name="display", daemon=True)
            _thread.start()


def _run():
    global _has_windows
    while True:
        with _lock:
            images = dict(_pending_images)
            _pending_images.clear()
            commands = list(_pending_commands)
            _pending_commands.clear()

        for command in commands:
            if command[0] == "close":
                try:
                    cv2.destroyWindow(command[1])
                except cv2.error:
                    pass  # window was already closed
                _open_windows.discard(command[1])
            elif command[0] == "close_all":
                cv2.destroyAllWindows()
                _open_windows.clear()
                _has_windows = False
                command[1].set()

        for name, img in images.items():
            cv2.imshow(name, img)
            _open_windows.add(name)

        key = cv2.waitKey(_POLL_MS)
        if key != -1:
            _keys.put(key)

        # Forget windows the user closed with the X button
        for name in list(_open_windows):
            try:
                if cv2.getWindowProperty(name, cv2.WND_PROP_VISIBLE) < 1:
                    _open_windows.discard(name)
            except cv2.error:
                _open_windows.discard(name)
        _has_windows = bool(_open_windows)


def show(name, img):
    """Show img in the window called name (the window is created when needed)."""
    if img is None:
        return
    with _lock:
        _pending_images[name] = img.copy()
    _ensure_thread()


def wait_key(delay=0):
    """
    Wait for a key press in one of the windows, like cv2.waitKey().

    :param delay: milliseconds to wait; 0 (or less) waits until a key is pressed.
                  With delay 0 the function also returns when all windows are closed.
    :return: key code, or -1 when no key was pressed
    """
    if delay is None or delay <= 0:
        # Only keys pressed from now on count, like cv2.waitKey(0)
        while True:
            try:
                _keys.get_nowait()
            except queue.Empty:
                break
        while True:
            try:
                return _keys.get(timeout=0.1)
            except queue.Empty:
                with _lock:
                    pending = bool(_pending_images)
                if not _has_windows and not pending:
                    return -1
    try:
        return _keys.get(timeout=delay / 1000.0)
    except queue.Empty:
        return -1


def close(name):
    """Close one window."""
    with _lock:
        _pending_images.pop(name, None)
        _pending_commands.append(("close", name))
    _ensure_thread()


def close_all(timeout=1.0):
    """Close all windows, like cv2.destroyAllWindows()."""
    if _thread is None:
        cv2.destroyAllWindows()
        return
    done = threading.Event()
    with _lock:
        _pending_images.clear()
        _pending_commands.append(("close_all", done))
    _ensure_thread()
    done.wait(timeout)
