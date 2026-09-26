# HEY ISRO — Training & Feature Extraction Pipeline

This directory contains the Python machine learning pipeline for dataset preprocessing, 512-point MFCC feature extraction, DS-CNN model training, INT8 quantization, and TFLite model evaluation.

## Pipeline Overview

```
Raw Audio Recordings (16 kHz WAV)
    │
    ▼
1. Preprocessing (`preprocess.py`)
   ├── DC offset removal
   ├── Peak normalization (0.8 max amplitude)
   ├── Framing into 1-second windows (16,000 samples)
   └── Group-wise dataset split (Train / Validation / Test)
    │
    ▼
2. Feature Extraction (`extract_features.py`)
   ├── 512-point FFT (Hop length: 160 samples)
   ├── 128 Mel filterbank filters
   ├── 20 MFCC coefficients (Feature shape: 101 × 20)
   └── Per-coefficient normalization (Train set mean & std)
    │
    ▼
3. DS-CNN Model Training (`train.py`)
   ├── Depthwise Separable Convolutional Neural Network
   ├── Binary Crossentropy loss with class weighting
   └── Model checkpointing (`hey_isro_best.keras`)
    │
    ▼
4. INT8 Quantization (`quantize.py`)
   ├── TensorFlow Lite Converter with representative dataset calibration
   └── Export full INT8 model (`hey_isro_int8.tflite`)
    │
    ▼
5. Evaluation (`evaluate.py`)
   └── Compute test accuracy, precision, recall, confusion matrix
```

## Running the Pipeline

1. **Install Dependencies**:
   ```powershell
   pip install -r training/requirements.txt
   ```

2. **Feature Extraction**:
   ```powershell
   python training/extract_features.py
   ```

3. **Train Model**:
   ```powershell
   python training/train.py
   ```

4. **Quantize to INT8**:
   ```powershell
   python training/quantize.py
   ```

5. **Evaluate INT8 Model**:
   ```powershell
   python training/evaluate.py
   ```

6. **Export C++ Byte Array Header**:
   ```powershell
   python training/export_tflite.py firmware/model/hey_isro_int8.tflite firmware/model/hey_isro_int8_model.h
   ```
