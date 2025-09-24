import json
import openpyxl
from tqdm import tqdm  # progress bar

# File paths
json_file = "invalid_stock_cleaned.json"  # Your JSON file
check_file = "all_non_medicare_products.json"  # Reference JSON file
excel_file = "Groceries Product Format.xlsx"  # Your existing Excel file

# Load JSON data
with open(json_file, "r", encoding="utf-8") as f:
    products = json.load(f)

with open(check_file, "r", encoding="utf-8") as f:
    check_products = json.load(f)

# Build a set of product names (case-insensitive)
existing_product_names = {
    (p.get("product_name") or "").strip().lower() for p in check_products
}

# Load workbook
wb = openpyxl.load_workbook(excel_file)
ws = wb.active  # assuming first sheet

# Find column indexes by header names
header_map = {}
for idx, cell in enumerate(ws[1], start=1):  # first row = headers
    if cell.value:
        header_map[cell.value.strip()] = idx

# Mapping JSON fields -> Excel headers
field_mapping = {
    "media_barcode": "Media Soft Barcode",
    "product_name": "Product Name",
    "supplier_name": "Supplier Name",
}

# Append new rows with progress bar
added_count = 0
for product in tqdm(products, desc="Updating Excel", unit="row"):
    product_name = (product.get("product_name") or "").strip().lower()

    # Skip if product already exists (case-insensitive)
    if product_name in existing_product_names:
        continue

    row_data = [""] * len(header_map)  # initialize with empty
    for json_field, excel_header in field_mapping.items():
        if json_field in product and excel_header in header_map:
            col_idx = header_map[excel_header] - 1
            row_data[col_idx] = product[json_field]

    ws.append(row_data)
    added_count += 1

# Save updated file (overwrite same file)
wb.save(excel_file)
print(f"✅ Excel file updated successfully! Added {added_count} new products.")
