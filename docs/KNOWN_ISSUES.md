# HEY ISRO — Known Issues & Active Investigations

This document provides an honest, transparent technical account of open issues currently being investigated in the **HEY ISRO** codebase.

---

## 1. Python vs ESP32 MFCC Alignment

### Issue Description
There is currently a numerical difference between the Python reference MFCC feature pipeline (computed using `librosa.feature.mfcc`) and the C++ MFCC feature extraction pipeline running on the ESP32-S3 microcontroller.

### Validation Status Breakdown

- **512-Point Real FFT**: **VALIDATED**  
  The 512-point ESP-DSP assembly real FFT on the ESP32-S3 has been independently compared against Python NumPy `np.fft.rfft(windowed, n=512)`. Numerical agreement between ESP-DSP FFT and NumPy FFT matches to floating-point precision across real, imaginary, magnitude, and power spectrum bins. **The FFT implementation itself is verified and NOT broken.**

- **Python Reference Features**: **VALIDATED**  
  Python reference feature outputs (`hey_isro_103_mfcc_raw.npy`, `hey_isro_103_mfcc_normalized.npy`, and `hey_isro_103_mfcc_frame0.csv`) exist in the workspace and serve as the baseline ground truth.

- **Downstream Feature Extraction Pipeline**: **IN PROGRESS / UNDER INVESTIGATION**  
  The remaining numerical discrepancy occurs downstream of the FFT module. The investigation focuses on identifying differences in the following sub-components:
  1. **Power Spectrum Calculation**: Squaring magnitude vs scaling factors.
  2. **Mel Filterbank Matrix Multiplication**: Alignment of triangular bin endpoints, Slaney normalization scaling factors, and matrix layout.
  3. **Log-dB Conversion**: Natural log (`logf`) vs base-10 log (`log10f`), top-dB floor clipping (`ref=1.0`, `top_db=80`), and small epsilon floor values (`1e-10`).
  4. **Orthonormal DCT-II Matrix**: Scaling factor normalization ($ \sqrt{1/N} $ vs $ \sqrt{2/N} $).
  5. **Framing & Centering Alignment**: Zero-padding convention (librosa `center=True` vs un-centered framing).
  6. **Z-Score Normalization**: Order of transposition and application of per-coefficient mean and standard deviation.

### Impact on End-to-End System
Because the INT8 DS-CNN neural network model was trained on librosa-generated MFCC features, deploying the model for live on-device inference depends on achieving exact numerical alignment between the ESP32 C++ MFCC pipeline and the Python reference pipeline.

---

## 2. Real-Time Benchmark Measurements

### Status: IN PROGRESS / PLANNED
On-device latency, active RAM usage, idle CPU consumption, and false positive activation rates are currently marked as **design targets** and have not yet been fully benchmarked under live continuous physical operation.
