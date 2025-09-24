import pandas as pd
import re
import json

# Load the Excel file
file_path = "supplier/Product list.xlsx"
df = pd.read_excel(file_path)
print("🧾 Columns:", df.columns.tolist())

df = df.fillna("")

# Define column names
barcode_col = "Barcode"
product_name_col = "productinfo"
supplier_name_col = "supplier"
cpu_col = "cost"
rpu_col = "MRP"
balance_qty_col = "Balance"
expire_date = "expiredate"
purchase_vat_col = "purchase_vat"


# Helper function to check valid barcode
# def is_valid_barcode(val):
#     return isinstance(val, str) and re.fullmatch(r"\d{3,}", val)
def is_valid_barcode(val):
    return isinstance(val, str)


result = []

for _, row in df.iterrows():
    barcode = str(row[barcode_col]).strip()
    product_name_info = str(row[product_name_col]).strip()
    supplier_name = str(row[supplier_name_col]).strip()
    if is_valid_barcode(barcode):
        cpu = float(str(row[cpu_col]).strip())
        rpu = float(str(row[rpu_col]).strip())
        qty = int(float(str(row[balance_qty_col]).strip()))
        vat = (
            float(str(row[purchase_vat_col]).strip())
            if row[purchase_vat_col] != ""
            else 17.4
        )

        # Calculate CPU without VAT
        cpu_without_vat = round(cpu / (1 + (vat / 100)), 2) if vat else round(cpu, 2)
        vat_amount = round((cpu - cpu_without_vat), 2)
        # purchase = round(cpu - vat_amount, 2)

        expire_date_value = (
            row[expire_date].date().isoformat()
            if expire_date in df.columns and pd.notnull(row[expire_date])
            else None
        )

        result.append(
            {
                "media_barcode": barcode,
                "product_name": product_name_info,
                "supplier_name": supplier_name,
                "purchase_price": round(cpu_without_vat, 2),
                "cpu": round(cpu, 2),
                "vat_amount": vat_amount,
                "product_price": round(rpu, 2),
                "balance_qty": qty,
                "purchase_vat": round(vat, 2),
                "expire_date": expire_date_value,
            }
        )

# Save to JSON
with open("stock_data_final.json", "w") as f:
    json.dump(result, f, indent=4)

print(f"✅ Extracted {len(result)} items to stock_data_final file")
