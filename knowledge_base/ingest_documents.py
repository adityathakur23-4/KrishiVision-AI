
import json
from pathlib import Path
from pypdf import PdfReader

BASE_DIR = Path(__file__).resolve().parent
DOCS_DIR = BASE_DIR / "documents"
OUTPUT_FILE = BASE_DIR / "chunks.json"

CHUNK_SIZE = 1000
OVERLAP = 150

all_chunks = []

for pdf_path in DOCS_DIR.glob("*.pdf"):

    print(f"Reading: {pdf_path.name}")

    reader = PdfReader(str(pdf_path))

    for page_number, page in enumerate(reader.pages, start=1):

        text = page.extract_text() or ""
        text = " ".join(text.split())

        if not text:
            continue

        start = 0

        while start < len(text):

            end = start + CHUNK_SIZE
            chunk_text = text[start:end]

            if len(chunk_text.strip()) > 50:
                all_chunks.append({
                    "text": chunk_text,
                    "source": pdf_path.name,
                    "page": page_number
                })

            start += CHUNK_SIZE - OVERLAP

output = {
    "total_chunks": len(all_chunks),
    "chunks": all_chunks
}

with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
    json.dump(output, file, indent=4, ensure_ascii=False)

print("\nPDF processing completed!")
print("Total chunks:", len(all_chunks))
print("Output:", OUTPUT_FILE)
