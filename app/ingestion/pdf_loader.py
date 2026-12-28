import pymupdf


def load_pdf(path):
    """Return (pages, num_pages). pages = [{'page': 1-based int, 'text': str}]."""
    pages = []
    with pymupdf.open(path) as doc:
        num_pages = len(doc)
        for number, page in enumerate(doc, start=1):
            text = page.get_text("text").strip()
            if text:
                pages.append({"page": number, "text": text})
    return pages, num_pages
