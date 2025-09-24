import json
from collections import defaultdict

# Load JSON data from file
with open("formatted_surgical_product.json", "r") as f:
    data = json.load(f)

# Handle if the file is a single dict or a list
if isinstance(data, dict):
    data = [data]

# Count mediasoft_barcode occurrences
barcode_map = defaultdict(list)
for item in data:
    barcode = item.get("mediasoft_barcode")
    if barcode is not None:
        barcode_map[barcode].append(item)

# Extract duplicates
duplicates = []
for barcode, items in barcode_map.items():
    if len(items) > 1:
        for item in items:
            duplicates.append(
                {
                    "product_name": item.get("product_name"),
                    "mediasoft_barcode": item.get("mediasoft_barcode"),
                }
            )

# Save to new JSON file
with open("duplicate_osudpatro_barcodes.json", "w") as f:
    json.dump(duplicates, f, indent=4)

print(
    f"Found {len(duplicates)} duplicate products. Saved to 'duplicate_osudpatro_barcodes.json'."
)
