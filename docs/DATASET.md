# HEY ISRO — Dataset Specification & Preprocessing

## Overview

The custom **HEY ISRO** dataset was gathered specifically for training the ultra-low-power edge wake-word detector for Smart India Hackathon 2026.

## Audio Preprocessing & Framing

- **Sample Rate**: 16,000 Hz (16 kHz)
- **Bit Depth**: 16-bit PCM
- **Channels**: Single channel (Mono)
- **Window Size**: 1.0 second (16,000 samples)
- **Hop Length**: 0.25 seconds (for multi-second recordings framing)

## Group-Wise Split Methodology

To prevent **data leakage**, training windows extracted from the same original recording group are strictly kept together in the same split (Train, Validation, or Test). Windows from the same recording group are **never** randomly split across training and testing sets.

### Dataset Split Breakdown

| Split | Positive Groups | Negative Groups | Positive Windows | Negative Windows | Total Windows |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Train** | 84 | 128 | 368 | 640 | **1008** |
| **Validation** | 10 | 16 | 42 | 80 | **122** |
| **Test** | 11 | 16 | 39 | 80 | **119** |
| **Total** | **105** | **160** | **449** | **800** | **1249** |

---

## Important Dataset Caveat

> [!WARNING]
> **Overlapping Window Limitation**: Certain 2-second positive recordings were sliced into 1-second training windows using a 0.25-second hop step. Because a typical spoken utterance of "HEY ISRO" spans approximately 0.6–0.9 seconds, not every sliced 1-second window contains the complete, unclipped wake word. Some windows may capture only the prefix ("HEY") or suffix ("ISRO"). This limitation is documented and taken into account during model evaluation.
