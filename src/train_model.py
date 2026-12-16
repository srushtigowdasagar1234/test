from pathlib import Path
import json
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers

# Project folders
ROOT_DIR = Path(__file__).resolve().parent.parent

TRAIN_DIR = ROOT_DIR / "data" / "train"
VALIDATION_DIR = ROOT_DIR / "data" / "validation"
MODEL_DIR = ROOT_DIR / "models"

# Wheat classes
CLASS_NAMES = ["Wheat_Healthy", "Wheat_Rust"]

IMAGE_SIZE = (224, 224)
BATCH_SIZE = 2
EPOCHS = 5

# Create models folder
MODEL_DIR.mkdir(parents=True, exist_ok=True)

print("Loading training images...")

# Load training dataset
train_dataset = keras.utils.image_dataset_from_directory(
    TRAIN_DIR,
    class_names=CLASS_NAMES,
    image_size=IMAGE_SIZE,
    batch_size=BATCH_SIZE,
    label_mode="categorical"
)

# Load validation dataset
validation_dataset = keras.utils.image_dataset_from_directory(
    VALIDATION_DIR,
    class_names=CLASS_NAMES,
    image_size=IMAGE_SIZE,
    batch_size=BATCH_SIZE,
    label_mode="categorical",
    shuffle=False
)

# Improve data loading
AUTOTUNE = tf.data.AUTOTUNE

train_dataset = train_dataset.prefetch(buffer_size=AUTOTUNE)
validation_dataset = validation_dataset.prefetch(buffer_size=AUTOTUNE)

# Build CNN model
model = keras.Sequential([
    layers.Input(shape=(224, 224, 3)),
    layers.Rescaling(1.0 / 255),

    layers.Conv2D(16, 3, activation="relu"),
    layers.MaxPooling2D(),

    layers.Conv2D(32, 3, activation="relu"),
    layers.MaxPooling2D(),

    layers.Conv2D(64, 3, activation="relu"),
    layers.MaxPooling2D(),

    layers.GlobalAveragePooling2D(),

    layers.Dense(32, activation="relu"),
    layers.Dropout(0.3),

    layers.Dense(2, activation="softmax")
])

# Compile model
model.compile(
    optimizer="adam",
    loss="categorical_crossentropy",
    metrics=["accuracy"]
)

# Display model information
model.summary()

# Train model
print("\nStarting Wheat Disease Model Training...")

history = model.fit(
    train_dataset,
    validation_data=validation_dataset,
    epochs=EPOCHS
)

# Save trained model
model_path = MODEL_DIR / "wheat_disease_model.keras"
model.save(model_path)

# Save class names
with open(MODEL_DIR / "wheat_classes.json", "w") as file:
    json.dump(CLASS_NAMES, file)

print("\nTraining completed!")
print("Model saved at:", model_path)