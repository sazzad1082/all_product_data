import json
from openpyxl import Workbook

# Input JSON file
json_file = "divided_stock_update_product.json"
# Output Excel file
xlsx_file = "divided_stock_update_product.xlsx"


def json_to_excel(json_file, xlsx_file):
    # Load JSON data
    with open(json_file, "r", encoding="utf-8") as f:
        data = json.load(f)

    # Create a workbook and select active worksheet
    wb = Workbook()
    ws = wb.active
    ws.title = "Divided Stock Update"

    # Write headers from the JSON keys
    headers = list(data[0].keys())
    ws.append(headers)

    # Find index of divided_stock column
    divided_stock_index = headers.index("divided_stock")

    # Write rows
    for item in data:
        row = [item.get(h, "") for h in headers]

        # Format divided_stock with 2 decimal places
        if row[divided_stock_index] != "":
            try:
                row[divided_stock_index] = round(float(row[divided_stock_index]), 2)
            except ValueError:
                row[divided_stock_index] = row[divided_stock_index]

        ws.append(row)

    # Apply number format to divided_stock column
    col_letter = chr(65 + divided_stock_index)  # Convert index to column letter
    for cell in ws[col_letter]:
        if cell.row == 1:  # Skip header
            continue
        cell.number_format = "0.00"

    # Save the workbook
    wb.save(xlsx_file)
    print(f"✅ Excel file created with divided_stock formatted: {xlsx_file}")


if __name__ == "__main__":
    json_to_excel(json_file, xlsx_file)
