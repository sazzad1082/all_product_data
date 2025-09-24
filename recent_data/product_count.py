import json


def count_products_by_supplier(json_file_path, target_supplier_name):
    try:
        with open(json_file_path, "r", encoding="utf-8") as f:
            products = json.load(f)

        count = 0
        for product in products:
            supplier = product.get("supplier_name", "")
            if (
                isinstance(supplier, str)
                and supplier.strip().lower() == target_supplier_name.lower()
            ):
                count += 1

        print(f"Total products for supplier '{target_supplier_name}': {count}")

    except FileNotFoundError:
        print(f"Error: File not found: {json_file_path}")
    except json.JSONDecodeError:
        print("Error: Invalid JSON format.")
    except Exception as e:
        print(f"Unexpected error: {e}")


if __name__ == "__main__":
    json_path = "formatted_surgical_product.json"
    supplier = input("Enter the supplier name to search for: ").strip()
    count_products_by_supplier(json_path, supplier)
