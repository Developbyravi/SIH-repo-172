# HEY ISRO — Model Documentation & Deployment

This directory contains the quantized INT8 TinyML wake-word model deployed to the ESP32-S3 microcontroller.

## Model Summary

- **Architecture**: INT8 Depthwise Separable Convolutional Neural Network (DS-CNN).
- **Input Tensor Shape**: `(1, 101, 20, 1)` representing 101 time frames × 20 MFCC coefficients × 1 channel.
- **Output Classes**:
  - Class `0`: `Unknown / Negative`
  - Class `1`: `Hey ISRO / Positive`
- **Output Activation**: Sigmoid (Wake-word probability between `0.0` and `1.0`).
- **Quantization Type**: Full INT8 Quantization (`tf.int8` input and output).
- **Quantization Parameters**:
  - Input Scale: `0.05267` (measured from calibration)
  - Input Zero-Point: `-128`
  - Output Scale: `0.003906`
  - Output Zero-Point: `-128`

## Files

- `hey_isro_int8.tflite`: INT8 TFLite binary model file (~24 KB).
- `hey_isro_int8_model.h`: C++ byte array header representation (`hey_isro_int8_model`) ready for `tflite::GetModel()`.

## Memory & Performance Metrics

| Metric | Target / Benchmark | Status |
| :--- | :--- | :--- |
| **Model Size** | ~24.5 KB | **VERIFIED** |
| **Tensor Arena Size** | ~120 KB | **ESTIMATED** (Not fully measured at runtime) |
| **Inference Time** | < 100 ms | **IN PROGRESS** |
| **RAM Usage** | < 256 KB | **TARGET** (Not fully measured) |
| **Idle CPU** | < 10% | **TARGET** (Not fully measured) |
