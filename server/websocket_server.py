"""
HEY ISRO — Asynchronous WebSocket Audio Server

STATUS: PLANNED / UNDER DEVELOPMENT
This server is designed to listen for incoming WebSocket connections from the ESP32-S3
following a local "HEY ISRO" wake-word detection event.

Server configuration parameters are loaded from environment variables (.env).
"""

import os
import sys
import asyncio
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).resolve().parent.parent))

from server.asr.vosk_handler import VoskASRHandler

HOST = os.getenv("SERVER_HOST", "0.0.0.0")
PORT = int(os.getenv("SERVER_PORT", "8765"))

async def handle_client(websocket, path):
    print(f"[WebSocket] ESP32 client connected from {websocket.remote_address}")
    asr_handler = VoskASRHandler()
    asr_handler.initialize()

    bytes_received = 0

    try:
        async for message in websocket:
            if isinstance(message, bytes):
                bytes_received += len(message)
                transcript = asr_handler.process_chunk(message)
                if transcript:
                    print(f"[ASR Partial]: {transcript}")
            elif isinstance(message, str):
                if message == "END_STREAM":
                    final_text = asr_handler.get_final_result()
                    print(f"[ASR Final Transcript]: '{final_text}'")
                    await websocket.send(f"ACK: {final_text}")
                    break
    except Exception as e:
        print(f"[WebSocket] Error during audio stream: {e}")
    finally:
        print(f"[WebSocket] Connection closed. Total audio bytes received: {bytes_received}")

async def main():
    try:
        import websockets
        print(f"============================================================")
        print(f"HEY ISRO WebSocket ASR Server (PLANNED / UNDER DEVELOPMENT)")
        print(f"============================================================")
        print(f"Listening on ws://{HOST}:{PORT}")
        print("Press Ctrl+C to stop.\n")

        async with websockets.serve(handle_client, HOST, PORT):
            await asyncio.Future()  # Run forever
    except ImportError:
        print("ERROR: 'websockets' library is required to run the server.")
        print("Install using: pip install -r server/requirements.txt")

if __name__ == "__main__":
    asyncio.run(main())
