import os
import json

# Define the directory containing images
image_directory = "medicine_images/default_image"  # change as needed

# Allowed image extensions
image_extensions = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp"}

# Get list of image file names
image_files = [
    filename
    for filename in os.listdir(image_directory)
    if os.path.isfile(os.path.join(image_directory, filename))
    and os.path.splitext(filename)[1].lower() in image_extensions
]

# Save image names to JSON file
output_file = "images_list.json"
with open(output_file, "w", encoding="utf-8") as f:
    json.dump(image_files, f, indent=4, ensure_ascii=False)

print(f"✅ Saved {len(image_files)} image names to '{output_file}'")
