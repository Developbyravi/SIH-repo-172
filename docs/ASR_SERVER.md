# HEY ISRO — Post-Trigger ASR Server Specification

## Overview

The post-trigger ASR (Automatic Speech Recognition) server processes spoken user commands **only after** the edge device detects the "HEY ISRO" wake word.

## Communication Protocol

1. **Idle State**: ESP32-S3 listens locally without network transmission.
2. **Wake Word Trigger**: Local INT8 DS-CNN model confirms "HEY ISRO" activation with confidence smoothing.
3. **Connection Phase**: ESP32-S3 connects to `ws://<SERVER_HOST>:<SERVER_PORT>/ws/audio`.
4. **Streaming Phase**: ESP32 streams raw 16 kHz, 16-bit PCM audio chunks (100 ms buffers) via WebSocket binary messages.
5. **ASR Decoding**: The server feeds incoming audio frames into an offline Vosk / Whisper ASR engine.
6. **Response Phase**: Upon receiving text recognition results, the server responds over WebSocket and closes the session.

```
ESP32-S3 (Edge)                     WebSocket ASR Server
   │                                        │
   │ ─── 1. Wake Word Detected ("HEY ISRO") ───► │
   │ ─── 2. Connect (ws://HOST:PORT) ──────► │
   │ ─── 3. Stream PCM Chunk (100 ms) ────► │ (Vosk/Whisper decoding)
   │ ─── 4. Stream PCM Chunk (100 ms) ────► │
   │ ─── 5. Send "END_STREAM" ───────────► │
   │ ◄── 6. Send Recognized Text ────────── │
```

## Status & Roadmap

- **Protocol Specification**: **VALIDATED / SPECIFIED**.
- **Python ASR Server Stub**: **IN PROGRESS** (`server/websocket_server.py`).
- **ESP32 Wi-Fi WebSocket Integration**: **IN PROGRESS / PLANNED**.
