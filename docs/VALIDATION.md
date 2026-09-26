# HEY ISRO — System Validation Status

This document provides a strict, empirical breakdown of what components of the **HEY ISRO** project are verified and validated, what components are actively in progress, and what metrics represent design targets.

---

## 🟢 1. Validated Components

The following technical components have been built, executed, and empirically verified during development:

1. **ESP32-S3 Hardware Platform Setup**: Dual-core Xtensa LX7 @ 240 MHz with 16 MB Flash and 8 MB PSRAM initialized and running.
2. **INMP441 Digital Microphone Audio Capture**: I2S peripheral configured and capturing audio at 16,000 Hz / 16-bit PCM.
3. **Left I2S Channel Configuration**: Microphone hardwired and configured for Left channel audio stream (`L/R -> GND`).
4. **WAV Audio Recording Integrity**: Verified clean 16 kHz mono 16-bit WAV buffer capture.
5. **ESP-DSP Library Integration**: ESP-DSP assembly DSP library available and running in Arduino ESP32 environment.
6. **512-Point ESP-DSP Real FFT**: 512-point real FFT executed on ESP32-S3 hardware.
7. **Python vs ESP-DSP FFT Numerical Agreement**: Output of ESP-DSP 512-point FFT compared against Python NumPy `np.fft.rfft` and confirmed matching to floating-point precision.
8. **TensorFlow Lite Micro Runtime Integration**: TFLite Micro runtime loaded, compiled, and allocating tensors on ESP32-S3.
9. **INT8 Model Allocation & Execution**: INT8 DS-CNN model byte array loaded into memory and executing test inferences.
10. **Python Dataset Preprocessing Pipeline**: Automated framing, DC offset removal, peak normalization, and group-wise splitting completed.
11. **Python Feature Extraction Pipeline**: Librosa-based 512 FFT, 128 Mel filter, 20 MFCC coefficient extraction pipeline verified (`X_train`, `X_val`, `X_test`).

---

## 🟡 2. In Progress Components

The following components exist in code or prototype form but are actively undergoing development, alignment, or integration:

1. **Python ↔ ESP32 MFCC Alignment**: Aligning downstream power spectrum, Mel filterbank, log-dB, and DCT calculations between Python librosa and ESP32 C++.
2. **Complete ESP32 On-Device Feature Pipeline**: Full real-time audio frame sliding window feature extraction on hardware.
3. **End-to-End On-Device Wake-Word Detection**: Live continuous physical wake-word detection with confidence thresholding and temporal smoothing.
4. **Wake-Word Trigger → WebSocket Streaming State Machine**: Hardware state transition from listening to Wi-Fi audio streaming upon wake-word detection.
5. **End-to-End ASR Integration**: Full live pipeline from ESP32 wake-word activation to remote ASR text transcript response.

---

## 🎯 3. Design Targets (Not Yet Verified Results)

The following parameters represent **target design goals** for the final production system. They are **NOT** claimed measurements:

| System Metric | Design Target Goal | Current Status |
| :--- | :--- | :--- |
| **RAM Usage** | `< 256 KB` | **Design Target** (Not fully measured) |
| **Idle CPU Load** | `< 10%` | **Design Target** (Not fully measured) |
| **False Positive Activations** | `< 1 / hour` | **Design Target** (Not fully measured) |
| **Wake → ASR Latency** | `< 200 ms` | **Design Target** (Not fully measured) |
