import pandas as pd
import psycopg2
from psycopg2 import sql
import math
import json
import re


def extract_variation_unit(text):
    # Remove leading/trailing spaces
    text = text.strip()
    # Use regex to capture the word after the first number
    match = re.match(r"^\d+\s*([A-Za-z]+)", text)
    if match:
        return match.group(1)
    return None


# Configuration
EXCEL_PATH = "other_data_entry.xlsx"

# Read the Excel file
df = pd.read_excel(EXCEL_PATH)

# Print column names for debugging
print("INFO:-------------------DF Keys", df.columns.tolist())

products = []
current_product = None

for _, row in df.iterrows():
    # You can replace this with dynamic logic if needed
    import_type = "product"

    if import_type == "product":
        # Save previous product if exists
        if current_product:
            products.append(current_product)

        # Extract fields safely
        barcode = row.get("barcode")
        product_name = row.get("product_name")
        category = row.get("category")
        size = row.get("size")
        brand = row.get("brand")
        generic = row.get("generic")

        # Start new product
        current_product = {
            "mediasoft_barcode": barcode,
            "product_name": product_name,
            "dosage_form": None
            if pd.isna(category) or not str(category).strip()
            else str(category).strip(),
            "strength": None
            if pd.isna(size) or not str(size).strip()
            else str(size).strip(),
            "brand": None
            if pd.isna(brand) or not str(brand).strip()
            else str(brand).strip(),
            "manufacturer": None
            if pd.isna(brand) or not str(brand).strip()
            else str(brand).strip(),
            "generic_name_info": {"generic_name": generic if generic else None},
        }

# Don't forget to add the last product
if current_product:
    products.append(current_product)

# Save to JSON
output_file = "new_product-medicine-barcode-20250708-1354.json"
with open(output_file, "w", encoding="utf-8") as f:
    json.dump(products, f, indent=4, ensure_ascii=False)

print(f"{output_file} successfully created.")
