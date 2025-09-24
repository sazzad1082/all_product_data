import json
import sys
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, Border, Side
from openpyxl.utils import get_column_letter


def print_progress_bar(iteration, total, length=40):
    """Simple terminal progress bar"""
    percent = f"{100 * (iteration / float(total)):.1f}"
    filled_length = int(length * iteration // total)
    bar = "█" * filled_length + "-" * (length - filled_length)
    sys.stdout.write(f"\r|{bar}| {percent}% ({iteration}/{total})")
    sys.stdout.flush()
    if iteration == total:
        print()  # new line


def json_to_excel(json_file, excel_file):
    # Load JSON data
    with open(json_file, "r", encoding="utf-8") as f:
        data = json.load(f)

    if not data:
        print("No data found in JSON.")
        return

    # Filter only rows where product_name != exist_product_name
    filtered_data = [
        row for row in data if row.get("product_name") != row.get("exist_product_name")
    ]

    if not filtered_data:
        print("No mismatched product_name and exist_product_name found.")
        return

    # Create workbook and worksheet
    wb = Workbook()
    ws = wb.active
    ws.title = "Name Mismatch"

    # Extract headers
    headers = list(filtered_data[0].keys())
    ws.append(headers)

    # Header style
    bold_font = Font(bold=True)
    center_align = Alignment(horizontal="center", vertical="center")
    thin_border = Border(
        left=Side(style="thin"),
        right=Side(style="thin"),
        top=Side(style="thin"),
        bottom=Side(style="thin"),
    )

    for col_num, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col_num, value=header)
        cell.font = bold_font
        cell.alignment = center_align
        cell.border = thin_border

    # Write data with progress bar
    total = len(filtered_data)
    for idx, row in enumerate(filtered_data, start=1):
        ws.append([row.get(h, "") for h in headers])
        print_progress_bar(idx, total)

    # Apply borders and alignment to all data cells
    for row in ws.iter_rows(
        min_row=2, max_row=ws.max_row, min_col=1, max_col=len(headers)
    ):
        for cell in row:
            cell.alignment = Alignment(vertical="center")
            cell.border = thin_border

    # Auto column width
    for col_num, header in enumerate(headers, 1):
        max_length = max(
            len(str(cell.value)) for cell in ws[get_column_letter(col_num)]
        )
        ws.column_dimensions[get_column_letter(col_num)].width = max_length + 2

    # Save file
    wb.save(excel_file)
    print(f"\nExcel file saved: {excel_file}")


if __name__ == "__main__":
    json_to_excel("barcode_exist_v2.json", "mismatched_products.xlsx")
