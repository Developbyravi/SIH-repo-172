import os
import glob
import numpy as np
import librosa

# ============================================================
# CONFIGURATION
# ============================================================

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATASET_DIR = os.path.join(
    BASE_DIR,
    "data",
    "dataset_split"
)

FEATURE_DIR = os.path.join(
    BASE_DIR,
    "training",
    "features_512"
)

SR = 16000
N_FFT = 512
HOP_LENGTH = 160
N_MELS = 128
N_MFCC = 20

# ============================================================
# CREATE OUTPUT DIRECTORY
# ============================================================

os.makedirs(FEATURE_DIR, exist_ok=True)


# ============================================================
# EXTRACT MFCC
# ============================================================

def extract_mfcc(path):

    audio, _ = librosa.load(
        path,
        sr=SR,
        mono=True
    )

    # Ensure exactly 1 second
    target_samples = SR

    if len(audio) < target_samples:

        audio = np.pad(
            audio,
            (0, target_samples - len(audio))
        )

    else:

        audio = audio[:target_samples]

    # Same preprocessing used during dataset creation
    audio = audio.astype(np.float32)

    audio = audio - np.mean(audio)

    peak = np.max(np.abs(audio))

    if peak > 0:
        audio = audio / peak * 0.8

    # ========================================================
    # 512-POINT MFCC
    # ========================================================

    mfcc = librosa.feature.mfcc(
        y=audio,
        sr=SR,
        n_fft=N_FFT,
        hop_length=HOP_LENGTH,
        n_mels=N_MELS,
        n_mfcc=N_MFCC,
        fmin=0.0,
        fmax=8000.0
    )

    # librosa gives:
    #
    # (20, 101)
    #
    # Convert to:
    #
    # (101, 20)

    mfcc = mfcc.T

    return mfcc.astype(np.float32)


# ============================================================
# LOAD DATASET SPLIT
# ============================================================

