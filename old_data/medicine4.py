import requests
import re
from bs4 import BeautifulSoup
import os
import time
import pandas as pd
import random

# Directory for saving images
IMAGE_DIR = "downloaded_images"
os.makedirs(IMAGE_DIR, exist_ok=True)

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64)...",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)...",
    "Mozilla/5.0 (X11; Ubuntu; Linux x86_64)...",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 14_0 like Mac OS X)...",
    # Add more real user agents here
]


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


def clean_filename(text):
    return re.sub(r"[^\w\-_. ]", "_", text.strip())


def get_random_headers():
    return {"User-Agent": random.choice(USER_AGENTS)}


def download_image(image_url, filename, image_dir):
    try:
        if not image_url:
            return None
        response = requests.get(image_url, stream=True, timeout=10)
        response.raise_for_status()
        image_path = os.path.join(image_dir, filename)
        with open(image_path, "wb") as img_file:
            for chunk in response.iter_content(1024):
                img_file.write(chunk)
        return image_path
    except requests.exceptions.RequestException as e:
        print(f"❌ Failed to download {filename}: {e}")
        return None


def scrape_and_save_to_excel(start_id=1, end_id=100, delay=1):
    all_data = []
    IMAGE_DIR = "downloaded_images"
    os.makedirs(IMAGE_DIR, exist_ok=True)

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }

    current_id = start_id
    while current_id <= end_id:
        delay = random.uniform(5, 10)
        print(f"⏳ Waiting for {delay:.2f} seconds before fetching...")
        time.sleep(delay)

        url = f"https://medex.com.bd/brands/{current_id}/"
        print(f"🔍 Fetching product ID: {current_id}")
        try:
            response = requests.get(url, headers=get_random_headers(), timeout=10)
            if response.status_code == 404:
                print(f"❌ Product ID {current_id} not found.")
            elif response.status_code == 200:
                product_data = extract_medex_data(response.text)
                product_data["product_id"] = current_id

                # Clean filename parts
                product_name_clean = clean_filename(product_data["product_name"])
                dosage_form_clean = clean_filename(product_data["dosage_form"])
                strength_clean = clean_filename(product_data["strength"])
                molecular_formula_clean = clean_filename(
                    product_data["chemical_structure"]["molecular_formula"]
                )

                # Build filenames (for downloading only)
                product_img_filename = (
                    f"{product_name_clean}_{dosage_form_clean}_{strength_clean}.jpg"
                )
                structure_img_filename = f"{molecular_formula_clean}.jpg"

                # Save original image URLs (not file paths)
                product_data["product_image_url"] = product_data["image_url"]
                product_data["structure_image_url"] = product_data[
                    "chemical_structure"
                ]["structure_image"]

                # Download images silently
                download_image(
                    product_data["product_image_url"], product_img_filename, IMAGE_DIR
                )
                download_image(
                    product_data["structure_image_url"],
                    structure_img_filename,
                    IMAGE_DIR,
                )

                # Add molecular formula in flat field
                product_data["molecular_formula"] = product_data["chemical_structure"][
                    "molecular_formula"
                ]

                # Remove nested/extra fields
                del product_data["chemical_structure"]
                del product_data["image_url"]

                all_data.append(product_data)
                print(f"✅ Saved data and images for ID {current_id}")
            else:
                print(f"⚠️ Status {response.status_code} for ID {current_id}")
        except requests.exceptions.RequestException as e:
            print(f"❌ Error for ID {current_id}: {e}")
        time.sleep(delay)
        current_id += 1

    # Save to Excel
    df = pd.DataFrame(all_data)
    excel_filename = "medex_products.xlsx"
    df.to_excel(excel_filename, index=False)
    print(f"\n📁 All data saved to: {excel_filename}")


if __name__ == "__main__":
    scrape_and_save_to_excel(start_id=301, end_id=400)
