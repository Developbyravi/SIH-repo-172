import os
import numpy as np
import tensorflow as tf

# ==========================================
# PATHS
# ==========================================

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

MODEL_PATH = os.path.join(
    BASE,
    "firmware",
    "model",
    "hey_isro_best.keras"
)

OUTPUT_PATH = os.path.join(
    BASE,
    "firmware",
    "model",
    "hey_isro_int8.tflite"
)

FEATURES_PATH = os.path.join(
    BASE,
    "training",
    "features_512"
)

# ==========================================
# LOAD MODEL
# ==========================================

print("Loading model...")

model = tf.keras.models.load_model(
    MODEL_PATH
)

print("Model loaded successfully.")

# ==========================================
# LOAD TRAINING FEATURES
# ==========================================

X_train = np.load(
    os.path.join(
        FEATURES_PATH,
        "X_train.npy"
    )
)

# Same normalization used during training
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

X_train = (
    X_train - mean
) / std

# Add channel
X_train = X_train[..., np.newaxis]

print("Calibration data:", X_train.shape)

# ==========================================
# REPRESENTATIVE DATASET
# ==========================================

def representative_dataset():

    # Use a subset for calibration
    count = min(100, len(X_train))

    for i in range(count):

        sample = X_train[i:i+1]

        yield [
            sample.astype(np.float32)
        ]

# ==========================================
# CONVERTER
# ==========================================

print("\nStarting INT8 conversion...")

converter = tf.lite.TFLiteConverter.from_keras_model(
    model
)

converter.optimizations = [
    tf.lite.Optimize.DEFAULT
]

converter.representative_dataset = (
    representative_dataset
)

# Force INT8 operations
converter.target_spec.supported_ops = [
    tf.lite.OpsSet.TFLITE_BUILTINS_INT8
]

# INT8 input/output
converter.inference_input_type = tf.int8
converter.inference_output_type = tf.int8

# ==========================================
# CONVERT
# ==========================================

tflite_model = converter.convert()

# ==========================================
# SAVE
# ==========================================

with open(
    OUTPUT_PATH,
    "wb"
) as f:

    f.write(tflite_model)

# ==========================================
# RESULT
# ==========================================

size_kb = len(tflite_model) / 1024

print("\n===================================")
print("INT8 CONVERSION COMPLETE")
print("===================================")

print(
    f"Model size: {size_kb:.2f} KB"
)

print(
    "Saved:",
    OUTPUT_PATH
)