def process_split(split):

    print()
    print("=" * 65)
    print(f"PROCESSING {split.upper()}")
    print("=" * 65)

    X = []
    y = []

    # --------------------------------------------------------
    # Positive
    # --------------------------------------------------------

    positive_dir = os.path.join(
        DATASET_DIR,
        split,
        "positive"
    )

    positive_files = sorted(
        glob.glob(
            os.path.join(
                positive_dir,
                "*.wav"
            )
        )
    )

    print()
    print(
        "Positive files:",
        len(positive_files)
    )

    for i, path in enumerate(positive_files):

        try:

            mfcc = extract_mfcc(path)

            X.append(mfcc)
            y.append(1)

        except Exception as e:

            print(
                "ERROR:",
                os.path.basename(path),
                e
            )

        if (i + 1) % 50 == 0:

            print(
                f"  Positive processed: "
                f"{i + 1}/{len(positive_files)}"
            )

    # --------------------------------------------------------
    # Negative
    # --------------------------------------------------------

    negative_dir = os.path.join(
        DATASET_DIR,
        split,
        "negative"
    )

    negative_files = sorted(
        glob.glob(
            os.path.join(
                negative_dir,
                "*.wav"
            )
        )
    )

    print()
    print(
        "Negative files:",
        len(negative_files)
    )

    for i, path in enumerate(negative_files):

        try:

            mfcc = extract_mfcc(path)

            X.append(mfcc)
            y.append(0)

        except Exception as e:

            print(
                "ERROR:",
                os.path.basename(path),
                e
            )

        if (i + 1) % 100 == 0:

            print(
                f"  Negative processed: "
                f"{i + 1}/{len(negative_files)}"
            )

    # --------------------------------------------------------
    # Convert to NumPy
    # --------------------------------------------------------

    X = np.array(
        X,
        dtype=np.float32
    )

    y = np.array(
        y,
        dtype=np.int32
    )

    # --------------------------------------------------------
    # Shuffle
    # --------------------------------------------------------

    rng = np.random.default_rng(42)

    indices = rng.permutation(
        len(X)
    )

    X = X[indices]
    y = y[indices]

    # --------------------------------------------------------
    # Save
    # --------------------------------------------------------

    np.save(
        os.path.join(
            FEATURE_DIR,
            f"X_{split}.npy"
        ),
        X
    )

    np.save(
        os.path.join(
            FEATURE_DIR,
            f"y_{split}.npy"
        ),
        y
    )

    # --------------------------------------------------------
    # Print results
    # --------------------------------------------------------

    print()
    print(
        f"{split.upper()} RESULT"
    )

    print(
        "X shape:",
        X.shape
    )

    print(
        "y shape:",
        y.shape
    )

    print(
        "Positive:",
        np.sum(y == 1)
    )

    print(
        "Negative:",
        np.sum(y == 0)
    )

    print(
        "Min MFCC:",
        np.min(X)
    )

    print(
        "Max MFCC:",
        np.max(X)
    )

    print(
        "Mean MFCC:",
        np.mean(X)
    )

    print(
        "Std MFCC:",
        np.std(X)
    )

    return X, y


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 65)
    print("HEY ISRO — 512-POINT MFCC FEATURE EXTRACTION")
    print("=" * 65)

    print()
    print("Sample rate :", SR)
    print("FFT size    :", N_FFT)
    print("Hop length  :", HOP_LENGTH)
    print("Mel filters :", N_MELS)
    print("MFCC        :", N_MFCC)

    X_train, y_train = process_split(
        "train"
    )

    X_val, y_val = process_split(
        "val"
    )

    X_test, y_test = process_split(
        "test"
    )

    # ========================================================
    # TRAINING NORMALIZATION
    # ========================================================

    print()
    print("=" * 65)
    print("CALCULATING TRAINING NORMALIZATION")
    print("=" * 65)

    mean = np.mean(
        X_train,
        axis=(0, 1),
        keepdims=True
    )

    std = np.std(
        X_train,
        axis=(0, 1),
        keepdims=True
    ) + 1e-6

    # Normalize using TRAIN only
    X_train = (
        X_train - mean
    ) / std

    X_val = (
        X_val - mean
    ) / std

    X_test = (
        X_test - mean
    ) / std

    # ========================================================
    # SAVE NORMALIZED FEATURES
    # ========================================================

    np.save(
        os.path.join(
            FEATURE_DIR,
            "X_train.npy"
        ),
        X_train
    )

    np.save(
        os.path.join(
            FEATURE_DIR,
            "X_val.npy"
        ),
        X_val
    )

    np.save(
        os.path.join(
            FEATURE_DIR,
            "X_test.npy"
        ),
        X_test
    )

    np.save(
        os.path.join(
            FEATURE_DIR,
            "y_train.npy"
        ),
        y_train
    )

    np.save(
        os.path.join(
            FEATURE_DIR,
            "y_val.npy"
        ),
        y_val
    )

    np.save(
        os.path.join(
            FEATURE_DIR,
            "y_test.npy"
        ),
        y_test
    )

    np.save(
        os.path.join(
            FEATURE_DIR,
            "mfcc_mean.npy"
        ),
        mean
    )

    np.save(
        os.path.join(
            FEATURE_DIR,
            "mfcc_std.npy"
        ),
        std
    )

    # ========================================================
    # FINAL CHECK
    # ========================================================

    print()
    print("=" * 65)
    print("512-POINT MFCC EXTRACTION COMPLETE")
    print("=" * 65)

    print()

    print(
        "X_train:",
        X_train.shape
    )

    print(
        "X_val:",
        X_val.shape
    )

    print(
        "X_test:",
        X_test.shape
    )

    print()

    print(
        "Normalized train mean:",
        np.mean(X_train)
    )

    print(
        "Normalized train std:",
        np.std(X_train)
    )

    print()

    print("Saved to:")
    print(FEATURE_DIR)


if __name__ == "__main__":
    main()
    