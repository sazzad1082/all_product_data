import json
import openpyxl
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Side, Font, PatternFill
from tqdm import tqdm  # progress bar
import os

# ---------- Load JSON file ----------
with open("all_product_export_data.json", "r", encoding="utf-8") as f:
    products = json.load(f)

# ---------- Create a new workbook ----------
wb = Workbook()
ws = wb.active
ws.title = "Products"

# ---------- Reuse styles ----------
center_align = Alignment(
    horizontal="center", vertical="center", wrap_text=False
)  # no wrap
thin_border = Border(
    left=Side(style="thin"),
    right=Side(style="thin"),
    top=Side(style="thin"),
    bottom=Side(style="thin"),
)
header_font = Font(bold=True, size=12)
header_fill = PatternFill(
    start_color="B0E0E6", end_color="B0E0E6", fill_type="solid"
)  # light blue


def clean(value):
    """Return empty string if value is None, else the value itself."""
    return "" if value is None else str(value)  # convert to string for measuring width


# ---------- Add header row ----------
headers = [
    "Product ID",
    "Product Name",
    "Barcode",
    "Media Barcode",
    "Supplier ID",
    "Supplier Name",
    "Sub Category",
    "Category",
    "Generic Name",
    "Product Location",
    "Product Type",
    "Style & Size",
    "Brand Name",
    "Pack Size",
    "Variation ID",
    "Variation Name",
    "Qty in Pcs",
    "Batch Name",
    "Purchase Price",
    "Purchase VAT",
    "Product Price",
    "Sale VAT",
    "Expire Date",
    "Stock",
]
ws.append(headers)

# ---------- Style header ----------
for col in range(1, len(headers) + 1):
    cell = ws.cell(row=1, column=col)
    cell.alignment = center_align
    cell.border = thin_border
    cell.font = header_font
    cell.fill = header_fill

# ---------- Insert new data ----------
row_start = 2  # after header
for product in tqdm(products, desc="Appending products", unit="product"):
    base_info = [
        clean(product.get("id")),
        clean(product.get("product_name")),
        clean(product.get("barcode")),
        clean(product.get("media_barcode")),
        clean(product.get("supplier_id")),
        clean(product.get("supplier_name")),
        clean(product.get("sub_category")),
        clean(product.get("category")),
        clean(product.get("generic_name")),
        clean(product.get("product_location")),
        clean(product.get("product_type")),
        clean(product.get("unit")),
        clean(product.get("brand_info")),
        clean(product.get("pack_size")),
    ]

    variations = product.get("variations", [])
    if variations:
        for variation in variations:
            row = base_info + [
                clean(variation.get("id")),
                clean(variation.get("variation_name")),
                clean(variation.get("qty_in_pcs")),
                clean(variation.get("batch_name")),
                clean(variation.get("purchase_price")),
                clean(variation.get("purchase_vat")),
                clean(variation.get("product_price")),
                clean(variation.get("sale_vat")),
                clean(variation.get("expire_date")),
                clean(variation.get("stock")),
            ]
            ws.append(row)
    else:
        ws.append(base_info + [""] * 10)

    row_end = ws.max_row

    # Merge product-level cells if multiple variation rows exist
    if row_end > row_start:
        for col in range(1, 15):  # product info columns
            ws.merge_cells(
                start_row=row_start, start_column=col, end_row=row_end, end_column=col
            )
            cell = ws.cell(row=row_start, column=col)
            cell.alignment = center_align
            cell.border = thin_border

    row_start = row_end + 1

# ---------- Apply style to ALL new rows ----------
for row in ws.iter_rows(min_row=2, max_row=ws.max_row, min_col=1, max_col=len(headers)):
    for cell in row:
        cell.alignment = center_align
        cell.border = thin_border

# ---------- Auto-adjust column widths ----------
for col in ws.columns:
    max_length = 0
    column = col[0].column_letter  # Get the column name
    for cell in col:
        try:
            if cell.value:
                max_length = max(max_length, len(str(cell.value)))
        except:
            pass
    adjusted_width = max_length + 2  # Add some padding
    ws.column_dimensions[column].width = adjusted_width

# ---------- Automatically generate new versioned filename ----------
base_name = "all_production_product_data"
ext = ".xlsx"
version = 1
while os.path.exists(f"{base_name}_v{version}{ext}"):
    version += 1

new_file_path = f"{base_name}_v{version}{ext}"
wb.save(new_file_path)

print(f"\nNew products saved successfully to '{new_file_path}'.")
