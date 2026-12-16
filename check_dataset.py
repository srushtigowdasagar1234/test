import os
from PIL import Image

splits = ["train", "validation", "test"]

for split in splits:
    print(f"\n{split.upper()} DATASET")

    for crop_class in ["Wheat_Rust", "Wheat_Healthy"]:
        folder = os.path.join("data", split, crop_class)
        count = 0

        for file in os.listdir(folder):
            path = os.path.join(folder, file)

            try:
                img = Image.open(path)
                img.verify()
                count += 1
            except Exception:
                print("Invalid image:", file)

        print(crop_class, ":", count, "images")
        
