"""
OCR Service

Handles text extraction from resumes using:
- pytesseract for image files (.jpg, .png, .jpeg)
- PyMuPDF for PDF files with hybrid approach (native + OCR fallback)
"""

import pytesseract
from PIL import Image
import fitz  # PyMuPDF
from pathlib import Path
from loguru import logger


class OCRService:
    """Service for extracting text from resume files."""

    @staticmethod
    def extract_from_pdf(file_path: str) -> str:
        """
        Extract text from PDF using hybrid approach.

        First tries native text extraction for speed.
        Falls back to OCR for scanned/image-based pages.

        Args:
            file_path: Path to PDF file

        Returns:
            str: Extracted text from all pages
        """
        try:
            doc = fitz.open(file_path)
            text = ""

            for page_num, page in enumerate(doc):
                # Try native text extraction first
                page_text = page.get_text()

                # If page has little text, likely scanned - use OCR
                if len(page_text.strip()) < 50:
                    logger.info(f"Page {page_num + 1}: Low text content, using OCR fallback")
                    try:
                        # Convert page to image for OCR
                        pix = page.get_pixmap()
                        img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                        page_text = pytesseract.image_to_string(img)
                    except Exception as ocr_error:
                        logger.warning(f"OCR failed for page {page_num + 1}: {str(ocr_error)}")
                        # Keep whatever native text we got

                text += page_text + "\n"

            doc.close()
            logger.info(f"PDF extraction successful: {len(text)} characters extracted")
            return text.strip()

        except Exception as e:
            logger.error(f"PDF extraction failed: {str(e)}")
            raise ValueError(f"Failed to extract text from PDF: {str(e)}")

    @staticmethod
    def extract_from_image(file_path: str) -> str:
        """
        Extract text from image using Tesseract OCR.

        Args:
            file_path: Path to image file

        Returns:
            str: Extracted text from image
        """
        try:
            image = Image.open(file_path)
            text = pytesseract.image_to_string(image)
            logger.info(f"Image OCR successful: {len(text)} characters extracted")
            return text.strip()

        except Exception as e:
            logger.error(f"Image OCR failed: {str(e)}")
            raise ValueError(f"Failed to extract text from image: {str(e)}")

    @classmethod
    def extract_text(cls, file_path: str) -> str:
        """
        Auto-detect file type and extract text.

        Args:
            file_path: Path to resume file

        Returns:
            str: Extracted text

        Raises:
            ValueError: If file type is not supported
        """
        ext = Path(file_path).suffix.lower()

        if ext == ".pdf":
            return cls.extract_from_pdf(file_path)
        elif ext in [".png", ".jpg", ".jpeg"]:
            return cls.extract_from_image(file_path)
        else:
            raise ValueError(f"Unsupported file type: {ext}. Supported: .pdf, .png, .jpg, .jpeg")
