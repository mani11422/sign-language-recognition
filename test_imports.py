import sys
import os

print(f"Python executable: {sys.executable}")
print(f"Python version: {sys.version}")

try:
    import tensorflow as tf
    print("TensorFlow loaded successfully! Version:", tf.__version__)
except Exception as e:
    print("TensorFlow import error:", type(e).__name__, e)

try:
    import cv2
    print("OpenCV loaded successfully! Version:", cv2.__version__)
except Exception as e:
    print("OpenCV import error:", type(e).__name__, e)

try:
    import PyQt5
    print("PyQt5 loaded successfully!")
except Exception as e:
    print("PyQt5 import error:", type(e).__name__, e)
