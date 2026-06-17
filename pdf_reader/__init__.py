"""
PDF Reader Package for Unified Diagnosis System

This package provides PDF text extraction capabilities for diagnostic purposes.
Uses PyPDF2 to read PDF documents and extract their text content for LLM context.
"""

from .reader import PDFReader

__all__ = ['PDFReader']