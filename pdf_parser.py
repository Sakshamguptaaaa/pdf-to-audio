"""
pdf_parser.py
Module for parsing PDF documents page by page.
"""
import pdfplumber
import re
import logging

class PDFDocument:
    def __init__(self, file_path: str):
        self.file_path = file_path
        self.document = None
        self.num_pages = 0
        self.current_page = 0
        try:
            self.document = pdfplumber.open(file_path)
            self.num_pages = len(self.document.pages)
        except Exception as e:
            logging.error(f"Failed to open PDF: {e}")
            raise e

    def get_page_text(self, page_number: int) -> str:
        """Returns the text for a specific page."""
        if 0 <= page_number < self.num_pages:
            try:
                page = self.document.pages[page_number]
                text = page.extract_text()
                if text:
                    # Clean extra whitespaces but keep natural punctuation
                    text = re.sub(r"\s+", " ", text).strip()
                    return text
                else:
                    return "No readable text found on this page. (This might be a scanned image without text layers)."
            except Exception as e:
                logging.error(f"Error extracting text from page {page_number}: {e}")
                return f"Error extracting text: {str(e)}"
        return ""

    def get_current_page_text(self) -> str:
        return self.get_page_text(self.current_page)

    def next_page(self) -> bool:
        """Moves to the next page. Returns True if successful."""
        if self.current_page < self.num_pages - 1:
            self.current_page += 1
            return True
        return False

    def prev_page(self) -> bool:
        """Moves to previous page. Returns True if successful."""
        if self.current_page > 0:
            self.current_page -= 1
            return True
        return False

    def close(self):
        if self.document:
            self.document.close()
