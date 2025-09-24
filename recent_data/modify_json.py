import json
import pandas as pd

# Load Excel files
sub_category_df = pd.read_excel("sub_category.xlsx")
supplier_df = pd.read_excel("supplier.xlsx")

# Create mapping dictionaries
sub_to_category_map = dict(
    zip(sub_category_df["sub_category_name"], sub_category_df["category_name"])
)

supplier_id_to_name = dict(
    zip(supplier_df["supplier_id"], supplier_df["supplier_name"])
)

supplier_id_to_product_category = dict(
    zip(supplier_df["supplier_id"], supplier_df["product_category"])
)

# Load JSON data
with open("pos-products-finals.json", "r", encoding="utf-8") as f:
    products = json.load(f)

# Update each product
for product in products:
    sub_cat = product.get("Sub_catagory_1")
    category_name = sub_to_category_map.get(sub_cat)

    supplier_id = product.get("supplier_name")
    supplier_name = supplier_id_to_name.get(supplier_id)
    supplier_product_category = supplier_id_to_product_category.get(supplier_id)

    if supplier_name or category_name:
        # Reconstruct product with fields in proper order
        new_product = {}
        for key, value in product.items():
            if key == "supplier_name":
                new_product[key] = supplier_name
                new_product["supplier_product_category"] = supplier_product_category
            elif key == "Sub_catagory_1":
                new_product[key] = value
                if category_name:
                    new_product["category_name"] = category_name
            else:
                new_product[key] = value

        product.clear()
        product.update(new_product)

    else:
        print(f"[WARNING] No supplier found for supplier_id: {supplier_id}")

    if not category_name:
        print(f"[WARNING] No category found for sub-category: {sub_cat}")

# Save updated JSON
with open("updated_products.json", "w", encoding="utf-8") as f:
    json.dump(products, f, indent=4, ensure_ascii=False)

print("Updated JSON saved to 'updated_products.json'")
