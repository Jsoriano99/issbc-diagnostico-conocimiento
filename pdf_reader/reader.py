"""
PDF Reader for Unified Diagnosis System

This module provides a PDF text extraction service using PyPDF2.
It extracts text content from PDF documents that can be used as context
for LLM-based diagnosis.

Key features:
- Full text extraction from PDFs
- Page-range extraction for targeted reading
- PDF metadata retrieval
- Graceful error handling (corrupted files, missing files, etc.)
- Text cleanup (whitespace normalization, line ending normalization)
"""

import os
import re
import logging
from typing import Dict, Optional

from PyPDF2 import PdfReader
from PyPDF2.errors import PdfReadError

logger = logging.getLogger(__name__)


class PDFReader:
    """
    PDF text extraction service for diagnostic context.

    Provides methods to extract text content from PDF files,
    with robust error handling and text cleanup.
    """

    @staticmethod
    def extract_text(pdf_path: str) -> str:
        """
        Extract all text from a PDF file.

        Args:
            pdf_path: Path to the PDF file.

        Returns:
            Extracted and cleaned text content. Returns empty string on error.
        """
        try:
            if not os.path.exists(pdf_path):
                logger.warning(f"PDF file not found: {pdf_path}")
                return ""

            reader = PdfReader(pdf_path)
            text_parts = []

            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(page_text)

            raw_text = "\n".join(text_parts)
            return PDFReader._clean_text(raw_text)

        except PdfReadError as e:
            logger.error(f"Error reading PDF '{pdf_path}': {e}")
            return ""
        except Exception as e:
            logger.error(f"Unexpected error extracting text from '{pdf_path}': {e}")
            return ""

    @staticmethod
    def extract_text_from_pages(pdf_path: str, start: int, end: int) -> str:
        """
        Extract text from specific pages of a PDF file.

        Args:
            pdf_path: Path to the PDF file.
            start: 1-indexed start page (inclusive).
            end: 1-indexed end page (inclusive).

        Returns:
            Extracted and cleaned text from the specified page range.
            Returns empty string on error.
        """
        try:
            if not os.path.exists(pdf_path):
                logger.warning(f"PDF file not found: {pdf_path}")
                return ""

            reader = PdfReader(pdf_path)
            total_pages = len(reader.pages)

            # Clamp to valid range
            start_idx = max(0, start - 1)
            end_idx = min(total_pages, end)

            if start_idx >= total_pages:
                logger.warning(
                    f"Start page {start} exceeds total pages ({total_pages}) in '{pdf_path}'"
                )
                return ""

            text_parts = []
            for i in range(start_idx, end_idx):
                page_text = reader.pages[i].extract_text()
                if page_text:
                    text_parts.append(page_text)

            raw_text = "\n".join(text_parts)
            return PDFReader._clean_text(raw_text)

        except PdfReadError as e:
            logger.error(f"Error reading PDF pages from '{pdf_path}': {e}")
            return ""
        except Exception as e:
            logger.error(f"Unexpected error extracting pages from '{pdf_path}': {e}")
            return ""

    @staticmethod
    def get_pdf_info(pdf_path: str) -> Dict[str, Optional[str]]:
        """
        Get metadata and information about a PDF file.

        Args:
            pdf_path: Path to the PDF file.

        Returns:
            Dictionary with keys: 'path', 'pages', 'title', 'author',
            'file_size'. Values are None if metadata is unavailable.
        """
        info = {
            "path": pdf_path,
            "pages": None,
            "title": None,
            "author": None,
            "file_size": None,
        }

        try:
            if not os.path.exists(pdf_path):
                logger.warning(f"PDF file not found: {pdf_path}")
                return info

            # File size
            info["file_size"] = os.path.getsize(pdf_path)

            reader = PdfReader(pdf_path)
            info["pages"] = len(reader.pages)

            # Metadata
            metadata = reader.metadata
            if metadata:
                info["title"] = metadata.title if metadata.title else None
                info["author"] = metadata.author if metadata.author else None

        except PdfReadError as e:
            logger.error(f"Error reading PDF info from '{pdf_path}': {e}")
        except Exception as e:
            logger.error(f"Unexpected error getting PDF info from '{pdf_path}': {e}")

        return info

    @staticmethod
    def _clean_text(text: str) -> str:
        """
        Clean and normalize extracted PDF text.

        Args:
            text: Raw extracted text from PDF.

        Returns:
            Cleaned text with normalized whitespace and line endings.
        """
        if not text:
            return ""

        # Normalize line endings
        text = text.replace("\r\n", "\n").replace("\r", "\n")

        # Remove excessive blank lines (more than 2 consecutive)
        text = re.sub(r"\n{3,}", "\n\n", text)

        # Remove trailing/leading whitespace per line
        lines = [line.strip() for line in text.split("\n")]
        text = "\n".join(lines)

        # Collapse multiple spaces into one (but preserve intentional formatting)
        text = re.sub(r"[ \t]{2,}", " ", text)

        # Remove leading/trailing whitespace from the whole text
        text = text.strip()

        return text