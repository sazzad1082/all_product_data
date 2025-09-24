import pandas as pd
import json
import os
from datetime import datetime

# --- CONFIG ---
input_file = "groceries_product_data_240925.xlsx"
output_base = "gro_product_240925"


# --- FUNCTION TO GET NEXT VERSION FILE ---
def get_next_version_file(base_name):
    version = 1
    while os.path.exists(f"{base_name}_v{version}.json"):
        version += 1
    return f"{base_name}_v{version}.json"


# --- FUNCTION TO PRINT PROGRESS BAR ---
def print_progress_bar(iteration, total, length=40):
    percent = f"{100 * (iteration / float(total)):.1f}"
    filled_length = int(length * iteration // total)
    bar = "█" * filled_length + "-" * (length - filled_length)
    print(f"\rProgress |{bar}| {percent}% Complete", end="\r")
    if iteration == total:
        print()


# --- READ EXCEL ---
df = pd.read_excel(input_file)


# --- CONVERT ALL DATETIME TO STRING ---
def convert_datetime(obj):
    if isinstance(obj, (datetime, pd.Timestamp)):
        return obj.strftime("%Y-%m-%d")
    return obj


df = df.applymap(convert_datetime)

# --- CONVERT TO JSON WITH PROGRESS ---
records = []
total_rows = len(df)
for i, row in df.iterrows():
    records.append(row.to_dict())
    print_progress_bar(i + 1, total_rows)

# --- SAVE JSON ---
output_file = get_next_version_file(output_base)
with open(output_file, "w", encoding="utf-8") as f:
    json.dump(records, f, ensure_ascii=False, indent=4)

print(f"\nJSON file saved as: {output_file}")
