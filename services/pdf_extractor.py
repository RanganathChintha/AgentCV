from __future__ import annotations

import fitz

def extract_text_from_pdf(pdf_path: str) -> str:
    """
    Extracts text from a PDF, ordering the text blocks spatially 
    (y-coordinate then x-coordinate) to better handle multi-column layouts.
    """
    pages: list[str] = []

    with fitz.open(pdf_path) as document:
        for page in document:
            # get_text("blocks") returns a list of tuples:
            # (x0, y0, x1, y1, "lines in block", block_no, block_type)
            blocks = page.get_text("blocks")
            
            # Filter for text blocks (block_type == 0) and sort by y0, then x0
            text_blocks = [b for b in blocks if b[6] == 0]
            text_blocks.sort(key=lambda b: (b[1], b[0]))
            
            page_text = "\n".join(b[4].strip() for b in text_blocks if b[4].strip())
            pages.append(page_text)

    return "\n\n".join(pages)
