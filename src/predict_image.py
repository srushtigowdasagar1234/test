from pathlib import Path
import json
import tensorflow as tf
from tensorflow import keras

# Project folder
ROOT_DIR = Path(__file__).resolve().parent.parent

# Model and class names
MODEL_PATH = ROOT_DIR / "models" / "wheat_disease_model.keras"
CLASS_PATH = ROOT_DIR / "models" / "wheat_classes.json"

# Load trained model
print("Loading Wheat Disease Model...")
model = keras.models.load_model(MODEL_PATH)

# Load class names
with open(CLASS_PATH, "r") as file:
    class_names = json.load(file)

# Ask user for image path
image_path = input("\nEnter leaf image path: ").strip().strip('"')

# Check image exists
if not Path(image_path).is_file():
    print("Error: Image file not found!")
    raise SystemExit(1)

# Load and resize image
image = keras.utils.load_img(
    image_path,
    target_size=(224, 224)
)

# Convert image to array
image_array = keras.utils.img_to_array(image)
image_array = tf.expand_dims(image_array, axis=0)

# Predict disease
predictions = model.predict(image_array, verbose=0)

predicted_index = predictions[0].argmax()
predicted_class = class_names[predicted_index]
confidence = predictions[0][predicted_index] * 100

# Display result
print("\n------ PREDICTION RESULT ------")
print("Predicted Class:", predicted_class)
print(f"Confidence: {confidence:.2f}%")
print("-------------------------------")