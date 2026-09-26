# HEY ISRO — System Architecture

## Architecture Overview

**HEY ISRO** is an edge-first, ultra-low-power voice activation and keyword spotting system. It is designed to run on resource-constrained microcontrollers (ESP32-S3) to detect the custom wake-word **"HEY ISRO"** locally without sending un-triggered audio to the cloud or external servers.

```mermaid
flowchart TD
    subgraph EdgeDevice ["ESP32-S3 Microcontroller (Local Processing)"]
        MIC["INMP441 I2S Microphone"] -->|16 kHz / 16-bit Mono| CAP["I2S Audio Capture"]
        CAP --> PRE["Audio Preprocessing (Framing & Peak Normalization)"]
        PRE --> FFT["512-Point ESP-DSP Real FFT"]
        FFT --> MEL["128 Mel Filterbank Energy"]
        MEL --> DCT["Orthonormal DCT-II (20 MFCCs)"]
        DCT --> INT8["TFLite Micro INT8 DS-CNN Model Inference"]
        INT8 --> CONF{"Confidence Thresholding & Temporal Smoothing"}
        CONF -->|No Trigger| DISCARD["Discard Audio Frame (Privacy Preserved)"]
    end

    subgraph ServerSide ["Remote ASR Processing (Post-Trigger Only)"]
        CONF -->|HEY ISRO Detected| WS_CONN["Initiate WebSocket Connection"]
        WS_CONN --> WS_STREAM["Stream Audio Chunks (100 ms) over Wi-Fi"]
        WS_STREAM --> ASR["Offline Vosk / Whisper ASR Engine"]
        ASR --> RESP["Recognized Command / Response"]
    end
```

## Architectural Principles

1. **Edge-First Processing**: Keyword spotting happens entirely on the ESP32-S3 edge device.
2. **Privacy-Preserving Architecture**: Non-trigger ambient audio never leaves the microcontroller. Audio streaming starts **only after** positive wake-word detection.
3. **Low Memory Footprint**: Uses INT8 quantization and ESP-DSP optimized 512-point FFT assembly routines to operate within strict embedded RAM limits.
4. **Triggered Streaming**: Post-trigger streaming uses asynchronous WebSockets to deliver low-latency audio chunks to a local or remote ASR server.

## Pipeline Processing Stages

1. **Audio Capture**: INMP441 digital microphone captures audio via I2S peripheral at 16,000 Hz, 16-bit PCM, single channel (Left I2S channel).
2. **Preprocessing**: Audio is framed into 1-second (16,000-sample) windows. DC offset is removed and peak amplitude is normalized to 0.8.
3. **Feature Extraction**: 
   - 512-point Real FFT computed using ESP-DSP library.
   - 128 Mel filterbank triangular filters applied to power spectrum.
   - Log-dB compression and Orthonormal DCT-II transform applied to extract 20 MFCC coefficients across 101 time frames (tensor shape `101 × 20`).
4. **Model Inference**: TFLite Micro runtime executes INT8 quantized Depthwise Separable CNN (DS-CNN) inference.
5. **Detection & Streaming State Machine**:
   - `LISTENING`: Continuous local audio capture and feature extraction.
   - `WAKE_DETECTED`: "HEY ISRO" probability exceeds threshold (e.g. `0.85`) across consecutive frames.
   - `STREAMING`: Establish WebSocket connection to remote server and transmit 100 ms audio buffers.
