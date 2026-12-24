# Real-Time Vehicle License Plate Detection & SMS Notification

An educational computer vision prototype that combines real-time object detection, optical character recognition (OCR), local data storage and optional SMS notifications.

## Features

- Webcam-based license plate detection with TensorFlow Lite and OpenCV.
- OCR using Tesseract and filtering of recognition results.
- SQLite database for a local demonstration.
- Optional Infobip SMS integration, disabled by default.

## Project files

| File | Purpose |
| --- | --- |
| `LicenseDetector.py` | License plate detection script |
| `plaque.py` | Detection and OCR |
| `plaque+ocr+sms.py` | Integrated OCR, database and notification demo |
| `sms.py` | Optional SMS transport and standalone demo |
| `detect.tflite` | Trained detection model |
| `TensorFlowLite2_Object_Detction_Model.ipynb` | Model training notebook |

## Running the demo

Install Python, TensorFlow, OpenCV, NumPy, Pillow and pytesseract, as well as the Tesseract OCR executable. The OCR scripts currently contain a Windows-specific Tesseract path; adjust it for your system if needed. From the repository root, run:

```sh
python plaque.py
```

The integrated demo is available with:

```sh
python "plaque+ocr+sms.py"
```

The model and label file need to be in the working directory. A local SQLite database is created automatically and is not tracked by Git.

## Configuration and privacy

The SMS feature is opt-in. With `SMS_ENABLED=0` (the default), no SMS is sent. To test notifications in a controlled environment, set the environment variables listed in `.env.example` in your local shell or run configuration. Do not commit credentials or actual vehicle/recipient records. Use synthetic plates and a consenting test recipient only. An example environment file is provided for reference; Python does not automatically load it.

This is an educational prototype, not a production traffic enforcement system. It does not determine whether a traffic violation occurred or issue fines.
