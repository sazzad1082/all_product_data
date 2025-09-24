import pandas as pd
import re
import json

# Load Excel with header at row 9 (0-indexed)
file_path = "supplier/aci_limited.xls"
df = pd.read_excel(file_path, engine="xlrd", header=9)

# Print column names to verify
print("Columns:", df.columns.tolist())

# Fill missing values
df = df.fillna("")

# Adjust these if column names differ slightly (e.g., leading/trailing spaces)
barcode_col = "Barcode"
cpu_col = "CPU"
rpu_col = "Rpu"
balance_qty_col = "Balance"


# Helper: check valid barcode
def is_valid_barcode(val):
    return isinstance(val, str) and re.fullmatch(r"\d{5,}", val)


result = []

for _, row in df.iterrows():
    barcode = str(row.get(barcode_col, "")).strip()
    if is_valid_barcode(barcode):
        try:
            cpu = float(str(row[cpu_col]).strip())
            rpu = float(str(row[rpu_col]).strip())
            qty = int(float(str(row[balance_qty_col]).strip()))  # sometimes it's float
            result.append(
                {
                    "media_barcode": barcode,
                    "purchase_price": round(cpu, 2),
                    "product_price": round(rpu, 2),
                    "balance_qty": qty,
                }
            )
        except ValueError as e:
            print(f"⚠️ Skipping row due to conversion error: {e}")

# Save to JSON
with open("aci_stock_json.json", "w") as f:
    json.dump(result, f, indent=4)

print(f"✅ Extracted {len(result)} items to aci_stock_json.json")
