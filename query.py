# query.py
import json, base64
from pathlib import Path
from openai import OpenAI
from index import retrieve
from dotenv import load_dotenv

load_dotenv()
client = OpenAI()

UNANSWERABLE_PHRASES = [
    "not covered", "cannot answer", "not found", "no information",
    "manual does not", "not described", "not mentioned"
]

ANSWER_SYSTEM = """You are an expert assistant for the Pharma Test PT-LT100 Leak Testing Instrument.

You will be given:
- A user's how-to question
- Retrieved pages from the manual (with their extracted text, steps, and figure descriptions)

Your task: Produce a numbered, step-by-step procedure that answers the question.

Rules:
- Each step must reference its source page number: e.g. "*(Page 12)*"
- If a step corresponds to a screenshot or figure on that page, note it: "*(Page 12, Figure: vacuum calibration menu)*"
- If the manual genuinely does not cover the question, say: "The PT-LT100 manual does not cover this procedure."
- Do NOT invent steps not present in the retrieved content.
- Keep steps concise and action-oriented.
- Output format:

**Procedure: [procedure name]**

**Step 1:** [action] *(Page X)*
**Step 2:** [action] *(Page Y, Figure: [figure description])*
...

**Note:** [any important warnings or prerequisites from the manual]
"""

def encode_image(path):
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")

def answer_question(question, top_k=6):
    print(f"\nRetrieving pages for: '{question}'")
    pages = retrieve(question, k=top_k)

    if not pages:
        return {"answer": "No relevant pages found in the manual.", "pages": []}

    # Build context for the LLM
    context_parts = []
    for p in pages:
        ctx = f"""
--- Page {p['page_num']} (relevance: {p['score']:.2f}) ---
Title: {p.get('title', 'N/A')}
Description: {p.get('description', '')}
Steps found on page: {json.dumps(p.get('steps', []))}
Figures/Screenshots: {json.dumps(p.get('figures', []))}
Keywords: {', '.join(p.get('keywords', []))}
"""
        context_parts.append(ctx)

    context = "\n".join(context_parts)

    # Include top 3 page images for vision-grounded answer
    image_messages = []
    for p in pages[:3]:
        img_path = p.get("image_path")
        if img_path and Path(img_path).exists():
            img_b64 = encode_image(img_path)
            image_messages.append({
                "type": "image_url",
                "image_url": {
                    "url": f"data:image/png;base64,{img_b64}",
                    "detail": "high"
                }
            })
            image_messages.append({
                "type": "text",
                "text": f"[Above: Page {p['page_num']}]"
            })

    user_content = [
        {"type": "text", "text": f"Question: {question}\n\nRetrieved manual context:\n{context}\n\nNow produce the illustrated step-by-step answer:"}
    ] + image_messages

    resp = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": ANSWER_SYSTEM},
            {"role": "user", "content": user_content}
        ],
        max_tokens=2000
    )

    answer_text = resp.choices[0].message.content

    return {
        "question": question,
        "answer": answer_text,
        "source_pages": [p["page_num"] for p in pages],
        "retrieved_pages": pages
    }

def format_output(result):
    print("\n" + "="*60)
    print(f"Q: {result['question']}")
    print("="*60)
    print(result["answer"])
    print(f"\n[Sources: pages {result['source_pages']}]")
    print("="*60)
