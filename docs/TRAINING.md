# HEY ISRO — Model Training & Quantization Guide

## Model Architecture: INT8 DS-CNN

The wake-word detector utilizes a **Depthwise Separable Convolutional Neural Network (DS-CNN)** architecture designed specifically for embedded keyword spotting on microcontrollers.

```
Input Tensor: (101, 20, 1) [Time Frames × MFCC Coefficients × Channels]
    │
    ▼
Conv2D (3×3, 16 filters, padding='same', use_bias=False) + BN + ReLU
    │
    ▼
DepthwiseConv2D (3×3, padding='same') + BN + ReLU
Conv2D (1×1, 24 filters) + BN + ReLU + MaxPooling2D (2×2)
    │
    ▼
DepthwiseConv2D (3×3, padding='same') + BN + ReLU
Conv2D (1×1, 32 filters) + BN + ReLU + MaxPooling2D (2×2)
    │
    ▼
GlobalAveragePooling2D
    │
    ▼
Dense (24, activation='relu') + Dropout (0.25)
    │
    ▼
Dense (1, activation='sigmoid')  --> Wake-Word Probability
```

## Feature Pipeline & Input Dimensions

- **Sample Rate**: 16,000 Hz
- **FFT Size**: 512
- **Hop Length**: 160 samples (10 ms)
- **Mel Filterbank**: 128 Mel filters (0 Hz – 8,000 Hz)
- **MFCC Coefficients**: 20 coefficients per frame
- **Frames per 1-sec Audio**: 101 frames
- **Feature Tensor Shape**: `101 × 20` (Time-major representation)
- **Normalization**: Per-coefficient Z-score normalization computed using training set mean (`mfcc_mean.npy`) and standard deviation (`mfcc_std.npy`).

## Training Parameters

- **Loss Function**: Binary Crossentropy
- **Optimizer**: Adam (learning rate = 0.001)
- **Class Weights**: Applied to compensate for positive/negative class imbalance (`class_weight = {0: 1.0, 1: negative / positive}`)
- **Callbacks**: Early stopping (patience=8), ReduceLROnPlateau (factor=0.5, patience=4), ModelCheckpoint (`hey_isro_best.keras`)

## Full INT8 Quantization

The trained floating-point Keras model is quantized to full INT8 using `TFLiteConverter`:
- `converter.optimizations = [tf.lite.Optimize.DEFAULT]`
- `converter.target_spec.supported_ops = [tf.lite.OpsSet.TFLITE_BUILTINS_INT8]`
- `converter.inference_input_type = tf.int8`
- `converter.inference_output_type = tf.int8`
- **Representative Dataset**: 100 normalized training samples used for dynamic range calibration.
