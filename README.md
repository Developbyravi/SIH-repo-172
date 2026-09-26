# HEY ISRO — Ultra-Low-Power TinyML Voice Activation

**Smart India Hackathon 2026**  
**Problem Statement SIH26172**: Low Latency and Efficient Voice Activator for Edge Devices  
**Team**: The Engineers  

[![Platform: ESP32-S3](https://img.shields.io/badge/Platform-ESP32--S3-blue.svg)](https://www.espressif.com/en/products/socs/esp32-s3)
[![TinyML](https://img.shields.io/badge/TinyML-Edge--AI-orange.svg)](https://www.tinyml.org/)
[![TensorFlow Lite Micro](https://img.shields.io/badge/Runtime-TFLite--Micro-green.svg)](https://www.tensorflow.org/lite/microcontrollers)
[![Python](https://img.shields.io/badge/Python-3.10-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## Project Status

### 🟡 Active Development

- **Hardware Audio Capture**: **VALIDATED** (INMP441 I2S capture at 16 kHz / 16-bit mono).
- **ESP-DSP 512-Point FFT**: **VALIDATED** (Numerical agreement with Python NumPy FFT verified).
- **TFLite Micro Runtime**: **VALIDATED** (Model loading and INT8 tensor allocation verified).
- **Python ML Pipeline**: **VALIDATED** (Preprocessing, feature extraction, INT8 quantization completed).
- **ESP32 MFCC Alignment**: **IN PROGRESS** (Power spectrum, Mel filterbank, log-dB, and DCT alignment under active investigation).
- **End-to-End WebSocket Streaming**: **IN PROGRESS / PLANNED**.

---

## Introduction & Hero Architecture

> **HEY ISRO** is an edge-first voice activation system that detects the custom wake word locally on an ESP32-S3 using an INT8 DS-CNN TinyML model. Audio is streamed to a remote ASR service only after the wake word is detected.

```
INMP441 → I2S → VAD → MFCC → INT8 DS-CNN → HEY ISRO → WebSocket → ASR
```

---

## Key Features

- **On-Device Custom Wake-Word Detection**: Local detection of `"HEY ISRO"` on low-power hardware.
- **ESP32-S3 TinyML Inference**: Optimized INT8 DS-CNN model execution using TensorFlow Lite Micro.
- **16 kHz I2S Audio Capture**: High-quality digital audio acquisition via INMP441 microphone.
- **Voice Activity Detection (VAD)**: Energy-based framing to avoid unnecessary processing.
- **MFCC / Log-Mel Feature Extraction**: 512-point FFT, 128 Mel filterbank, 20 MFCC coefficients.
- **Confidence Thresholding & Temporal Smoothing**: Multi-frame confidence filtering to reduce false activations.
- **Triggered Audio Streaming**: Post-trigger asynchronous WebSocket communication over Wi-Fi.
- **Python Vosk / Whisper ASR Integration**: Offline or remote automatic speech recognition.
- **Privacy-Aware Edge-First Architecture**: Ambient audio stays strictly on the device until triggered.
- **Open-Source Software Stack**: Standard Python, C++, and Arduino/ESP-IDF ecosystem.

---

## Hardware Overview & Pinout

### Component Summary

| Component | Purpose | Notes |
| :--- | :--- | :--- |
| **ESP32-S3** | Edge inference & signal processing | WROOM-1 N16R8 (16MB Flash, 8MB PSRAM) |
| **INMP441** | Digital MEMS Microphone | I2S interface, 16 kHz sampling |
| **MAX98357A** | Audio Amplifier | Class D I2S audio output (Optional) |
| **4 Ω Speaker** | Audio response | 3W audio speaker output (Optional) |
| **LED** | Status indicator | GPIO 2 status indicator |
| **USB-C** | Power & Serial Programming | Dual USB-C interface |
| **Wi-Fi** | Post-trigger communication | 2.4 GHz 802.11 b/g/n radio |

### GPIO Wiring Matrix

| INMP441 Pin | Signal | ESP32-S3 GPIO | Wiring Notes |
| :--- | :--- | :--- | :--- |
| **VDD** | Power | `3.3V` | Connect to 3.3V rail |
| **GND** | Ground | `GND` | Connect to common ground |
| **SCK** | Bit Clock (BCLK) | `GPIO 5` | I2S Serial Clock |
| **WS** | Word Select (LRC) | `GPIO 6` | I2S Frame Clock |
| **SD** | Serial Data (DIN) | `GPIO 4` | I2S Data Input |
| **L/R** | Channel Select | `GND` | **Configured for LEFT I2S Channel** |

---

## Software Architecture

```mermaid
flowchart TD
    subgraph LocalEdge ["ESP32-S3 Local Edge Processing"]
        A["INMP441 I2S Microphone"] -->|16 kHz / 16-bit PCM| B["I2S Audio Buffer"]
        B --> C["Pre-processing & Framing"]
        C --> D["VAD Filtering"]
        D --> E["512-Point ESP-DSP FFT"]
        E --> F["128 Mel Filterbank"]
        F --> G["20 MFCC Feature Extraction"]
        G --> H["INT8 DS-CNN Model Inference"]
        H --> I{"Confidence & Temporal Smoothing"}
    end

    subgraph NetworkServer ["Post-Trigger Remote Server"]
        I -->|Wake Word Detected| J["WebSocket Connection"]
        J --> K["Stream Audio Chunks (100 ms)"]
        K --> L["Vosk / Whisper ASR Engine"]
        L --> M["Speech-to-Text Command Output"]
    end
```

### Stage Details

1. **Audio Capture**: Captures 16 kHz mono 16-bit audio via INMP441 digital microphone.
2. **Pre-processing**: Frames audio into 1-second (16,000-sample) windows; removes DC offset and scales peak to 0.8.
3. **VAD**: Filters out silent frames to conserve processing energy.
4. **Feature Extraction**: Computes 512-point FFT, 128 Mel energies, log-dB conversion, and DCT-II transform (output tensor: `101 × 20`).
5. **TinyML Inference**: Executes INT8 quantized DS-CNN model using TensorFlow Lite Micro.
6. **Confidence Filtering & Smoothing**: Averages probabilities across sliding frames to prevent transient false triggers.
7. **Wake Detection**: Confirms "HEY ISRO" activation when threshold is met.
8. **WebSocket Streaming**: Transmits audio chunks over Wi-Fi **only** post-activation.
9. **ASR**: Remote server converts streamed voice to actionable text commands.

---

## Quick Start

### 1. Clone Repository

```powershell
git clone https://github.com/Developbyravi/SIH-repo-172.git
cd HEY-ISRO
```

### 2. Python Environment Setup

#### Windows PowerShell:
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r training/requirements.txt
```

#### Linux / macOS:
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r training/requirements.txt
```

---

## Machine Learning Pipeline

1. **Dataset Preparation & Split**:
   ```powershell
   python training/preprocess.py
   ```
2. **Extract 512-Point MFCC Features**:
   ```powershell
   python training/extract_features.py
   ```
3. **Train DS-CNN Wake-Word Model**:
   ```powershell
   python training/train.py
   ```
4. **Quantize Model to INT8**:
   ```powershell
   python training/quantize.py
   ```
5. **Evaluate INT8 Model**:
   ```powershell
   python training/evaluate.py
   ```
6. **Export C++ Header for ESP32**:
   ```powershell
   python training/export_tflite.py firmware/model/hey_isro_int8.tflite firmware/model/hey_isro_int8_model.h
   ```

---

## ESP32-S3 Firmware Setup

1. Install **Arduino IDE 2.3.10** and the **ESP32 Arduino Board Package** (`3.3.11`).
2. Select Board: **ESP32S3 Dev Module**.
3. Set PSRAM to **OPI PSRAM**.
4. Open `firmware/src/HeyISRO_ESP32.ino`.
5. Compile and flash to ESP32-S3 over USB-C.
6. Open **Serial Monitor** at **115200 baud** to view audio capture logs.

---

## ASR WebSocket Server Setup

1. Install server requirements:
   ```powershell
   pip install -r server/requirements.txt
   ```
2. Copy environment configuration:
   ```powershell
   cp .env.example .env
   ```
3. Launch server:
   ```powershell
   python server/websocket_server.py
   ```

---

## Configuration System

- **Python & Server**: Copy `.env.example` to `.env` to configure `SERVER_HOST`, `SERVER_PORT`, and `WIFI_SSID`.
- **Firmware**: Copy `firmware/config/config.h.example` to `firmware/config/config.h` for custom pinouts and network settings.

> [!SECURITY]
> **No hardcoded credentials**: Never commit actual Wi-Fi passwords, API keys, or private audio datasets to Git.

---

## Project Roadmap

- [x] ESP32-S3 hardware setup & PSRAM allocation
- [x] INMP441 I2S digital microphone audio capture
- [x] 16 kHz mono audio preprocessing pipeline
- [x] 512-point ESP-DSP FFT validation (Python ↔ ESP32 matching)
- [x] Python dataset preprocessing & group-wise split
- [x] INT8 DS-CNN TinyML model training & quantization
- [x] TensorFlow Lite Micro runtime integration on ESP32-S3
- [ ] ESP32 MFCC feature alignment (Downstream of FFT)
- [ ] Complete on-device wake-word inference loop
- [ ] Post-trigger WebSocket streaming state machine
- [ ] Live ASR server integration
- [ ] Full system benchmark & field testing

---

## Performance Targets vs Status

| Metric | Design Target Goal | Current Verified Status |
| :--- | :--- | :--- |
| **RAM Usage** | `< 256 KB` | Not fully measured |
| **Idle CPU Load** | `< 10%` | Not fully measured |
| **False Activations** | `< 1 / hour` | Not fully measured |
| **Wake → ASR Latency** | `< 200 ms` | Not fully measured |

---

## Research References

The project builds upon established keyword spotting literature:
- [Hello Edge: Keyword Spotting on Microcontrollers](https://arxiv.org/abs/1711.07128)
- [End-to-End Efficiency in Keyword Spotting](https://arxiv.org/abs/2509.07051)
- [Sub-mW Keyword Spotting on an MCU](https://ieeexplore.ieee.org/document/9707596/)
- [Low-Resource Low-Footprint Wake-Word Detection](https://www.isca-archive.org/interspeech_2022/ghosh22_interspeech.html)
- [Howl: A Deployed Open-Source Wake Word Detection System](https://aclanthology.org/2020.nlposs-1.9/)

For full research documentation, see [docs/RESEARCH.md](docs/RESEARCH.md).

---

## Project Resources

- ▶ **Demo Video**: `YOUR_YOUTUBE_UNLISTED_URL`
- 🔗 **GitHub Repository**: [This Repository](https://github.com/Developbyravi/SIH-repo-172.git)
- ⚙ **Prototype Documentation**: [docs/DEMO.md](docs/DEMO.md)
- 📄 **Project Architecture**: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- 📄 **Known Issues & Alignment Status**: [docs/KNOWN_ISSUES.md](docs/KNOWN_ISSUES.md)

---

## License

This project is licensed under the [MIT License](LICENSE).
