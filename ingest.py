import os
import pypdfium2 as pdfium

PDF_PATH = "data/manual.pdf"
OUT_DIR = "data/pages"

def extract_pages():
os.makedirs(OUT_DIR, exist_ok=True)

```
pdf = pdfium.PdfDocument(PDF_PATH)

print(f"Found {len(pdf)} pages")

for i in range(len(pdf)):
    page = pdf[i]

    bitmap = page.render(scale=2)

    image = bitmap.to_pil()

    output_file = os.path.join(
        OUT_DIR,
        f"page_{i+1:03}.png"
    )

    image.save(output_file)

    print(f"Saved {output_file}")

print("Done")
```

if **name** == "**main**":
extract_pages()
