import os
import numpy as np
import tensorflow as tf
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    confusion_matrix,
    classification_report
)

# ==========================================
# PATHS
# ==========================================

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

MODEL_PATH = os.path.join(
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
# LOAD TEST DATA
# ==========================================

X_train = np.load(
    os.path.join(
        FEATURES_PATH,
        "X_train.npy"
    )
)

X_test = np.load(
    os.path.join(
        FEATURES_PATH,
        "X_test.npy"
    )
)

y_test = np.load(
    os.path.join(
        FEATURES_PATH,
        "y_test.npy"
    )
)

# ==========================================
# SAME NORMALIZATION AS TRAINING
# ==========================================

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

X_test = (
    X_test - mean
) / std

X_test = X_test[..., np.newaxis]

# ==========================================
# LOAD INT8 MODEL
# ==========================================

print("Loading INT8 model...")

interpreter = tf.lite.Interpreter(
    model_path=MODEL_PATH
)

interpreter.allocate_tensors()

input_details = interpreter.get_input_details()
output_details = interpreter.get_output_details()

print("\nInput details:")
print(input_details)

print("\nOutput details:")
print(output_details)

# ==========================================
# QUANTIZATION PARAMETERS
# ==========================================

input_scale, input_zero_point = \
    input_details[0]["quantization"]

output_scale, output_zero_point = \
    output_details[0]["quantization"]

print("\nInput scale:", input_scale)
print("Input zero point:", input_zero_point)

print("Output scale:", output_scale)
print("Output zero point:", output_zero_point)

# ==========================================
# RUN TEST
# ==========================================

predictions = []

print("\nTesting INT8 model...")

for i in range(len(X_test)):

    sample = X_test[i:i+1]

    # Convert float → INT8
    sample_int8 = np.round(
        sample / input_scale
        + input_zero_point
    ).clip(-128, 127).astype(np.int8)

    interpreter.set_tensor(
        input_details[0]["index"],
        sample_int8
    )

    interpreter.invoke()

    output = interpreter.get_tensor(
        output_details[0]["index"]
    )

    # INT8 → float
    probability = (
        output.astype(np.float32)
        - output_zero_point
    ) * output_scale

    probability = float(
        probability[0][0]
    )

    prediction = 1 if probability >= 0.5 else 0

    predictions.append(prediction)

# ==========================================
# METRICS
# ==========================================

accuracy = accuracy_score(
    y_test,
    predictions
)

precision = precision_score(
    y_test,
    predictions,
    zero_division=0
)

recall = recall_score(
    y_test,
    predictions,
    zero_division=0
)

cm = confusion_matrix(
    y_test,
    predictions
)

print("\n===================================")
print("INT8 MODEL RESULTS")
print("===================================")

print(
    f"Accuracy : {accuracy * 100:.2f}%"
)

print(
    f"Precision: {precision * 100:.2f}%"
)

print(
    f"Recall   : {recall * 100:.2f}%"
)

print("\nConfusion Matrix:")
print(cm)

print("\nClassification Report:")
print(
    classification_report(
        y_test,
        predictions,
        target_names=[
            "Unknown",
            "Hey ISRO"
        ],
        zero_division=0
    )
)
