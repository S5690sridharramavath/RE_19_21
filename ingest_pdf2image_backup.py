# ingest.py
import os
import json
import requests
from pathlib import Path
from pdf2image import convert_from_path

# Updated URL from your source
PDF_URL = "https://www.pharma-test.de/wp-content/uploads/2025/07/b-26-03000-pt-lt100-v11e.pdf"

PDF_PATH = "data/manual.pdf"
PAGES_DIR = "data/pages"
INDEX_PATH = "data/index.json"

def download_pdf():
    Path("data").mkdir(exist_ok=True)

    if not os.path.exists(PDF_PATH):
        print("Downloading PDF...")
        # Increased timeout to handle large manual file download smoothly
        response = requests.get(PDF_URL, timeout=120)
        response.raise_for_status()

        with open(PDF_PATH, "wb") as f:
            f.write(response.content)

        print(f"Saved PDF to {PDF_PATH}")
    else:
        print("PDF already downloaded.")

def extract_pages():
    Path(PAGES_DIR).mkdir(parents=True, exist_ok=True)

    print("Converting PDF pages to images...")
    # 150-200 DPI is generally the sweet spot for Vision models to balance speed and memory usage
    pages_img = convert_from_path(PDF_PATH, dpi=150)

    pages = []
    print(f"Found {len(pages_img)} pages")

    for i, img in enumerate(pages_img):
        img_path = os.path.join(
            PAGES_DIR,
            f"page_{i + 1:03d}.png"
        )

        img.save(img_path, "PNG")

        pages.append({
            "page_num": i + 1,
            "image_path": img_path,
            "raw_text": "",
            "description": None,
            "steps": []
        })

        print(f"Saved {img_path}")

    with open(INDEX_PATH, "w", encoding="utf-8") as f:
        json.dump(pages, f, indent=2)

    print(f"Saved metadata to {INDEX_PATH}")
    print(f"Extracted {len(pages)} pages")
    return pages

if __name__ == "__main__":
    download_pdf()
    extract_pages()