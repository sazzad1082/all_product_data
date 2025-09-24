import json

# Path to your JSON file
json_file_path = "final_osudpotro_products.json"

# Read the JSON file
with open(json_file_path, "r", encoding="utf-8") as f:
    data = json.load(f)

# Loop through each product and check variation prices
for idx, product in enumerate(data):
    product_name = product.get("product_name", f"Product {idx + 1}")
    variations = product.get("variations", [])

    for variation in variations:
        price = variation.get("product_variation_price")
        try:
            float(price)  # Will raise ValueError if not a valid number
        except (TypeError, ValueError):
            print(f"Invalid price in '{product_name}':")
            print(json.dumps(variation, indent=4))
