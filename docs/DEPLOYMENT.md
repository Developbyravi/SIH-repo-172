# HEY ISRO — ESP32-S3 Firmware Deployment Guide

## Prerequisites & Development Environment

- **Target Hardware**: ESP32-S3 WROOM-1 N16R8 Development Module
- **IDE**: Arduino IDE 2.3.10
- **ESP32 Arduino Core**: 3.3.11
- **ESP-IDF**: 5.5.5
- **Required Libraries**:
  - `ESP-DSP` (Espressif DSP Library for Xtensa LX7 assembly acceleration)
  - `TensorFlowLite_ESP32` / TFLite Micro runtime

## Board Configuration in Arduino IDE

1. Open Arduino IDE 2.3.10.
2. Go to **Tools -> Board -> ESP32 Arduino** and select **ESP32S3 Dev Module**.
3. Configure the following settings under **Tools**:
   - **Board**: `"ESP32S3 Dev Module"`
   - **Port**: Select your connected ESP32 COM port (e.g. `COM5`)
   - **Flash Mode**: `QIO 80MHz`
   - **Flash Size**: `16MB (128Mb)`
   - **PSRAM**: `OPI PSRAM` (Required for audio buffer allocations)
   - **Partition Scheme**: `16M Flash (3MB APP / 9.9MB FAT)`
   - **Core Debug Level**: `Verbose` (During development)

## Flashing Instructions

1. Connect the INMP441 microphone to GPIO 5, 6, 4 as specified in `docs/HARDWARE.md`.
2. Connect ESP32-S3 to your PC via USB-C.
3. Open `firmware/src/HeyISRO_ESP32.ino` in Arduino IDE.
4. Click **Verify** to compile the sketch.
5. Click **Upload** to flash the firmware onto the ESP32-S3.
6. Open **Serial Monitor** at **115200 baud** to view real-time I2S audio capture statistics.
