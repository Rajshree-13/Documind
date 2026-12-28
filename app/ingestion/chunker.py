from app.config import CHUNK_OVERLAP, CHUNK_SIZE

from langchain_text_splitters import RecursiveCharacterTextSplitter
from app.config import CHUNK_OVERLAP, CHUNK_SIZE

def split_text(text, size=CHUNK_SIZE, overlap=CHUNK_OVERLAP):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=size,
        chunk_overlap=overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
        keep_separator="end",
    )
    return splitter.split_text(text)





def chunk_pages(pages):
    """Chunk page by page so every chunk keeps its page number for citations."""
    chunks = []
    for page in pages:
        for piece in split_text(page["text"]):
            chunks.append(
                {"page": page["page"], "chunk_index": len(chunks), "text": piece}
            )
    return chunks
