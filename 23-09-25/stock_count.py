import json


def count_products_with_balance(json_file_path):
    with open(json_file_path, "r") as file:
        products = json.load(file)

    # Count products where balance_qty is not 0
    count = sum(1 for product in products if product.get("balance_qty", 0) != 0)

    print(f"Number of products with balance_qty > 0: {count}")


# Replace with your actual file path
count_products_with_balance("stock_data_final.json")
