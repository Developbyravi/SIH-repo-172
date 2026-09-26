import os
import glob
import numpy as np
import librosa
import soundfile as sf

# ============================================================
# CONFIGURATION
# ============================================================

SR = 16000
WINDOW_SECONDS = 1
WINDOW_SAMPLES = SR * WINDOW_SECONDS

# 1-second window with 0.25 second overlap step
HOP_SECONDS = 0.25
HOP_SAMPLES = int(SR * HOP_SECONDS)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

POSITIVE_DIR = os.path.join(BASE_DIR, "data", "raw", "positive")
NEGATIVE_DIR = os.path.join(BASE_DIR, "data", "raw", "negative")

OUTPUT_DIR = os.path.join(BASE_DIR, "data", "processed")

POS_OUT = os.path.join(OUTPUT_DIR, "positive")
NEG_OUT = os.path.join(OUTPUT_DIR, "negative")


# ============================================================
# AUDIO NORMALIZATION
# ============================================================

def normalize_audio(audio):
    """
    Same normalization used in the previous pipeline:
    1. Remove DC offset
    2. Normalize peak to 0.8
    """

    audio = audio.astype(np.float32)

    # Remove DC offset
    audio = audio - np.mean(audio)

    # Peak normalization
    peak = np.max(np.abs(audio))

    if peak > 0:
        audio = audio / peak * 0.8

    return audio


# ============================================================
# LOAD AUDIO
# ============================================================

def load_audio(path):
    audio, _ = librosa.load(
        path,
        sr=SR,
        mono=True
    )

    return audio.astype(np.float32)


# ============================================================
# PROCESS POSITIVE FILE
# ============================================================

def process_positive(path, filename):
    """
    Positive recordings:

    001-020:
        Already 1 second -> keep as one sample.

    021-105:
        2 seconds -> create overlapping 1-second windows.
    """

    audio = load_audio(path)

    original_duration = len(audio) / SR

    # --------------------------------------------------------
    # 1 SECOND POSITIVE
    # --------------------------------------------------------

    if len(audio) <= WINDOW_SAMPLES + 200:

        # Pad if slightly shorter
        if len(audio) < WINDOW_SAMPLES:
            audio = np.pad(
                audio,
                (0, WINDOW_SAMPLES - len(audio))
            )

        # Truncate if slightly longer
        audio = audio[:WINDOW_SAMPLES]

        audio = normalize_audio(audio)

        output_name = filename.replace(".wav", "_w00.wav")
        output_path = os.path.join(POS_OUT, output_name)

        sf.write(
            output_path,
            audio,
            SR,
            subtype="PCM_16"
        )

        return 1

    # --------------------------------------------------------
    # 2 SECOND POSITIVE
    # --------------------------------------------------------

    count = 0

    for start in range(
        0,
        len(audio) - WINDOW_SAMPLES + 1,
        HOP_SAMPLES
    ):

        window = audio[
            start:start + WINDOW_SAMPLES
        ]

        # Normalize
        window = normalize_audio(window)

        output_name = filename.replace(
            ".wav",
            f"_w{count:02d}.wav"
        )

        output_path = os.path.join(
            POS_OUT,
            output_name
        )

        sf.write(
            output_path,
            window,
            SR,
            subtype="PCM_16"
        )

        count += 1

    return count


# ============================================================
# PROCESS NEGATIVE FILE
# ============================================================

def process_negative(path, filename):

    audio = load_audio(path)

    count = 0

    # --------------------------------------------------------
    # If shorter than 1 second
    # --------------------------------------------------------

    if len(audio) < WINDOW_SAMPLES:

        audio = np.pad(
            audio,
            (0, WINDOW_SAMPLES - len(audio))
        )

        audio = normalize_audio(audio)

        output_name = filename.replace(
            ".wav",
            "_w00.wav"
        )

        output_path = os.path.join(
            NEG_OUT,
            output_name
        )

        sf.write(
            output_path,
            audio,
            SR,
            subtype="PCM_16"
        )

        return 1

    # --------------------------------------------------------
    # Create overlapping 1-second windows
    # --------------------------------------------------------

    for start in range(
        0,
        len(audio) - WINDOW_SAMPLES + 1,
        HOP_SAMPLES
    ):

        window = audio[
            start:start + WINDOW_SAMPLES
        ]

        window = normalize_audio(window)

        output_name = filename.replace(
            ".wav",
            f"_w{count:02d}.wav"
        )

        output_path = os.path.join(
            NEG_OUT,
            output_name
        )

        sf.write(
            output_path,
            window,
            SR,
            subtype="PCM_16"
        )

        count += 1

    return count


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 65)
    print("HEY ISRO DATASET PREPROCESSING V2")
    print("=" * 65)

    print()
    print("Sample rate       :", SR)
    print("Window size       : 1 second")
    print("Window samples    :", WINDOW_SAMPLES)
    print("Window hop        : 0.25 second")
    print("Hop samples       :", HOP_SAMPLES)
    print()

    # --------------------------------------------------------
    # Create output directories
    # --------------------------------------------------------

    os.makedirs(POS_OUT, exist_ok=True)
    os.makedirs(NEG_OUT, exist_ok=True)

    # --------------------------------------------------------
    # Positive files
    # --------------------------------------------------------

    positive_files = sorted(
        glob.glob(
            os.path.join(
                POSITIVE_DIR,
                "*.wav"
            )
        )
    )

    print("Positive recordings found:", len(positive_files))
    print()

    positive_samples = 0

    for path in positive_files:

        filename = os.path.basename(path)

        count = process_positive(
            path,
            filename
        )

        positive_samples += count

        print(
            f"{filename:25s} -> {count} sample(s)"
        )

    # --------------------------------------------------------
    # Negative files
    # --------------------------------------------------------

    print()
    print("-" * 65)
    print("PROCESSING NEGATIVE DATA")
    print("-" * 65)
    print()

    negative_files = sorted(
        glob.glob(
            os.path.join(
                NEGATIVE_DIR,
                "*.wav"
            )
        )
    )

    print("Negative recordings found:", len(negative_files))
    print()

    negative_samples = 0

    for path in negative_files:

        filename = os.path.basename(path)

        count = process_negative(
            path,
            filename
        )

        negative_samples += count

        print(
            f"{filename:25s} -> {count} sample(s)"
        )

    # --------------------------------------------------------
    # Summary
    # --------------------------------------------------------

    print()
    print("=" * 65)
    print("PREPROCESSING COMPLETE")
    print("=" * 65)

    print()
    print("Original positive recordings :", len(positive_files))
    print("Generated positive samples   :", positive_samples)

    print()

    print("Original negative recordings :", len(negative_files))
    print("Generated negative samples   :", negative_samples)

    print()

    print("Output:")
    print(POS_OUT)
    print(NEG_OUT)

    print()
    print("IMPORTANT:")
    print("Positive samples from the same original recording")
    print("must remain in the same train/validation/test split.")
    print("Do NOT randomly split individual windows.")
    print()


if __name__ == "__main__":
    main()