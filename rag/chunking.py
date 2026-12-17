
def create_chunks(pages, chunk_size=1200, overlap=200):
    """Split extracted page text into overlapping chunks."""

    chunks = []

    for page_data in pages:
        text = page_data["text"]
        start = 0
        chunk_index = 0

        while start < len(text):
            end = min(start + chunk_size, len(text))

            # Avoid cutting words in half
            if end < len(text):
                space = text.rfind(" ", start, end)
                if space > start:
                    end = space

            chunk_text = text[start:end].strip()

            if chunk_text:
                chunks.append({
                    "text": chunk_text,
                    "page": page_data["page"],
                    "source": page_data["source"],
                    "chunk_index": chunk_index
                })

            if end >= len(text):
                break

            start = max(end - overlap, start + 1)
            chunk_index += 1

    return chunks
