import json

# Load the JSON file
with open("report_test.json", "r") as f:
    data = json.load(f)

# Ensure data is a list of products (you can wrap it in a list if it's a single object)
if isinstance(data, dict):
    data = [data]

total_balance_quantity = 0
final_balance_quantity = 0
total_purchase_price = 0
total_product_price = 0

for product in data:
    if "product_variation" in product and product["product_variation"]:
        # Sum balance_quantity from each variation
        for variation in product["product_variation"]:
            total_balance_quantity += variation.get("balance_quantity", 0)
    else:
        # Fallback to balance_quantity directly if no variations
        total_balance_quantity += product.get("balance_quantity", 0)
    final_balance_quantity += product.get("total_balance_quantity", 0)
    total_purchase_price += round(
        product.get("total_balance_quantity", 0) * product.get("cpu_per_piece", 1), 2
    )
    total_product_price += round(
        product.get("total_balance_quantity", 0) * product.get("rpu_per_piece", 1), 2
    )

print("Total balance quantity:", total_balance_quantity)
print("Final Total balance quantity:", final_balance_quantity)
print("Total Purchase Price:", total_purchase_price)
print("Total Product Price:", total_product_price)
