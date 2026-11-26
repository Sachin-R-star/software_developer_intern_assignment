import os
import io
import shutil
from pathlib import Path
from typing import Optional


class OCRExtractor:
    """
    Bonus: OCR fallback for scanned or image-only PDF concall documents.
    Uses pytesseract + Pillow with graceful degradation.
    """

    def __init__(self):
        self._tesseract_available = self._check_tesseract()

    def _check_tesseract(self) -> bool:
        if shutil.which("tesseract"):
            return True
        # Common Windows installation locations
        win_paths = [
            r"C:\Program Files\Tesseract-OCR\tesseract.exe",
            r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
            os.path.expandvars(r"%LOCALAPPDATA%\Tesseract-OCR\tesseract.exe"),
        ]
        for p in win_paths:
            if os.path.exists(p):
                try:
                    import pytesseract
                    pytesseract.pytesseract.tesseract_cmd = p
                    return True
                except Exception:
                    pass
        return False

    @property
    def is_available(self) -> bool:
        return self._tesseract_available

    def extract_text_from_images(self, pdf_path: Path, max_pages: int = 15) -> str:
        """
        Attempts OCR on pages of a scanned PDF using pypdf image extraction or pdf2image.
        """
        if not self._tesseract_available:
            return "[OCR Unavailable: Tesseract-OCR binary not installed on system PATH]"

        try:
            import pytesseract
            from PIL import Image
            import pypdf

            reader = pypdf.PdfReader(str(pdf_path))
            ocr_text = []

            for page_idx in range(min(len(reader.pages), max_pages)):
                page = reader.pages[page_idx]
                page_text = []

                # Extract embedded images from PDF page
                for img_file in page.images:
                    try:
                        img = Image.open(io.BytesIO(img_file.data))
                        txt = pytesseract.image_to_string(img)
                        if txt.strip():
                            page_text.append(txt.strip())
                    except Exception:
                        pass

                if page_text:
                    ocr_text.append(f"--- Page {page_idx + 1} (OCR) ---\n" + "\n".join(page_text))

            return "\n\n".join(ocr_text)
        except Exception as e:
            return f"[OCR extraction error: {e}]"
