import io
from PyPDF2 import PdfReader

def extract_text_from_pdf(pdf_data: bytes) -> str:
    try:
        reader = PdfReader(io.BytesIO(pdf_data))
        text = ""
        for page in reader.pages:
            text += page.extract_text()
        return text.strip()
    except Exception as e:
        print("❌ PDF parsing failed:", e)
        return ""
