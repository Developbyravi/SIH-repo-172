# HEY ISRO — Dataset Documentation & Setup

This directory contains metadata, sample files, and instructions for managing the custom **HEY ISRO** wake-word dataset.

> [!IMPORTANT]
> **Data Privacy Notice**: Raw audio recordings from human contributors are excluded from version control (`.gitignore`) to protect user privacy. Instructions below explain how to organize raw audio files locally for model training.

## Dataset Specifications

- **Target Wake Word**: `"HEY ISRO"` (Positive Class: `1`)
- **Negative Class**: Ambient noise, background speech, non-trigger words (Negative Class: `0`)
- **Original Recordings**:
  - Positive Class: 105 original recordings
  - Negative Class: 160 original recordings
- **Windowing & Hop**:
  - Window Duration: 1.0 second (16,000 samples @ 16 kHz)
  - Hop Length (for >1 sec positive files): 0.25 seconds
- **Group-Wise Split**:
  To prevent data leakage, training windows derived from the same original recording are strictly assigned to the same dataset split (Train, Validation, or Test).

### Group-Wise Split Breakdown

| Class | Original Recording Groups | Train Split | Validation Split | Test Split |
| :--- | :--- | :--- | :--- | :--- |
| **Positive (`hey_isro`)** | 105 | 84 groups (368 windows) | 10 groups (42 windows) | 11 groups (39 windows) |
| **Negative (`unknown`)** | 160 | 128 groups (640 windows) | 16 groups (80 windows) | 16 groups (80 windows) |
| **Total** | 265 | 1008 windows | 122 windows | 119 windows |

## Dataset Caveat

> [!CAUTION]
> **Overlapping Window Limitation**: Some 2-second positive recordings are framed into 1-second windows using a 0.25-second hop. Because the spoken wake word duration is typically ~0.6–0.9 seconds, not every generated 1-second window is guaranteed to contain the complete, unclipped wake word equally clearly.

## Local Folder Setup

To run full preprocessing and feature extraction locally, place your raw WAV recordings in the following directory structure:

```
data/
├── raw/
│   ├── positive/
│   │   ├── hey_isro_001.wav
│   │   └── ...
│   └── negative/
│       ├── negative_0001.wav
│       └── ...
├── metadata/
│   ├── bad_recordings.csv    # List of excluded/corrupted files
│   └── dataset_report.csv   # Preprocessing report
└── sample/                  # Sample non-sensitive audio files
```
