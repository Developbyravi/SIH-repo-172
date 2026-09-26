# HEY ISRO — Embedded Firmware (ESP32-S3)

This directory contains the C++/Arduino firmware implementation for the **HEY ISRO** wake-word voice activator on the ESP32-S3 microcontroller.

## Hardware Setup & Wiring

| Hardware Component | Pin / Signal | ESP32-S3 Pin | Notes |
| :--- | :--- | :--- | :--- |
| **INMP441 Microphone** | VDD | 3.3V | Power supply |
| | GND | GND | Ground |
| | SCK (BCLK) | GPIO 5 | I2S Bit Clock |
| | WS (LRC) | GPIO 6 | I2S Word Select |
| | SD (DIN) | GPIO 4 | I2S Serial Data |
| | L/R | GND | **Configured for LEFT I2S Channel** |

## Directory Structure

```
firmware/
├── src/
│   ├── HeyISRO_ESP32.ino      # Main validated INMP441 audio capture sketch
│   ├── MFCC_EXACT_TEST.ino    # 400-point exact DFT validation test sketch
│   └── mfcc_comparison.ino    # ESP32 vs Python MFCC comparison sketch
├── include/
│   └── generated/             # Generated feature headers from Python librosa pipeline
│       ├── mel_filters_512.h  # 128 x 257 Mel filterbank weights
│       ├── hann_window_512.h  # 512-point periodic Hann window
│       ├── dct_matrix_512.h   # 20 x 128 orthonormal DCT-II matrix
│       └── test_audio_512.h   # 1-second reference test audio array
├── model/
│   ├── hey_isro_int8.tflite   # Quantized INT8 TFLite model file
│   ├── hey_isro_int8_model.h  # C++ byte array header for TFLite Micro
│   └── README.md              # Model execution & tensor arena documentation
└── config/
    └── config.h.example       # Example pinout and Wi-Fi configuration header
```

## Validation & Current Development Status

- **INMP441 I2S Audio Capture**: **VALIDATED** (16 kHz, 16-bit mono audio capture on Left channel verified).
- **ESP-DSP 512-Point FFT**: **VALIDATED** (ESP-DSP assembly FFT outputs match Python NumPy FFT to floating-point precision).
- **TensorFlow Lite Micro Runtime**: **VALIDATED** (Runtime instantiates and executes INT8 model inference).
- **Python ↔ ESP32 MFCC Alignment**: **IN PROGRESS** (Power spectrum, mel filterbank, log-dB, and DCT alignment downstream of FFT are currently being aligned).
- **Triggered Audio Streaming**: **IN PROGRESS / PLANNED**.
