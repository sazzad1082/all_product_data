import json
import re

# File paths
input_file = "invalid_stock_update_product.json"
output_file = "invalid_stock_cleaned.json"

# Regex to remove size/weight info at the end of product_name
# Handles cases like:
# "200 GM", "200GM", "-400 GM", "1.5 LTR", "50ML", "400 GM TIN"
size_pattern = re.compile(r"[-\s]*\d+(\.\d+)?\s*(GM|ML|KG|LTR|PCS)\b.*$", re.IGNORECASE)

# Load JSON data
with open(input_file, "r", encoding="utf-8") as f:
    products = json.load(f)

# Clean product names
for product in products:
    name = product.get("product_name", "")
    cleaned_name = re.sub(size_pattern, "", name).strip()
    product["product_name"] = cleaned_name

# Save cleaned data to new file
with open(output_file, "w", encoding="utf-8") as f:
    json.dump(products, f, ensure_ascii=False, indent=4)

print(f"✅ Cleaned product names saved to {output_file}")
