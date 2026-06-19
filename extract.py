# extract.py
import os, json, base64, time
from pathlib import Path
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
client = OpenAI()
INDEX_PATH = "data/index.json"

SYSTEM_PROMPT = """You are analyzing a page from the Pharma Test PT-LT100 Leak Testing Instrument operating manual.

For each page, extract:
1. A concise description of the page content (1-2 sentences)
2. Any procedure/how-to steps visible (numbered list if present)
3. Figure/screenshot descriptions (what UI screen or diagram is shown)
4. Section/heading title if visible
5. Keywords relevant to this page (for retrieval)

Respond in this exact JSON format:
{
  "title": "section heading or topic",
  "description": "what this page is about",
  "steps": ["step 1 text", "step 2 text", ...],
  "figures": ["description of figure/screenshot shown"],
  "keywords": ["keyword1", "keyword2", ...]
}

If the page is blank or purely decorative, return empty strings/arrays.
Be specific about UI elements, menu names, button labels visible in screenshots."""

def encode_image(path):
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")

def analyze_page(page_data):
    img_b64 = encode_image(page_data["image_path"])
    try:
        resp = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": [
                    {"type": "text", "text": f"Page {page_data['page_num']} of the PT-LT100 manual. Raw text (may be incomplete): {page_data['raw_text'][:500]}"},
                    {"type": "image_url", "image_url": {
                        "url": f"data:image/png;base64,{img_b64}",
                        "detail": "high"
                    }}
                ]}
            ],
            max_tokens=800,
            response_format={"type": "json_object"}
        )
        content = resp.choices[0].message.content
        return json.loads(content)
    except Exception as e:
        print(f"  Error on page {page_data['page_num']}: {e}")
        return {"title": "", "description": "", "steps": [], "figures": [], "keywords": []}

def run_extraction(start_page=1, end_page=None):
    with open(INDEX_PATH) as f:
        pages = json.load(f)

    end_page = end_page or len(pages)
    print(f"Analyzing pages {start_page}–{end_page} with GPT-4o vision...")

    for i, page in enumerate(pages):
        if page["page_num"] < start_page or page["page_num"] > end_page:
            continue
        if page.get("description"):  # skip already done
            continue
        print(f"  Page {page['page_num']}/{len(pages)}...", end=" ")
        result = analyze_page(page)
        pages[i].update(result)
        print(result.get("title", "—"))
        time.sleep(0.5)  # rate limit buffer

        # Save incrementally so you don't lose work
        with open(INDEX_PATH, "w") as f:
            json.dump(pages, f, indent=2)

    print("Extraction complete.")

if __name__ == "__main__":
    run_extraction()
