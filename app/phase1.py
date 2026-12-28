import pymupdf # this is the PyMuPDF library

PDF_PATH = r"D:\\Documind\\storage\\Codex_Workshop_Pre-Workshop_Checklist.pdf"


def load_pages(path):
    doc = pymupdf.open(path)
    pages = []
    for number, page in enumerate(doc, start=1):
        text = page.get_text().strip()
        pages.append({"page_no": number, "text": text})
    return pages


def chunk_pages(pages, size=300, overlap=50):
    chunks = []
    for page in pages:
        words = page["text"].split()
        start = 0
        while start < len(words):
            piece = words[start:start + size]
            chunks.append({"page_no": page["page_no"], "text": " ".join(piece)})
            if start + size >= len(words):
                break
            start += size - overlap
    return chunks


if __name__ == "__main__":
    pages = load_pages(PDF_PATH)
    chunks = chunk_pages(pages)
    print("pages:", len(pages), "| chunks:", len(chunks))
    print("empty pages:", sum(1 for p in pages if not p["text"]))
    print("--- chunk 1, page", chunks[0]["page_no"], "---")
    print(chunks[0]["text"])