import json
from urllib.parse import urlparse

# Path to your input JSON file
input_file_path = "osudpatro_product_2.json"

# Load JSON dataosudpotro_products.json
with open(input_file_path, "r") as file:
    data = json.load(file)

# If the file contains a list of products, iterate through them
if isinstance(data, list):
    for product in data:
        if "image_alt_name" in product and product["image_alt_name"]:
            parsed_url = urlparse(product["image_alt_name"])
            product["image_alt_name"] = parsed_url.path
else:
    # Single product object
    if "image_alt_name" in data and data["image_alt_name"]:
        parsed_url = urlparse(data["image_alt_name"])
        data["image_alt_name"] = parsed_url.path

# Optional: Save back to file
with open("updated_osudpatro_product_2.json", "w") as file:
    json.dump(data, file, indent=4)

print("Updated 'image_alt_name' successfully.")
