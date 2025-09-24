import requests
import re
from bs4 import BeautifulSoup
import os
import random


def extract_medex_data(html_content):
    """Extracts comprehensive product data from Medex product pages"""
    soup = BeautifulSoup(html_content, "html.parser")

    result = {
        # Basic Information
        "product_name": "N/A",
        "generic_name": "N/A",
        "dosage_form": "N/A",
        "strength": "N/A",
        "unit_price": "N/A",
        "pack_price": "N/A",
        "image_url": "N/A",
        "brand": "N/A",
        # Pack Size Information
        "box_size": "N/A",
        "strip_size": "N/A",
        "pack_size": "N/A",
        # Medical Information
        "indications": "N/A",
        "pharmacology": "N/A",
        "dosage_administration": "N/A",
        "interaction": "N/A",
        "contraindications": "N/A",
        "side_effects": "N/A",
        "pregnancy_lactation": "N/A",
        "precautions_warnings": "N/A",
        "special_populations": "N/A",
        "overdose_effects": "N/A",
        "therapeutic_class": "N/A",
        "storage_conditions": "N/A",
        # Chemical Structure
        "chemical_structure": {"molecular_formula": "N/A", "structure_image": "N/A"},
    }

    try:
        # Basic Information Extraction
        # Product Name and Dosage Form
        h1_tag = soup.find("h1", class_="page-heading-1-l brand")
        if h1_tag:
            brand_name = h1_tag.contents[0].strip()
            dosage_form = (
                h1_tag.find("small").get_text(strip=True)
                if h1_tag.find("small")
                else ""
            )
            result.update(
                {
                    "product_name": f"{brand_name} {dosage_form}".strip(),
                    "dosage_form": dosage_form,
                }
            )

        # Strength
        strength_div = soup.find("div", {"title": "Strength"})
        if strength_div:
            result["strength"] = strength_div.get_text(strip=True)

        # Generic Name
        generic_div = soup.find("div", {"title": "Generic Name"})
        if generic_div:
            result["generic_name"] = generic_div.find("a").get_text(strip=True)

        # Pricing Information
        price_div = soup.find("div", class_="package-container")
        if price_div:
            price_text = price_div.get_text(strip=True)

            # Unit Price
            unit_price_match = re.search(r"Unit Price:\s*([^\s(]+)", price_text)
            if "Unit Price:" in price_text:
                result["unit_price"] = (
                    price_text.split("Unit Price:")[-1].split("(")[0].strip()
                )

            # # Pack Price
            # pack_price_match = re.search(r'৳\s*([\d,.]+\.\d{2})', price_text)
            # if pack_price_match:
            #     result['pack_price'] = f"৳{pack_price_match.group(1)}"

        # Image URL
        img_tag = soup.find("img", class_="img-defer")
        if img_tag and "data-src" in img_tag.attrs:
            result["image_url"] = img_tag["data-src"]

        # Brand Information
        brand_div = soup.find("div", {"title": "Manufactured by"})
        if brand_div:
            result["brand"] = brand_div.find("a").get_text(strip=True)

        # Pack Size Information
        pack_info = soup.find("span", class_="pack-size-info")
        if pack_info:
            pack_text = pack_info.get_text(strip=True)
            match = re.search(r"\((\d+)\s*[x×]\s*(\d+)", pack_text)
            if match:
                result.update(
                    {
                        "box_size": int(match.group(1)),
                        "strip_size": int(match.group(2)),
                        "pack_size": f"{match.group(1)}x{match.group(2)}",
                    }
                )

            # Step 2: Extract the pack price from that string only
            pack_price_match = re.search(r"৳\s*([\d,.]+\.\d{2})", pack_text)
            if pack_price_match:
                result["pack_price"] = f"৳{pack_price_match.group(1)}"

        # Medical Information Sections
        def get_section_content(section_id):
            section = soup.find("div", id=section_id)
            return (
                section.find_next_sibling("div", class_="ac-body").get_text(
                    " ", strip=True
                )
                if section
                else "N/A"
            )

        medical_sections = {
            "indications": "indications",
            "pharmacology": "mode_of_action",
            "dosage_administration": "dosage",
            "interaction": "interaction",
            "contraindications": "contraindications",
            "side_effects": "side_effects",
            "pregnancy_lactation": "pregnancy_cat",
            "precautions_warnings": "precautions",
            "special_populations": "pediatric_uses",
            "overdose_effects": "overdose_effects",
            "therapeutic_class": "drug_classes",
            "storage_conditions": "storage_conditions",
        }

        for key, section_id in medical_sections.items():
            result[key] = get_section_content(section_id)

        # Chemical Structure
        compound_header = soup.find("div", id="compound_summary")
        if compound_header:
            # Get the actual content div that follows the header
            ac_body = compound_header.find_next_sibling("div", class_="ac-body")

            if ac_body:
                # Molecular Formula
                formula_td = ac_body.find(
                    "td", string=re.compile(r"Molecular\s*Formula", flags=re.IGNORECASE)
                )
                if formula_td:
                    formula_value = formula_td.find_next_sibling("td").get_text(
                        strip=True
                    )
                    result["chemical_structure"]["molecular_formula"] = formula_value

                # Structure Image
                structure_img = ac_body.find("img", class_="g-res")
                if structure_img and "src" in structure_img.attrs:
                    result["chemical_structure"]["structure_image"] = structure_img[
                        "src"
                    ]

    except Exception as e:
        print(f"Error extracting data: {str(e)}")
        result["error"] = str(e)

    return result


USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64)...",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)...",
    "Mozilla/5.0 (X11; Ubuntu; Linux x86_64)...",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 14_0 like Mac OS X)...",
    # Add more real user agents here
]


def get_random_headers():
    return {"User-Agent": random.choice(USER_AGENTS)}


# Example Usage
if __name__ == "__main__":
    # Use the correct product URL
    url = "https://medex.com.bd/brands/5/"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }

    try:
        response = requests.get(url, headers=get_random_headers(), timeout=10)
        response.raise_for_status()
        print("Data: ", response.text)
        if response.status_code == 200:
            product_data = extract_medex_data(response.text)

            # Print formatted output
            print("Product Information:")
            print("=" * 60)
            print(f"Name: {product_data['product_name']}")
            print(f"Dosage Form: {product_data['dosage_form']}")
            print(f"Strength: {product_data['strength']}")
            print(f"Generic Name: {product_data['generic_name']}")
            print(f"Brand: {product_data['brand']}")
            print(f"Image Url: {product_data['image_url']}")
            print("\nPricing Information:")
            print(f"Unit Price: {product_data['unit_price']}")
            print(
                f"Pack Size: {product_data['pack_size']} (Box: {product_data['box_size']}, Strips: {product_data['strip_size']})"
            )
            print(f"Total Pack Price: {product_data['pack_price']}")

            print("\nindications:")
            print(f"{product_data['indications']}")
            print("\npharmacology:")
            print(f"{product_data['pharmacology']}")
            print("\ndosage and administration:")
            print(f"{product_data['dosage_administration']}")
            print("\ninteraction:")
            print(f"{product_data['interaction']}")
            print("\ncontraindications:")
            print(f"{product_data['contraindications']}")
            print("\nside_effects:")
            print(f"{product_data['side_effects']}")
            print("\npregnancy_lactation:")
            print(f"{product_data['pregnancy_lactation']}")
            print("\nprecautions_warnings:")
            print(f"{product_data['precautions_warnings']}")
            print("\nspecial_populations:")
            print(f"{product_data['special_populations']}")
            print("\noverdose_effects:")
            print(f"{product_data['overdose_effects']}")
            print("\ntherapeutic_class:")
            print(f"{product_data['therapeutic_class']}")
            print("\nstorage_conditions:")
            print(f"{product_data['storage_conditions']}")

            print("\nChemical Structure:")
            print(
                f"Molecular Formula: {product_data['chemical_structure']['molecular_formula']}"
            )
            print(
                f"Structure Image: {product_data['chemical_structure']['structure_image']}"
            )

            def clean_filename(text):
                """Remove characters not allowed in filenames"""
                return re.sub(r"[^\w\-_. ]", "_", text.strip())

            # Create the directory for images
            image_dir = "downloaded_images"
            os.makedirs(image_dir, exist_ok=True)

            # Clean filename components
            product_name_clean = clean_filename(product_data["product_name"])
            dosage_form_clean = clean_filename(product_data["dosage_form"])
            strength_clean = clean_filename(product_data["strength"])
            molecular_formula_clean = clean_filename(
                product_data["chemical_structure"]["molecular_formula"]
            )

            # -------- Download Product Image --------
            product_image_url = product_data["image_url"]
            product_image_filename = (
                f"{product_name_clean}_{dosage_form_clean}_{strength_clean}.jpg"
            )
            product_image_path = os.path.join(image_dir, product_image_filename)

            try:
                img_response = requests.get(product_image_url, stream=True, timeout=10)
                img_response.raise_for_status()
                with open(product_image_path, "wb") as img_file:
                    for chunk in img_response.iter_content(1024):
                        img_file.write(chunk)
                print(f"\n✅ Product image saved as: {product_image_path}")
            except requests.exceptions.RequestException as img_err:
                print(f"❌ Failed to download product image: {img_err}")

            # -------- Download Structure Image --------
            structure_image_url = product_data["chemical_structure"]["structure_image"]
            structure_image_filename = f"{molecular_formula_clean}.jpg"
            structure_image_path = os.path.join(image_dir, structure_image_filename)

            try:
                struct_response = requests.get(
                    structure_image_url, stream=True, timeout=10
                )
                struct_response.raise_for_status()
                with open(structure_image_path, "wb") as img_file:
                    for chunk in struct_response.iter_content(1024):
                        img_file.write(chunk)
                print(f"✅ Structure image saved as: {structure_image_path}")
            except requests.exceptions.RequestException as struct_err:
                print(f"❌ Failed to download structure image: {struct_err}")

        else:
            print(f"Received non-200 status code: {response.status_code}")

    except requests.exceptions.RequestException as e:
        print(f"Request failed: {str(e)}")
    except Exception as e:
        print(f"An error occurred: {str(e)}")
