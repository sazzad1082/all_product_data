import json
import openpyxl
from openpyxl.styles import Alignment, Border, Side
from tqdm import tqdm  # progress bar

# ---------- Load JSON file ----------
with open("all_product_export_data.json", "r", encoding="utf-8") as f:
    products = json.load(f)

# ---------- Load existing workbook ----------
file_path = "no_pc_variation_product_data_v2.xlsx"
wb = openpyxl.load_workbook(file_path)
ws = wb.active  # or wb["Products"]

# ---------- Reuse styles ----------
center_align = Alignment(horizontal="center", vertical="center", wrap_text=True)
thin_border = Border(
    left=Side(style="thin"),
    right=Side(style="thin"),
    top=Side(style="thin"),
    bottom=Side(style="thin"),
)


def clean(value):
    """Return empty string if value is None, else the value itself."""
    return "" if value is None else value


# ---------- Find the starting row (append after last row) ----------
row_start = ws.max_row + 1

# ---------- Insert new data ----------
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
        for col in range(1, 11):  # product info columns (1–10)
            ws.merge_cells(
                start_row=row_start, start_column=col, end_row=row_end, end_column=col
            )
            cell = ws.cell(row=row_start, column=col)
            cell.alignment = center_align
            cell.border = thin_border

    row_start = row_end + 1

# ---------- Apply style to ALL new rows ----------
for row in ws.iter_rows(min_row=2, max_row=ws.max_row, min_col=1, max_col=20):
    for cell in row:
        cell.alignment = center_align
        cell.border = thin_border

# ---------- Save back to the same file ----------
wb.save(file_path)

print(f"\nNew products appended successfully to '{file_path}'.")
