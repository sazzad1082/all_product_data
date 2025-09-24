import json
from collections import defaultdict

# Load JSON data from file
with open("updated_products.json", "r") as file:
    products = json.load(file)

# Grouping products
grouped_products = defaultdict(list)

for product in products:
    key = (
        product["product_name"].strip().lower(),
        product["Sub_catagory_1"].strip().lower(),
        product["supplier_name"].strip().lower(),
        product["unit"].strip().lower(),
    )
    grouped_products[key].append(product)

# Finding duplicates with reason
duplicates = []

for key, items in grouped_products.items():
    if len(items) > 1:
        barcodes = set(item["barcode"] for item in items)
        if len(barcodes) > 1:
            duplicates.append(
                {
                    "product_name": items[0]["product_name"],
                    "Sub_catagory_1": items[0]["Sub_catagory_1"],
                    "supplier_name": items[0]["supplier_name"],
                    "unit": items[0]["unit"],
                    "duplicate_reason": "Different barcodes: " + ", ".join(barcodes),
                }
            )

# Write duplicates to a JSON file
with open("duplicate.json", "w") as outfile:
    json.dump(duplicates, outfile, indent=4)

print("Duplicate report generated in 'duplicate.json'")
