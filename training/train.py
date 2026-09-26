import os
import numpy as np
import tensorflow as tf

# =====================================================
# PATHS
# =====================================================

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FEATURES = os.path.join(BASE, "training", "features_512")
MODELS = os.path.join(BASE, "firmware", "model")

os.makedirs(MODELS, exist_ok=True)

# =====================================================
# LOAD DATA
# =====================================================

X_train = np.load(os.path.join(FEATURES, "X_train.npy"))
y_train = np.load(os.path.join(FEATURES, "y_train.npy"))

val_x_file = os.path.join(FEATURES, "X_val.npy") if os.path.exists(os.path.join(FEATURES, "X_val.npy")) else os.path.join(FEATURES, "X_validation.npy")
val_y_file = os.path.join(FEATURES, "y_val.npy") if os.path.exists(os.path.join(FEATURES, "y_val.npy")) else os.path.join(FEATURES, "y_validation.npy")

X_val = np.load(val_x_file)
y_val = np.load(val_y_file)

X_test = np.load(os.path.join(FEATURES, "X_test.npy"))
y_test = np.load(os.path.join(FEATURES, "y_test.npy"))

print("===================================")
print("DATA LOADED")
print("===================================")

print("Train:", X_train.shape, y_train.shape)
print("Validation:", X_val.shape, y_val.shape)
print("Test:", X_test.shape, y_test.shape)

# =====================================================
# NORMALIZE MFCC
# =====================================================

mean = np.mean(X_train, axis=(0, 1), keepdims=True)
std = np.std(X_train, axis=(0, 1), keepdims=True) + 1e-6
np.save(
    os.path.join(MODELS, "mfcc_mean.npy"),
    mean.reshape(-1)
)

np.save(
    os.path.join(MODELS, "mfcc_std.npy"),
    std.reshape(-1)
)

print("MFCC mean saved")
print("MFCC std saved")

X_train = (X_train - mean) / std
X_val = (X_val - mean) / std
X_test = (X_test - mean) / std

# Add channel dimension
X_train = X_train[..., np.newaxis]
X_val = X_val[..., np.newaxis]
X_test = X_test[..., np.newaxis]

print("\nModel input:", X_train.shape)

# =====================================================
# CLASS WEIGHTS
# =====================================================

positive = np.sum(y_train == 1)
negative = np.sum(y_train == 0)

class_weight = {
    0: 1.0,
    1: negative / positive
}

print("\nClass weights:", class_weight)

# =====================================================
# DS-CNN MODEL
# =====================================================

inputs = tf.keras.Input(
    shape=(101, 20, 1),
    name="mfcc_input"
)

# Initial convolution
x = tf.keras.layers.Conv2D(
    16,
    kernel_size=(3, 3),
    padding="same",
    use_bias=False
)(inputs)

x = tf.keras.layers.BatchNormalization()(x)
x = tf.keras.layers.ReLU()(x)

# Depthwise separable block 1
x = tf.keras.layers.DepthwiseConv2D(
    kernel_size=(3, 3),
    padding="same",
    use_bias=False
)(x)

x = tf.keras.layers.BatchNormalization()(x)
x = tf.keras.layers.ReLU()(x)

x = tf.keras.layers.Conv2D(
    24,
    kernel_size=(1, 1),
    padding="same",
    use_bias=False
)(x)

x = tf.keras.layers.BatchNormalization()(x)
x = tf.keras.layers.ReLU()(x)

x = tf.keras.layers.MaxPooling2D(
    pool_size=(2, 2)
)(x)

# Depthwise separable block 2
x = tf.keras.layers.DepthwiseConv2D(
    kernel_size=(3, 3),
    padding="same",
    use_bias=False
)(x)

x = tf.keras.layers.BatchNormalization()(x)
x = tf.keras.layers.ReLU()(x)

x = tf.keras.layers.Conv2D(
    32,
    kernel_size=(1, 1),
    padding="same",
    use_bias=False
)(x)

x = tf.keras.layers.BatchNormalization()(x)
x = tf.keras.layers.ReLU()(x)

x = tf.keras.layers.MaxPooling2D(
    pool_size=(2, 2)
)(x)

# Global pooling
x = tf.keras.layers.GlobalAveragePooling2D()(x)

# Small dense layer
x = tf.keras.layers.Dense(24, activation="relu")(x)

x = tf.keras.layers.Dropout(0.25)(x)

# Binary output
outputs = tf.keras.layers.Dense(
    1,
    activation="sigmoid",
    name="wake_word_probability"
)(x)

model = tf.keras.Model(inputs, outputs)

# =====================================================
# COMPILE
# =====================================================

model.compile(
    optimizer=tf.keras.optimizers.Adam(
        learning_rate=0.001
    ),
    loss="binary_crossentropy",
    metrics=[
        "accuracy",
        tf.keras.metrics.Precision(name="precision"),
        tf.keras.metrics.Recall(name="recall")
    ]
)

model.summary()

# =====================================================
# CALLBACKS
# =====================================================

callbacks = [

    tf.keras.callbacks.EarlyStopping(
        monitor="val_loss",
        patience=8,
        restore_best_weights=True
    ),

    tf.keras.callbacks.ReduceLROnPlateau(
        monitor="val_loss",
        factor=0.5,
        patience=4,
        min_lr=1e-5
    ),

    tf.keras.callbacks.ModelCheckpoint(
        os.path.join(
            MODELS,
            "hey_isro_best.keras"
        ),
        monitor="val_loss",
        save_best_only=True
    )
]

# =====================================================
# TRAIN
# =====================================================

print("\n===================================")
print("TRAINING STARTED")
print("===================================")

history = model.fit(
    X_train,
    y_train,
    validation_data=(X_val, y_val),
    epochs=50,
    batch_size=16,
    class_weight=class_weight,
    callbacks=callbacks,
    verbose=1
)

# =====================================================
# TEST
# =====================================================

print("\n===================================")
print("FINAL TEST")
print("===================================")

results = model.evaluate(
    X_test,
    y_test,
    verbose=1
)

for name, value in zip(
    model.metrics_names,
    results
):
    print(f"{name}: {value:.4f}")

# =====================================================
# SAVE MODEL
# =====================================================

model.save(
    os.path.join(
        MODELS,
        "hey_isro_model.keras"
    )
)

print("\n===================================")
print("TRAINING COMPLETE")
print("===================================")

print(
    "Model saved:",
    os.path.join(
        MODELS,
        "hey_isro_model.keras"
    )
)