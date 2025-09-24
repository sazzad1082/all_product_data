import pandas as pd
import ast

# Read the file as plain text
with open("invalid_stock_file_data.json", "r", encoding="utf-8") as f:
    content = f.read()

# Replace single quotes with double quotes if needed (very basic fix, not always safe)
content = content.replace("'", '"')

# Parse the string as Python literal (safe version of eval)
try:
    data = ast.literal_eval(content)
except Exception as e:
    print("❌ Could not parse the file. Error:", e)
    exit(1)

# Convert to DataFrame
df = pd.DataFrame(data)

# Filter where assign_to == "store"
filtered_df = df[df["assign_to"] == "store"]

# Save to Excel
filtered_df.to_excel("filtered_invalid_products.xlsx", index=False)

print("✅ Excel file created: filtered_invalid_products.xlsx")
