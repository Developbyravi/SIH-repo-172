import numpy as np
import librosa
from pathlib import Path


# ============================================================
# PROJECT PATH
# ============================================================

PROJECT_DIR = Path(__file__).resolve().parent.parent.parent

POSITIVE_DIR = PROJECT_DIR / "data" / "raw" / "positive"
MODEL_DIR = PROJECT_DIR / "firmware" / "model"

MEAN_FILE = PROJECT_DIR / "training" / "features_512" / "mfcc_mean.npy"
STD_FILE = PROJECT_DIR / "training" / "features_512" / "mfcc_std.npy"


# ============================================================
# AUDIO / MFCC SETTINGS
# EXACTLY MATCH YOUR TRAINING SCRIPT
# ============================================================

SR = 16000
DURATION = 1
N_SAMPLES = 16000

N_MFCC = 20
N_FFT = 400
HOP_LENGTH = 160


# ============================================================
# LOAD TRAINING NORMALIZATION
# ============================================================

print("=" * 70)
print("LOADING TRAINING NORMALIZATION")
print("=" * 70)

if not MEAN_FILE.exists():
    raise FileNotFoundError(
        f"MFCC mean not found:\n{MEAN_FILE}"
    )

if not STD_FILE.exists():
    raise FileNotFoundError(
        f"MFCC std not found:\n{STD_FILE}"
    )

MFCC_MEAN = np.load(MEAN_FILE)
MFCC_STD = np.load(STD_FILE)

print("Mean shape:", MFCC_MEAN.shape)
print("Std shape :", MFCC_STD.shape)

print()
print("MFCC MEAN:")
print(MFCC_MEAN)

print()
print("MFCC STD:")
print(MFCC_STD)


# ============================================================
# PROCESS WAV
# ============================================================

def process_wav(filename):

    print()
    print("=" * 70)
    print("FILE:", filename.name)
    print("=" * 70)

    # --------------------------------------------------------
    # Load audio
    # --------------------------------------------------------

    audio, sr = librosa.load(
        str(filename),
        sr=SR,
        mono=True
    )

    print("Original sample rate:", sr)
    print("Original samples:", len(audio))

    # --------------------------------------------------------
    # Force exactly 16000 samples
    # --------------------------------------------------------

    if len(audio) < N_SAMPLES:

        audio = np.pad(
            audio,
            (0, N_SAMPLES - len(audio))
        )

    else:

        audio = audio[:N_SAMPLES]

    print("Processed samples:", len(audio))

    # --------------------------------------------------------
    # SAME PREPROCESSING AS TRAINING
    # --------------------------------------------------------

    audio = audio - np.mean(audio)

    peak = np.max(
        np.abs(audio)
    )

    print("DC mean:", np.mean(audio))

    print("Peak before normalization:", peak)

    if peak > 0:

        audio = (
            audio /
            peak *
            0.8
        )

    print(
        "Peak after normalization:",
        np.max(np.abs(audio))
    )

    # --------------------------------------------------------
    # MFCC
    # --------------------------------------------------------

    mfcc = librosa.feature.mfcc(
        y=audio,
        sr=SR,
        n_mfcc=N_MFCC,
        n_fft=N_FFT,
        hop_length=HOP_LENGTH
    )

    print()
    print("MFCC shape:", mfcc.shape)

    # Expected:
    #
    # (20, 101)
    #

    # ========================================================
    # RAW MFCC FRAME 0
    # ========================================================

    print()
    print("RAW MFCC — FRAME 0")
    print("-" * 50)

    for i in range(N_MFCC):

        print(
            f"MFCC[{i:02d}] = "
            f"{mfcc[i, 0]:.8f}"
        )

    # ========================================================
    # RAW MFCC FRAME 50
    # ========================================================

    print()
    print("RAW MFCC — FRAME 50")
    print("-" * 50)

    for i in range(N_MFCC):

        print(
            f"MFCC[{i:02d}] = "
            f"{mfcc[i, 50]:.8f}"
        )

    # ========================================================
    # RAW MFCC FRAME 100
    # ========================================================

    print()
    print("RAW MFCC — FRAME 100")
    print("-" * 50)

    for i in range(N_MFCC):

        print(
            f"MFCC[{i:02d}] = "
            f"{mfcc[i, 100]:.8f}"
        )

    # ========================================================
    # NORMALIZATION
    #
    # Training:
    #
    # X = (X - mean) / std
    #
    # MFCC shape:
    #       20 x 101
    #
    # Transpose:
    #       101 x 20
    # ========================================================

    mfcc_time_major = mfcc.T

    normalized = (
        mfcc_time_major -
        MFCC_MEAN
    ) / MFCC_STD

    # ========================================================
    # NORMALIZED FRAME 0
    # ========================================================

    print()
    print("NORMALIZED MFCC — FRAME 0")
    print("-" * 50)

    for i in range(N_MFCC):

        print(
            f"NORM[{i:02d}] = "
            f"{normalized[0, i]:.8f}"
        )

    # ========================================================
    # SAVE REFERENCE FILES
    # ========================================================

    stem = filename.stem

    raw_output = (
        PROJECT_DIR /
        f"{stem}_mfcc_raw.npy"
    )

    normalized_output = (
        PROJECT_DIR /
        f"{stem}_mfcc_normalized.npy"
    )

    frame0_output = (
        PROJECT_DIR /
        f"{stem}_mfcc_frame0.csv"
    )

    np.save(
        raw_output,
        mfcc
    )

    np.save(
        normalized_output,
        normalized
    )

    np.savetxt(
        frame0_output,
        mfcc[:, 0],
        delimiter=","
    )

    print()
    print("REFERENCE FILES SAVED:")
    print(" ", raw_output)
    print(" ", normalized_output)
    print(" ", frame0_output)

    return mfcc, normalized


# ============================================================
# FIND RECORDINGS
# ============================================================

print()
print("=" * 70)
print("SEARCHING POSITIVE DATASET")
print("=" * 70)

if not POSITIVE_DIR.exists():

    raise FileNotFoundError(
        f"Positive folder not found:\n{POSITIVE_DIR}"
    )

files = []

for number in [103, 104, 105, 106]:

    filename = (
        POSITIVE_DIR /
        f"hey_isro_{number}.wav"
    )

    if filename.exists():

        files.append(filename)

    else:

        print(
            "WARNING: Not found:",
            filename
        )


print()
print("Files found:", len(files))

for f in files:
    print(" ", f)


# ============================================================
# PROCESS
# ============================================================

if len(files) == 0:

    print()
    print("ERROR: No WAV files found.")

else:

    for filename in files:

        process_wav(filename)


print()
print("=" * 70)
print("MFCC REFERENCE GENERATION COMPLETE")
print("=" * 70)