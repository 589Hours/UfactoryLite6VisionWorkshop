# import the opencv library
import os
import sys

# allow running this script directly by adding the repo root to sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config


import cv2
from libraries.vision.usbCamera import camera_from_config
from libraries.vision.enums import *
import easygui

def printMenu():
    print("Commands: ")
    print(" q --> Quit")
    print(" p --> Take Photo")
    print(" s --> Save Image")

def main():

    camera = camera_from_config()
    image = None

    while True:
        printMenu()
        ans = input("Enter Choice: ")
        ans = ans.lower()
        if ans == "q":
            camera.end()
            break

        if ans == "p":
            image = camera.take_photo()

        if ans == "s":
            if image is not None:
                save_title = "Save the image as..."
                file_type = "*.jpg"
                image_path = easygui.filesavebox(title=save_title, default=file_type)
                if image_path is not None:
                    cv2.imwrite(image_path, image)
        # if keyboard.is_pressed("q"):  # returns True if "q" is pressed
        #     camera.end();
        #     print("You pressed q")
        #     break

        # if keyboard.is_pressed("p"):  # returns True if "p" is pressed
        #     image = camera.take_photo();

        # if keyboard.is_pressed("s"):  # returns True if "p" is pressed
        #     if image is not None:
        #         save_title = "Save the image as..."
        #         file_type = "*.jpg"
        #         image_path = easygui.filesavebox(title=save_title, default=file_type)
        #         if image_path is not None:
        #             cv2.imwrite(image_path, image)


if __name__ == "__main__":
    main()