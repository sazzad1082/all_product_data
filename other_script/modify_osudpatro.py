import json
import re
import os
import requests
import inflect

p = inflect.engine()


def extract_qty(variation_name):
    match = re.search(r"(\d+)\s*Pcs?", variation_name, re.IGNORECASE)
    return int(match.group(1)) if match else 1


# Create folder for saving images
image_folder = "medicine_images"
os.makedirs(image_folder, exist_ok=True)

# Load input products
with open("final_osudpotro_products-20250703-3.json", "r", encoding="utf-8") as f:
    products = json.load(f)

for product in products:
    # === Image download and local path ===
    original_image_name = product["image"]
    image_url = f"{original_image_name}"

    try:
        response = requests.get(image_url, timeout=10)
        if response.status_code == 200:
            # Detect extension from Content-Type
            content_type = response.headers.get("Content-Type", "").lower()
            extension_map = {
                "image/webp": ".webp",
                "image/jpeg": ".jpg",
                "image/jpg": ".jpg",
                "image/png": ".png",
            }
            extension = extension_map.get(content_type, "")

            # If no extension, try to add one
            filename = os.path.basename(original_image_name)
            if not os.path.splitext(filename)[1] and extension:
                filename += extension

            # Define local file path
            local_image_path = os.path.join(image_folder, filename)

            # Save image locally
            local_image_path = os.path.join(image_folder, filename)
            with open(local_image_path, "wb") as img_file:
                img_file.write(response.content)

            product["image"] = (
                f"https://carebox-dev-local.s3.amazonaws.com/media/product_medicine/{filename}"  # update image path
            )
            # ✅ Store local file path (relative or absolute)
            product["local_file_path"] = (
                f"/home/sazzad-hossen/Desktop/product_data/{local_image_path}"
            )
        else:
            print(
                f"[WARNING] Failed to download image: {image_url} — Status: {response.status_code}"
            )
            product["image"] = None
    except Exception as e:
        print(f"[ERROR] Exception while downloading image: {image_url} — {e}")
        product["image"] = None

    # === Add/update fields ===
    product["barcode"] = None
    product["mediasoft_barcode"] = product.get("mediasoft_barcode") or None
    product["unit"] = product.get("strength", None)
    product["supplier_name"] = product.get("brand", None)
    product["supplier_product_category"] = "Pharmacy"
    product["location"] = "Medicare"
    product["image_alt_name"] = f"media/product_medicine/{filename}"

    # === Convert generic_name_info list to dict ===
    if (
        isinstance(product.get("generic_name_info"), list)
        and product["generic_name_info"]
    ):
        product["generic_name_info"] = {"generic_name": product["generic_name_info"][0]}

    # === Convert variations ===
    new_variations = []
    default_exists = False
    lowest_qty_index = None
    lowest_qty_value = float("inf")
    for idx, var in enumerate(product.get("variations", [])):
        variation_name = var.get("product_variation_name", "")

        # ✅ Extract first unit right after first number
        match = re.search(r"\b\d+\s+([A-Za-z]+)", variation_name)
        if match:
            raw_unit = match.group(1)
            singular_unit = p.singular_noun(raw_unit) or raw_unit
            normalized_unit = singular_unit.title()  # e.g., 'Pcs' -> 'Pc'
            units = [normalized_unit]
        else:
            units = []

        qty = var.get("qty_in_pcs", 0)
        if qty < lowest_qty_value:
            lowest_qty_value = qty
            lowest_qty_index = idx

        is_default = var.get("product_variation_is_default")
        if is_default:
            default_exists = True

        new_var = {
            "product_variation_name": variation_name,
            "variation_attribute_value": units,
            "product_variation_price": var.get("product_variation_price"),
            "qty_in_pcs": var.get("qty_in_pcs", 0),
        }

        # Add only if present
        if var.get("product_variation_is_default") is not None:
            new_var["product_variation_is_default"] = var.get(
                "product_variation_is_default"
            )

        new_variations.append(new_var)

    # ✅ Set default if none exists
    if not default_exists and lowest_qty_index is not None:
        new_variations[lowest_qty_index]["product_variation_is_default"] = 1

    product["variations"] = new_variations

# Save updated products
with open("final_updated_osudpatro2.json", "w", encoding="utf-8") as f:
    json.dump(products, f, indent=4, ensure_ascii=False)

print("✅ Updated JSON saved to 'final_updated_osudpatro.json'")
print("✅ Images downloaded to 'medicine_images/'")
