
import fitz
from pathlib import Path


def load_pdf(pdf_path):
    """Extract text from each PDF page, preserving page numbers."""

    pdf_path = Path(pdf_path)

    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    if pdf_path.suffix.lower() != ".pdf":
        raise ValueError("Please provide a PDF file.")

    pages = []

    document = fitz.open(pdf_path)

    for page_number, page in enumerate(document, start=1):
        text = page.get_text("text").strip()

        if text:
            pages.append({
                "text": text,
                "page": page_number,
                "source": pdf_path.name
            })

    document.close()

    if not pages:
        raise ValueError(
            "No readable text found. The PDF may be scanned."
        )

    return pages
