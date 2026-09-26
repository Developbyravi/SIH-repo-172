# HEY ISRO — Prototype Demonstration Guide

This document outlines the expected demonstration flow for the **HEY ISRO** TinyML voice activator.

> [!NOTE]
> **Implementation Note**: Hardware audio capture, ESP-DSP FFT processing, and INT8 TFLite Micro inference are **validated**. Full end-to-end WebSocket audio streaming and live ASR response decoding are currently **under development**. Steps below explicitly indicate their current implementation status.

---

## Prototype Demonstration Video

The official prototype demonstration video will be added here.

**Demo Video**: `YOUR_YOUTUBE_UNLISTED_URL`

---

## Step-by-Step Demonstration Sequence

1. **Power ESP32-S3 Board** (`VALIDATED`):  
   Connect the ESP32-S3 WROOM-1 N16R8 module via USB-C to power on the system.

2. **Connect Hardware Microphone** (`VALIDATED`):  
   Ensure INMP441 I2S digital microphone is connected to GPIO 5 (SCK), GPIO 6 (WS), GPIO 4 (SD), and GND (Left Channel).

3. **Start ASR & WebSocket Server** (`UNDER DEVELOPMENT`):  
   Launch the Python WebSocket ASR server on local network:
   ```powershell
   python server/websocket_server.py
   ```

4. **Device Enters Listening Mode** (`VALIDATED`):  
   ESP32-S3 boots, initializes I2S audio capture, allocates PSRAM buffers, and enters local low-power listening state.

5. **Speak Normal Ambient / Background Audio** (`VALIDATED`):  
   Speak background words (e.g. "Hello", "Testing", "Rocket", "Space").  
   - **Observed Behavior**: The local model does not trigger. Audio remains strictly local on the device; no network transmission occurs.

6. **Speak Wake Word: "HEY ISRO"** (`UNDER DEVELOPMENT / IN ALIGNMENT`):  
   Clearly utter the wake word **"HEY ISRO"**.  
   - **Expected Behavior**: Local INT8 DS-CNN model detects wake word and triggers state transition.

7. **Triggered Audio Streaming & ASR Conversion** (`UNDER DEVELOPMENT`):  
   ESP32 connects to WebSocket server and streams 100 ms audio frames. The server decodes speech to text using Vosk/Whisper and prints recognized command.
