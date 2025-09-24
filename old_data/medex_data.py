import requests
from bs4 import BeautifulSoup


def get_medex_brand_data(url):
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
    except requests.RequestException as e:
        print(f"Error fetching the URL: {e}")
        return None

    soup = BeautifulSoup(response.text, "html.parser")

    # Extract brand name
    brand_name_tag = soup.find("h1")
    brand_name = brand_name_tag.get_text(strip=True) if brand_name_tag else "N/A"

    # Extract strength and dosage form
    strength_tag = soup.find("div", class_="strength")
    strength = strength_tag.get_text(strip=True) if strength_tag else "N/A"

    # Extract manufacturer
    manufacturer_tag = soup.find("div", class_="manufacturer")
    manufacturer = manufacturer_tag.get_text(strip=True) if manufacturer_tag else "N/A"

    # Extract unit price
    price_tag = soup.find("div", class_="price")
    unit_price = price_tag.get_text(strip=True) if price_tag else "N/A"

    # Extract indications
    indications_header = soup.find("h3", string="Indications")
    indications = "N/A"
    if indications_header:
        indications_paragraph = indications_header.find_next_sibling("p")
        if indications_paragraph:
            indications = indications_paragraph.get_text(strip=True)

    # Extract pharmacology
    pharmacology_header = soup.find("h3", string="Pharmacology")
    pharmacology = "N/A"
    if pharmacology_header:
        pharmacology_paragraph = pharmacology_header.find_next_sibling("p")
        if pharmacology_paragraph:
            pharmacology = pharmacology_paragraph.get_text(strip=True)

    # Compile the extracted data into a dictionary
    brand_data = {
        "brand_name": brand_name,
        "strength": strength,
        "manufacturer": manufacturer,
        "unit_price": unit_price,
        "indications": indications,
        "pharmacology": pharmacology,
    }

    return brand_data


# Example usage
url = "https://medex.com.bd/brands/10459/"
brand_info = get_medex_brand_data(url)
print(brand_info)
