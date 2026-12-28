from app.config import CHUNK_OVERLAP, CHUNK_SIZE

# Best place to cut first: paragraph, line, sentence, word.
SEPARATORS = ("\n\n", "\n", ". ", " ")


def split_text(text, size=CHUNK_SIZE, overlap=CHUNK_OVERLAP):
    """Split into pieces of at most `size` characters, overlapping by up to `overlap`."""
    if not 0 <= overlap < size / 2:
        raise ValueError("overlap must be at least 0 and less than half of size")
    pieces = []
    start = 0
    while start < len(text):
        end = min(start + size, len(text))
        if end < len(text):
            # Only cut in the second half, so chunks never get tiny.
            for sep in SEPARATORS:
                cut = text.rfind(sep, start + size // 2, end)
                if cut != -1:
                    end = cut + len(sep)
                    break
        piece = text[start:end].strip()
        if piece:
            pieces.append(piece)
        if end == len(text):
            break
        # Step back for the overlap, then forward to the start of a word.
        next_start = end - overlap
        space = text.find(" ", next_start, end)
        start = space + 1 if overlap and space != -1 else next_start
    return pieces


def chunk_pages(pages):
    """Chunk page by page so every chunk keeps its page number for citations."""
    chunks = []
    for page in pages:
        for piece in split_text(page["text"]):
            chunks.append(
                {"page": page["page"], "chunk_index": len(chunks), "text": piece}
            )
    return chunks
