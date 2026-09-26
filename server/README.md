# HEY ISRO — Post-Trigger ASR WebSocket Server

> [!NOTE]
> **Status: PLANNED / UNDER DEVELOPMENT**  
> The ASR server architecture and WebSocket communication protocols are defined and prototyped. Full end-to-end integration with the ESP32-S3 firmware post-trigger state machine is currently under development.

## Overview

The post-trigger ASR server operates as follows:
1. The ESP32-S3 performs local, low-power wake-word detection using the INT8 DS-CNN model.
2. Ambient audio remains local on the device and is **never** streamed over the network prior to detection.
3. Upon detecting "HEY ISRO", the ESP32-S3 establishes a WebSocket connection to this server (`ws://<SERVER_HOST>:<SERVER_PORT>/ws/audio`).
4. The ESP32 streams raw 16 kHz 16-bit PCM audio in 100 ms chunks over WebSocket.
5. The server passes the audio stream to an offline ASR engine (Vosk / Whisper) to decode the user's spoken command.

## Running the Server

1. **Install Dependencies**:
   ```powershell
   pip install -r server/requirements.txt
   ```

2. **Configure Environment Variables**:
   Copy `.env.example` to `.env` and set `SERVER_HOST` and `SERVER_PORT`.

3. **Start Server**:
   ```powershell
   python server/websocket_server.py
   ```
