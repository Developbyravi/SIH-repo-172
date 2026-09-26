import numpy as np
import librosa
from scipy.signal import get_window

# ============================================================
# CONFIG
# ============================================================

SR = 16000
N_FFT = 512
N_MELS = 128
N_MFCC = 20

# ============================================================
# GENERATE LIBROSA MEL FILTERBANK
# ============================================================

mel = librosa.filters.mel(
    sr=SR,
    n_fft=N_FFT,
    n_mels=N_MELS,
    fmin=0.0,
    fmax=8000.0,
    htk=False,
    norm="slaney",
    dtype=np.float32
)

# ============================================================
# GENERATE PERIODIC HANN WINDOW
# ============================================================

hann = get_window(
    "hann",
    N_FFT,
    fftbins=True
).astype(np.float32)

# ============================================================
# GENERATE ORTHONORMAL DCT-II
# ============================================================

dct = np.zeros(
    (N_MFCC, N_MELS),
    dtype=np.float32
)

for k in range(N_MFCC):

    for n in range(N_MELS):

        if k == 0:
            scale = np.sqrt(1.0 / N_MELS)
        else:
            scale = np.sqrt(2.0 / N_MELS)

        dct[k, n] = (
            scale *
            np.cos(
                np.pi *
                k *
                (2.0 * n + 1.0) /
                (2.0 * N_MELS)
            )
        )

# ============================================================
# HEADER WRITER
# ============================================================

def write_array_header(
    filename,
    variable,
    array,
    comment
):

    with open(filename, "w") as f:

        f.write("#pragma once\n\n")
        f.write(comment + "\n\n")

        flat = array.flatten()

        f.write(
            f"const float {variable}"
            f"[{len(flat)}] = {{\n"
        )

        for i, value in enumerate(flat):

            f.write(
                f"{value:.9e}f"
            )

            if i != len(flat) - 1:
                f.write(", ")

            if (i + 1) % 6 == 0:
                f.write("\n")

        f.write("\n};\n")


# ============================================================
# WRITE HEADERS
# ============================================================

write_array_header(
    "mel_filters_512.h",
    "librosa_mel_filters_512",
    mel,
    "// Librosa 1.0.0-compatible 512-point Mel filterbank"
)

write_array_header(
    "hann_window_512.h",
    "librosa_hann_window_512",
    hann,
    "// Librosa-compatible periodic Hann window"
)

write_array_header(
    "dct_matrix_512.h",
    "librosa_dct_matrix_512",
    dct,
    "// Orthonormal DCT-II matrix: 20 x 128"
)

# ============================================================
# REPORT
# ============================================================

print("=" * 55)
print("512-POINT MFCC HEADERS GENERATED")
print("=" * 55)

print()
print("Mel filterbank:")
print("Shape :", mel.shape)
print("Sum   :", np.sum(mel))
print("Min   :", np.min(mel))
print("Max   :", np.max(mel))

print()
print("Hann window:")
print("Shape :", hann.shape)
print("Min   :", np.min(hann))
print("Max   :", np.max(hann))

print()
print("DCT:")
print("Shape :", dct.shape)
print("DCT[0,0]:", dct[0, 0])
print("DCT[1,0]:", dct[1, 0])
print("DCT[1,1]:", dct[1, 1])

print()
print("Created:")
print("  mel_filters_512.h")
print("  hann_window_512.h")
print("  dct_matrix_512.h")