import pandas as pd
import re
import json

# Load the Excel file
file_path = "supplier/biopharma.xls"
df = pd.read_excel(file_path, engine="xlrd")

# Fill missing values
df = df.fillna("")

# Use fixed column names based on your structure
barcode_col = "Barcode"
cpu_col = "CPU"
rpu_col = "Rpu"
balance_qty_col = "Stock"  # This is the Qty column


# Helper: check valid barcode
def is_valid_barcode(val):
    return isinstance(val, str) and re.fullmatch(r"\d{5,}", val)


result = []

for _, row in df.iterrows():
    barcode = str(row[barcode_col]).strip()
    if is_valid_barcode(barcode):
        cpu = float(str(row[cpu_col]).strip())
        rpu = float(str(row[rpu_col]).strip())
        qty = int(str(row[balance_qty_col]).strip())
        result.append(
            {
                "media_barcode": barcode,
                "purchase_price": round(cpu, 2),
                "product_price": round(rpu, 2),
                "balance_qty": qty,
            }
        )

# Save to JSON
with open("biopharma.json", "w") as f:
    json.dump(result, f, indent=4)

print(f"✅ Extracted {len(result)} items to json file")
