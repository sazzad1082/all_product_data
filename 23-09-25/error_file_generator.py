import json
import pandas as pd


def format_error(error):
    if isinstance(error, dict):
        messages = []
        for key, errs in error.items():
            if isinstance(errs, list):
                for e in errs:
                    messages.append(f"{key}: {e}")
            else:
                messages.append(f"{key}: {errs}")
        return "; ".join(messages)
    elif isinstance(error, str):
        return error
    else:
        return str(error)


# File paths (update these paths accordingly)
invalid_products_file = "invalid_upload_product.json"
all_products_file = "new_product_data_289.json"
output_file = "invalid_products_report.xlsx"

# Load JSON data
with open(invalid_products_file, "r") as f:
    invalid_data = json.load(f)

with open(all_products_file, "r") as f:
    all_products_data = json.load(f)

# Create a dictionary to quickly access full product info by product name (or barcode if preferred)
barcode_product_map = {
    str(product.get("mediasoft_barcode")): product for product in all_products_data
}

# Collect data for Excel
rows = []

for item in invalid_data:
    barcode = item.get("barcode")
    supplier_name = item.get("supplier_name")
    error = item.get("error")
    product_name = item.get("product", "")

    # Try to match from all_products_data using product name or other available keys
    matched_product = None

    for product in all_products_data:
        if product["product_name"].strip().lower() == product_name.strip().lower():
            matched_product = product
            break

    formatted_error = format_error(error)

    if matched_product:
        rows.append(
            {
                "product_name": matched_product.get("product_name"),
                "media_barcode": matched_product.get("mediasoft_barcode"),
                "supplier_name": matched_product.get("supplier_name"),
                "error": formatted_error,
            }
        )
    else:
        rows.append(
            {
                "product_name": product_name,
                "media_barcode": "Not found",
                "supplier_name": supplier_name,
                "error": formatted_error,
            }
        )

# Convert to DataFrame
df = pd.DataFrame(rows)

# Export to Excel
df.to_excel(output_file, index=False)
print(f"Invalid product report saved to: {output_file}")
