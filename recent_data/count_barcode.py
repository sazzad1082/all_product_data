import pandas as pd
import re

# Load the Excel file
df = pd.read_excel("stock_data.xls", engine="xlrd")

# Fill NaNs with empty strings
df = df.fillna("")

# Column containing barcodes
barcode_col = "Barcode"


# Define classification function
def classify_barcode(val):
    if not val or str(val).strip() == "":
        return "empty"
    if str(val).strip() == "Supplier Name:":
        return "supplier"
    val_str = str(val).strip()
    if re.fullmatch(r"\d{7,}", val_str):
        return "valid"
    return "invalid"


# Apply classification
df["barcode_status"] = df[barcode_col].apply(classify_barcode)

# Count each type
counts = df["barcode_status"].value_counts()

# Output result
print("🔍 Barcode Counts:")
print(f"✅ Valid:   {counts.get('valid', 0)}")
print(f"✅ Supplier:   {counts.get('supplier', 0)}")
print(f"⚠️ Invalid: {counts.get('invalid', 0)}")
print(f"❌ Empty:   {counts.get('empty', 0)}")
