import numpy as np
import librosa
from scipy.signal import get_window

# ============================================================
# CONFIG
# ============================================================

import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DEFAULT_AUDIO = os.path.join(BASE_DIR, "data", "sample", "hey_isro_sample.wav")

SR = 16000
FFT_SIZE = 512

if os.path.exists(DEFAULT_AUDIO):
    audio, _ = librosa.load(DEFAULT_AUDIO, sr=SR, mono=True)
else:
    # Generate 1-second 16kHz synthetic sine wave for FFT comparison test
    t = np.linspace(0, 1.0, SR, endpoint=False, dtype=np.float32)
    audio = 0.5 * np.sin(2 * np.pi * 440 * t)

# Exactly the same 1-second audio
audio = audio[:SR]

if len(audio) < SR:
    audio = np.pad(
        audio,
        (0, SR - len(audio))
    )

# Same normalization
audio = audio.astype(np.float32)

audio = audio - np.mean(audio)

peak = np.max(np.abs(audio))

if peak > 0:
    audio = audio / peak * 0.8

# ============================================================
# LIBROSA FRAME 0
# ============================================================

# center=True:
#
# start = -256
#
# Therefore:
# 256 zeros + first 256 samples

frame = np.zeros(
    FFT_SIZE,
    dtype=np.float32
)

frame[256:] = audio[:256]

# Periodic Hann exactly like our ESP32 header
window = get_window(
    "hann",
    FFT_SIZE,
    fftbins=True
).astype(np.float32)

windowed = frame * window

# ============================================================
# NUMPY FFT
# ============================================================

fft = np.fft.rfft(
    windowed,
    n=FFT_SIZE
)

print("=" * 70)
print("PYTHON NUMPY 512-POINT FFT")
print("=" * 70)

print()
print("FFT length:", FFT_SIZE)
print("Frame length:", len(frame))

print()
print("bin, real, imag, magnitude, power")

for k in range(21):

    real = fft[k].real
    imag = fft[k].imag

    magnitude = np.sqrt(
        real * real +
        imag * imag
    )

    power = (
        real * real +
        imag * imag
    )

    print(
        f"{k}, "
        f"{real:.9f}, "
        f"{imag:.9f}, "
        f"{magnitude:.9f}, "
        f"{power:.9f}"
    )

print()
print("TEST COMPLETE")