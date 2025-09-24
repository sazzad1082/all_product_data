import json

# Define input/output file paths
input_file = "new_product-medicine-barcode-20250708-1354.json"
output_file = "new_product_data_289.json"

# Load products from input JSON
with open(input_file, "r") as f:
    products = json.load(f)

# Transform each product
output_products = []
for product in products:
    transformed = {
        "product_name": product["product_name"],
        "image": "https://d32fnoxec4byl9.cloudfront.net/media/product_medicine/care-box-medicine-default-image.webp",
        "dosage_form": product["dosage_form"].title(),
        "strength": product["strength"],
        "mediasoft_barcode": product["mediasoft_barcode"],
        "brand": product["brand"],
        "manufacturer": product["manufacturer"],
        "generic_name_info": product.get("generic_name_info", {"generic_name": ""}),
        "variations": [],
        "local_file_path": "/home/sazzad-hossen/Desktop/product_data/medicine_images/care-box-medicine-default-image.webp",
        "barcode": None,
        "unit": product["strength"],
        "supplier_name": product["manufacturer"],
        "supplier_product_category": "Pharmacy",
        "location": "Medicare",
        "image_alt_name": "/media/product_medicine/care-box-medicine-default-image.webp",
    }

    output_products.append(transformed)

# Save transformed data
with open(output_file, "w") as f:
    json.dump(output_products, f, indent=4)

print(f"{len(output_products)} products processed and saved to '{output_file}'")
