import json
import random

# Step 1: Read the input JSON file
with open("stock_data.json", "r", encoding="utf-8") as f:
    products = json.load(f)

# Step 2: Simplify each product with additional variation fields
simplified_products = []
for product in products:
    simplified = {
        "barcode": product.get("barcode"),
        "location": product.get("location"),
        "product_search_tag": product.get("product_search_tag"),
        "purchase_price": round(random.uniform(40.0, 60.0), 2),
        "product_price": round(random.uniform(65.0, 85.0), 2),
        "product_stock": random.randint(10, 200),
        "require_prescription": "no",
    }
    simplified_products.append(simplified)

# Step 3: Write the simplified data to a new JSON file
with open("simplified_products.json", "w", encoding="utf-8") as f:
    json.dump(simplified_products, f, indent=4)

print("Data simplified and saved to 'simplified_products.json'")
