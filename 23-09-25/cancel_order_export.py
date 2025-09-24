import json
import os
from datetime import datetime
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Side, Font, PatternFill
from tqdm import tqdm


# ---------- Helpers ----------
def format_date(value):
    if not value:
        return ""
    try:
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return dt.strftime("%d-%m-%y")
    except Exception:
        return str(value)


def clean(value, is_number=False):
    if value is None:
        return ""
    if is_number:
        try:
            return float(value)
        except:
            return value
    return str(value)


# ---------- Load JSON ----------
with open("august_all_delivered_orders.json", "r", encoding="utf-8") as f:
    orders = json.load(f)

# ---------- Create workbook ----------
wb = Workbook()
ws = wb.active
ws.title = "Cancelled Orders"

# ---------- Styles ----------
center_align = Alignment(horizontal="center", vertical="center", wrap_text=True)
thin_border = Border(
    left=Side(style="thin"),
    right=Side(style="thin"),
    top=Side(style="thin"),
    bottom=Side(style="thin"),
)
header_font = Font(bold=True, size=12)
header_fill = PatternFill(start_color="B0E0E6", end_color="B0E0E6", fill_type="solid")

# ---------- Header ----------
headers = [
    "Order ID",
    "Order Date",
    "Invoice ID",
    "Oder Source",
    "Order Status",
    "Payment",
    "Order Type",
    "Total Amount",
    "Total Price",
    "Shipping Charge",
    "Cancellation Reason",
    "Reason Type",
    "Product ID",
    "Product Name",
    "Quantity",
    "Price Per Item",
    "Cost Per Item",
]
ws.append(headers)

for col in range(1, len(headers) + 1):
    cell = ws.cell(row=1, column=col)
    cell.alignment = center_align
    cell.border = thin_border
    cell.font = header_font
    cell.fill = header_fill

# ---------- Insert data ----------
row_start = 2
for order in tqdm(orders, desc="Processing orders"):
    base_info = [
        clean(order.get("id")),
        format_date(order.get("createdAt")),
        clean(order.get("invoice_id")),
        clean(order.get("source")),
        clean(order.get("order_status")),
        clean(order.get("paymentMethod")),
        clean(order.get("order_type")),
        clean(order.get("totalAmount"), is_number=True),
        clean(order.get("totalPrice"), is_number=True),
        clean(order.get("shippingCharge"), is_number=True),
        clean(order.get("cancellation_reason")),
        clean(order.get("cancellation_reason_type")),
    ]

    items = order.get("order_item", [])
    if not items:
        ws.append(base_info + [""] * 5)
        row_end = ws.max_row
    else:
        for item in items:
            row = base_info + [
                clean(item.get("product_id")),
                clean(item.get("product_name")),
                clean(item.get("Quantity"), is_number=True),
                clean(item.get("pricePerItem"), is_number=True),
                clean(item.get("costPerItem"), is_number=True),
            ]
            ws.append(row)
        row_end = ws.max_row

        # Merge order-level info if multiple items
        if len(items) > 1:
            for col in range(1, 12):  # merge first 11 columns
                ws.merge_cells(
                    start_row=row_start,
                    start_column=col,
                    end_row=row_end,
                    end_column=col,
                )
                cell = ws.cell(row=row_start, column=col)
                cell.alignment = center_align
                cell.border = thin_border

    row_start = row_end + 1

# ---------- Style all cells ----------
for row in ws.iter_rows(min_row=2, max_row=ws.max_row, min_col=1, max_col=len(headers)):
    for cell in row:
        cell.alignment = center_align
        cell.border = thin_border

# ---------- Auto column width ----------
for col in ws.columns:
    max_length = 0
    column = col[0].column_letter
    for cell in col:
        if cell.value:
            max_length = max(max_length, len(str(cell.value)))
    ws.column_dimensions[column].width = max_length + 2

# ---------- Save with version ----------
base_name = "august_all_delivered_order__09092025"
ext = ".xlsx"
version = 1
while os.path.exists(f"{base_name}_v{version}{ext}"):
    version += 1

new_file_path = f"{base_name}_v{version}{ext}"
wb.save(new_file_path)
print(f"\n✅ Cancelled orders saved successfully to '{new_file_path}'.")
