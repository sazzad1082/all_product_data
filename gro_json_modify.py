import json
import os

# --- CONFIG ---
gro_file = "gro_product_240925_v2.json"
stock_file = "stock_data_final.json"
output_base = "gro_product_updated_240925"  # base name for output JSON


# --- FUNCTION TO LOAD JSON ---
def load_json(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)


# --- FUNCTION TO SAVE JSON ---
def save_json(data, file_path):
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)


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


# --- FUNCTION TO BUILD CATEGORY RELATIONS ---
def build_category_relations(category, sub_category):
    def is_valid(value):
        return str(value).lower() not in ["", "nan", "none"]

    relations = []
    if not category:
        return relations

    root = category[0]

    # Step 1: first sub_category if valid
    if len(sub_category) > 0 and is_valid(sub_category[0]):
        relations.append((root, sub_category[0]))

    # Step 2: category[1] if exists
    if len(category) > 1:
        relations.append((root, category[1]))

    # Step 3: second sub_category if valid
    if len(sub_category) > 1 and is_valid(sub_category[1]):
        relations.append((root, sub_category[1]))

    # Step 4: category[2] if exists
    if len(category) > 2:
        relations.append((root, category[2]))

    return relations[:3]  # limit to 3


# --- LOAD JSON FILES ---
gro_data = load_json(gro_file)
stock_data = load_json(stock_file)

# --- CREATE DICT FOR STOCK DATA LOOKUP BY media_barcode ---
stock_dict = {str(item["media_barcode"]): item for item in stock_data}

# --- UPDATE GRO DATA ---
total_items = len(gro_data)
for i, item in enumerate(gro_data, start=1):
    barcode = str(item["mediasoft_barcode"])
    stock_item = stock_dict.get(barcode)

    if stock_item:
        item["cpu"] = stock_item.get("purchase_price", 0)
        item["rpu"] = stock_item.get("product_price", 0)
        item["expiry_date"] = stock_item.get("expire_date", None)
        item["purchase_vat"] = 0
        item["sales_vat"] = 0
    else:
        item["cpu"] = 0
        item["rpu"] = 0
        item["expiry_date"] = None
        item["purchase_vat"] = 0
        item["sales_vat"] = 0

    item["stock"] = 0
    if "image" in item:
        del item["image"]

    # --- Capitalize first letter of each word ---
    if "product_name" in item and isinstance(item["product_name"], str):
        item["product_name"] = item["product_name"].title()

    if "location" in item:
        if not item["location"] or str(item["location"]).lower() == "nan":
            item["location"] = "Other"
        elif isinstance(item["location"], str):
            item["location"] = item["location"].title()

    if "brand_name" in item and isinstance(item["brand_name"], str):
        item["brand_name"] = item["brand_name"].title()

    # --- Split category into list ---
    categories = []
    if "category" in item and isinstance(item["category"], str):
        categories = [c.strip() for c in item["category"].split("/") if c.strip()]
        item["category"] = categories
    elif "category" in item and isinstance(item["category"], list):
        categories = item["category"]

    # --- Split sub_category into list ---
    sub_categories = []
    if "sub_category" in item and isinstance(item["sub_category"], str):
        sub_categories = [
            c.strip() for c in item["sub_category"].split("/") if c.strip()
        ]
        item["sub_category"] = sub_categories
    elif "sub_category" in item and isinstance(item["sub_category"], list):
        sub_categories = item["sub_category"]

    # --- Build category-subcategory relations ---
    relations = build_category_relations(categories, sub_categories)

    # --- Add category_1, sub_category_1, category_2, sub_category_2, category_3, sub_category_3 ---
    for idx in range(3):
        cat_key = f"category_{idx + 1}"
        sub_key = f"sub_category_{idx + 1}"
        if idx < len(relations):
            parent, child = relations[idx]
            item[cat_key] = parent
            item[sub_key] = child
        else:
            item[cat_key] = None
            item[sub_key] = None

    print_progress_bar(i, total_items)

# --- SAVE UPDATED JSON WITH VERSIONING ---
output_file = get_next_version_file(output_base)
save_json(gro_data, output_file)

print(f"\nUpdated JSON file saved as: {output_file}")
