from tf_keras.models import load_model
import numpy as np
from PIL import Image, ImageOps

np.set_printoptions(suppress=True)

# Cargamos el modelo y las etiquetas una sola vez al encender el bot
MODEL = load_model("./keras_model.h5", compile=False)
with open("labels.txt", "r", encoding="utf-8") as f:
  CLASS_NAMES = [line.strip() for line in f.readlines()]


def get_class(image_path):
  data = np.ndarray(shape=(1, 224, 224, 3), dtype=np.float32)
  image = Image.open(image_path).convert("RGB")

  size = (224, 224)
  image = ImageOps.fit(image, size, Image.Resampling.LANCZOS)

  image_array = np.asarray(image)
  normalized_image_array = (image_array.astype(np.float32) / 127.5) - 1
  data[0] = normalized_image_array

  prediction = MODEL.predict(data)
  index = np.argmax(prediction)
  class_name = CLASS_NAMES[index]
  confidence_score = float(prediction[0][index])

  # Devuelve el nombre limpio (ej: "Minimalista") y la confianza
  return class_name[2:].strip(), confidence_score
