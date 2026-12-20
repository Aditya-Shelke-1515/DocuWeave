import io
import fitz
from PIL import Image
import pytesseract

def extract_pdf_pages(pdf_bytes: bytes) -> list[dict]:
    """Extract digital text; OCR pages with little/no extractable text."""
    pages=[]
    with fitz.open(stream=pdf_bytes, filetype="pdf") as doc:
        for number, page in enumerate(doc, start=1):
            text=page.get_text("text").strip()
            if len(text)<30:
                pix=page.get_pixmap(dpi=300, alpha=False)
                image=Image.open(io.BytesIO(pix.tobytes("png")))
                text=pytesseract.image_to_string(image).strip()
            if text: pages.append({"page_number":number,"text":text})
    return pages
