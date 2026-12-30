from pypdf import PdfReader


def chunk_pdf(pdf_file, chunk_size=100, overlap=20):
    reader = PdfReader(pdf_file)
    chunks = []

    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        words = text.split()

        for start in range(0, len(words), chunk_size - overlap):
            chunk_words = words[start:start + chunk_size]
            chunk_text = " ".join(chunk_words)

            if chunk_text.strip():
                chunks.append({
                    "text": chunk_text,
                    "page_number": page_number,
                    "chunk_id": len(chunks) + 1
                })

            if start + chunk_size >= len(words):
                break

    return chunks