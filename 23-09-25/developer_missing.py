import pandas as pd
import json

# Step 1: Load JSON file
with open("invalid_product_data.json", "r") as file:
    data = json.load(file)

# Step 2: Filter where assign_to == "developer"
filtered_data = [item for item in data if item.get("assign_to") == "developer"]

# Step 3: Convert to DataFrame
df = pd.DataFrame(filtered_data)

# Step 4: Save to Excel
df.to_excel("filtered_data.xlsx", index=False)

print("Filtered data saved to filtered_data.xlsx")
