import json
from collections import defaultdict

# Load JSON data from file
with open("updated_products.json", "r") as file:
    products = json.load(file)

# Group products by barcode
barcode_map = defaultdict(list)

for product in products:
    barcode = product.get("barcode")
    if barcode:
        barcode_map[barcode].append(product)

# Find products with duplicate barcode and prepare individual entries
duplicates = []

for barcode, items in barcode_map.items():
    if len(items) > 1:
        unique_keys = {
            (
                item["product_name"].strip().lower(),
                item["Sub_catagory_1"].strip().lower(),
                item["supplier_name"].strip().lower(),
                item["unit"].strip().lower(),
            )
            for item in items
        }

        if len(unique_keys) > 1:
            for item in items:
                duplicates.append(
                    {
                        "product_name": item["product_name"],
                        "Sub_catagory_1": item["Sub_catagory_1"],
                        "supplier_name": item["supplier_name"],
                        "unit": item["unit"],
                        "barcode": item["barcode"],
                        "duplicate_reason": "Same barcode used in multiple products",
                    }
                )

# Write to output file
with open("duplicate_barcodes.json", "w") as outfile:
    json.dump(duplicates, outfile, indent=4)

print("Duplicate barcode report generated in 'duplicate_barcodes.json'")
