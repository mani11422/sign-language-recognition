# 🤟 Real-Time Sign Language Recognition & Sentence Formation System

An end-to-end computer vision and deep learning application for recognizing American Sign Language (ASL) hand gestures in real-time using a standard webcam, building sentences letter-by-letter, and converting recognized text into spoken audio using Text-to-Speech (TTS).

---

## 🌟 Key Features

- **Real-Time Webcam Recognition**: Live hand gesture detection using adaptive HSV skin segmentation.
- **Dual AI Recognition Engine**:
  - **Convolutional Neural Network (CNN)**: Trained Deep Neural Net (`ASLModel.h5`) with normalized feature extraction.
  - **High-Speed OpenCV Fallback Matcher**: Sub-millisecond template & feature matcher (`cv2.matchTemplate` & SIFT) that runs seamlessly across platforms even without C++ native neural net runtime libraries.
- **Sentence Building Mode**: Form full words and sentences interactively using sign gestures.
- **Text-to-Speech (TTS) Integration**: Read aloud recognized sentences with audio playback via `pyttsx3`.
- **Custom Gesture Trainer**: Capture and save personalized hand gestures directly from your webcam (`Shift + S`).
- **File Export**: Export recognized text directly into `.txt` documents.
- **Cross-Platform Compatibility**: Fully compatible with Windows, macOS, and Linux.

---

## 📋 Prerequisites

- **Python**: Version `3.8`, `3.9`, `3.10`, `3.11`, or `3.12` (Python 3.10 to 3.12 recommended).
- **Webcam**: Standard internal or external USB camera.

---

## 🚀 Quick Start (Windows)

If you are running on **Windows**, simply double-click [`run_app.bat`](file:///c:/Users/mani1/OneDrive/Desktop/Prashanth/Sign-Language-Recogination-main/run_app.bat) in the project directory, or run it from PowerShell/Command Prompt:

```powershell
.\run_app.bat
```

The script automatically detects your Python environment, sets working paths, and launches the application.

---

## 💻 Manual Setup Guide (Windows, macOS & Linux)

Follow these simple steps to set up and run the project on any computer:

### Step 1: Clone or Download the Project
```bash
git clone https://github.com/YourUsername/Sign-Language-Recognition.git
cd Sign-Language-Recognition
```

### Step 2: (Recommended) Create & Activate a Virtual Environment

- **On Windows**:
  ```powershell
  python -m venv venv
  .\venv\Scripts\activate
  ```
- **On macOS / Linux**:
  ```bash
  python3 -m venv venv
  source venv/bin/activate
  ```

### Step 3: Install Required Dependencies
Install all necessary libraries using `requirements.txt`:
```bash
pip install -r requirements.txt
```

*Alternatively, install packages manually:*
```bash
pip install PyQt5 opencv-python opencv-contrib-python tensorflow numpy scipy matplotlib pillow qimage2ndarray pyttsx3 keyboard
```

### Step 4: Launch the Dashboard Application
Navigate into the `project code` directory and execute `Dashboard.py`:

```bash
cd "project code"
python Dashboard.py
```

---

## 🛠️ Standalone Scripts & Stubs

You can also run individual modules directly:

1. **Single Gesture Recognition Stub**:
   ```bash
   cd "project code"
   python Recognise.py
   ```
2. **Sentence Formation Stub**:
   ```bash
   cd "project code"
   python recogniseAppend.py
   ```
3. **Dataset Image Capture Tool**:
   ```bash
   cd "project code"
   python Capture.py
   ```
4. **Train CNN Model**:
   ```bash
   cd "project code"
   python cnn_model.py
   ```

---

## 📂 Project Directory Structure

```text
Sign-Language-Recognition/
│
├── run_app.bat                   # Automated Windows launcher script
├── requirements.txt              # Cross-platform Python dependencies
├── README.md                     # Project documentation & setup guide
│
└── project code/                 # Main Source Code Folder
    ├── Dashboard.py              # Main PyQt5 GUI Application
    ├── Recognise.py              # Gesture recognition stub module
    ├── recogniseAppend.py        # Sentence formation stub module
    ├── Capture.py                # Tool to capture new dataset images
    ├── cnn_model.py              # CNN model training script
    ├── ASLModel.h5               # Trained Keras CNN model weights
    ├── winGuiAuto.py             # Windows GUI utility module
    ├── instructions.txt          # Original setup notes
    ├── Dataset/                  # Hand gesture dataset (train_set & test_set)
    ├── SampleGestures/           # Saved reference gesture templates
    ├── UI_Files/                 # PyQt5 .ui layout files
    └── icons/                    # GUI images and animations
```

---

## 🎯 How to Use the Application

1. **Scan Single Gesture**:
   - Click **Scan Gesture** on the dashboard.
   - Position your hand inside the **green square box**.
   - Adjust the **slider** below the camera box until your hand shape appears clearly in white in the `mask` window.
   - The recognized letter (e.g. `A`, `B`, `C`, `W`, etc.) will appear in **bright green text** in the right display box.

2. **Scan Sentence**:
   - Click **Scan Sentence** to form complete words.
   - Press key `c` to capture and append the current gesture to your sentence.
   - Press `Shift + S` to temporarily save the sentence for export.

3. **Create Custom Gesture**:
   - Click **Create Gesture** to train new gestures for your specific hand or lighting.
   - Enter a gesture name (e.g., `A`, `B`, `MySign`).
   - Position your hand and adjust the threshold slider.
   - Press **`Shift + S`** to save the custom gesture.

4. **Export File**:
   - Click **Export To File** to review formed text, hear audio TTS playback, and save text to a `.txt` file.

---

## ❓ Troubleshooting & FAQs

### 1. `ModuleNotFoundError: No module named 'PyQt5'`
Ensure you are using the correct Python interpreter where dependencies were installed:
```bash
python -m pip install PyQt5
```

### 2. `ImportError: Error importing _pywrap_tensorflow_internal`
This occurs on Windows if the native C++ runtime library is missing:
- Install `msvc-runtime`:
  ```bash
  pip install msvc-runtime
  ```
- Or download the official [Visual C++ Redistributable 2015–2022 x64](https://aka.ms/vs/17/release/vc_redist.x64.exe).
- *Note:* The application includes an automated OpenCV matcher fallback, so it will continue working smoothly even if native TensorFlow C++ DLL loading fails.

### 3. The `mask` preview window is completely black or white
- **If 100% white**: Slide the threshold trackbar to the **left** (value around 50–120) until your background turns black.
- **If 100% black**: Slide the threshold trackbar slightly to the **right** until your hand appears in white.

### 4. Webcam video feed is black or not opening
- Ensure no other application (Zoom, Microsoft Teams, Skype, or browser) is currently occupying your webcam.
- If using an external USB webcam, change `cv2.VideoCapture(0)` to `cv2.VideoCapture(1)` inside `Dashboard.py`.

---

## 📜 License & Acknowledgments

- Developed for academic and non-commercial educational purposes.
- Special thanks to guide **Mr. Muhammed Salman Shamsi** and open-source sign language recognition contributors.
