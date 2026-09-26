# Embedded Firmware Unit Tests

This directory contains instructions for compiling and flashing validation unit tests on the ESP32-S3 hardware.

## Test Sketches

- `firmware/src/MFCC_EXACT_TEST.ino`: Hardware test sketch that allocates arrays in PSRAM, runs an exact 400-point DFT and Mel filterbank on sample audio, and prints raw MFCC values for comparison against Python librosa.
- `firmware/src/mfcc_comparison.ino`: Hardware test sketch running frame-by-frame MFCC computation and printing max/avg numerical differences against python reference constants.

## Execution via Arduino IDE

1. Open Arduino IDE 2.3.10.
2. Select Board: `ESP32S3 Dev Module`.
3. Enable `PSRAM: OPI PSRAM`.
4. Upload sketch to ESP32-S3 and open Serial Monitor at **115200 baud**.
