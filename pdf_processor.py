"""
PDF text extraction and processing utilities.
Handles extraction from PDF files and text preprocessing.
"""

import PyPDF2
import pdfplumber
import os
from typing import Tuple, List, Dict
from concurrent.futures import ThreadPoolExecutor, as_completed
import re


class PDFProcessor:
    """Handles PDF file processing and text extraction."""
    
    MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
    
    @staticmethod
    def validate_pdf(file_obj) -> Tuple[bool, str]:
        """
        Validate if the uploaded file is a valid PDF.
        
        Args:
            file_obj: File object from Streamlit upload
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        try:
            # Check file size
            file_obj.seek(0, 2)  # Seek to end
            file_size = file_obj.tell()
            file_obj.seek(0)  # Reset to start
            
            if file_size > PDFProcessor.MAX_FILE_SIZE:
                return False, f"File size exceeds 10MB limit. Current size: {file_size / (1024*1024):.2f}MB"
            
            # Check if it's a valid PDF
            try:
                pdf_reader = PyPDF2.PdfReader(file_obj)
                file_obj.seek(0)
                if len(pdf_reader.pages) == 0:
                    return False, "PDF file appears to be empty (no pages found)"
                return True, ""
            except Exception as e:
                return False, f"Invalid PDF file: {str(e)}"
                
        except Exception as e:
            return False, f"Error validating file: {str(e)}"
    
    @staticmethod
    def extract_text(file_obj, use_pdfplumber: bool = True) -> Tuple[str, dict]:
        """
        Extract text from PDF file.
        
        Args:
            file_obj: File object from Streamlit upload
            use_pdfplumber: Whether to use pdfplumber (more accurate) or PyPDF2
            
        Returns:
            Tuple of (extracted_text, metadata_dict)
        """
        file_obj.seek(0)
        
        try:
            if use_pdfplumber:
                # First try pdfplumber (more accurate but may fail on malformed PDFs)
                try:
                    text, pages = PDFProcessor._extract_with_pdfplumber(file_obj)
                except Exception:
                    # Reset and fall back to PyPDF2 for robustness
                    file_obj.seek(0)
                    text, pages = PDFProcessor._extract_with_pypdf2(file_obj)
            else:
                text, pages = PDFProcessor._extract_with_pypdf2(file_obj)
            
            metadata = {'pages': pages}
            return text, metadata
        except Exception as e:
            raise Exception(f"Error extracting text from PDF: {str(e)}")
    
    @staticmethod
    def _extract_with_pdfplumber(file_obj) -> Tuple[str, int]:
        """Extract text using pdfplumber (more accurate)."""
        with pdfplumber.open(file_obj) as pdf:
            num_pages = len(pdf.pages)
            
            # Use parallel extraction for multiple pages
            if num_pages > 1:
                def extract_page(page_data):
                    """Extract text from a single page."""
                    page_num, page = page_data
                    page_text = page.extract_text()
                    if page_text:
                        return f"\n--- Page {page_num} ---\n{page_text}"
                    return ""
                
                # Extract pages in parallel
                with ThreadPoolExecutor(max_workers=min(4, num_pages)) as executor:
                    page_data = [(i+1, pdf.pages[i]) for i in range(num_pages)]
                    futures = {executor.submit(extract_page, data): data[0] 
                              for data in page_data}
                    
                    # Collect results in order
                    page_texts = {}
                    for future in as_completed(futures):
                        page_num = futures[future]
                        page_texts[page_num] = future.result()
                    
                    # Combine in page order
                    text = "".join(page_texts[i] for i in sorted(page_texts.keys()))
            else:
                # Single page - no need for parallel processing
                text = ""
                for page_num, page in enumerate(pdf.pages, 1):
                    page_text = page.extract_text()
                    if page_text:
                        text += f"\n--- Page {page_num} ---\n{page_text}"
            
            return text, num_pages
    
    @staticmethod
    def _extract_with_pypdf2(file_obj) -> Tuple[str, int]:
        """Extract text using PyPDF2 (fallback)."""
        pdf_reader = PyPDF2.PdfReader(file_obj)
        text = ""
        for page_num, page in enumerate(pdf_reader.pages, 1):
            page_text = page.extract_text()
            if page_text:
                text += f"\n--- Page {page_num} ---\n{page_text}"
        return text, len(pdf_reader.pages)
    
    @staticmethod
    def clean_text(text: str) -> str:
        """
        Clean extracted text by removing extra whitespace and artifacts.
        Optimized for performance.
        
        Args:
            text: Raw extracted text
            
        Returns:
            Cleaned text
        """
        if not text:
            return ""
        
        # Use regex for faster processing (more efficient than multiple splits)
        # Remove multiple whitespace characters (spaces, tabs, newlines)
        text = re.sub(r'\s+', ' ', text)
        # Remove leading/trailing whitespace
        text = text.strip()
        # Preserve intentional line breaks (page markers)
        text = re.sub(r'--- Page \d+ ---', r'\n\g<0>\n', text)
        # Clean up multiple consecutive newlines
        text = re.sub(r'\n{3,}', '\n\n', text)
        
        return text
    
    @staticmethod
    def chunk_text(text: str, chunk_size: int = 512, overlap: int = 50) -> List[str]:
        """
        Split text into overlapping chunks for processing.
        
        Args:
            text: Full text to split
            chunk_size: Size of each chunk in characters
            overlap: Number of overlapping characters between chunks
            
        Returns:
            List of text chunks
        """
        chunks = []
        start = 0
        
        while start < len(text):
            end = min(start + chunk_size, len(text))
            chunks.append(text[start:end])
            start = end - overlap
            
        return [chunk for chunk in chunks if chunk.strip()]
    
    @staticmethod
    def get_text_stats(text: str) -> dict:
        """
        Get statistics about the extracted text.
        Optimized for performance.
        
        Args:
            text: Text to analyze
            
        Returns:
            Dictionary with text statistics
        """
        if not text:
            return {
                'character_count': 0,
                'word_count': 0,
                'sentence_count': 0,
                'average_word_length': 0,
                'estimated_reading_time_minutes': 0
            }
        
        # Use regex for faster sentence counting
        words = text.split()
        # Count sentences more efficiently
        sentence_count = len(re.findall(r'[.!?]+', text))
        if not sentence_count:
            sentence_count = 1 if text.strip() else 0
        
        word_count = len(words)
        char_count = len(text)
        
        return {
            'character_count': char_count,
            'word_count': word_count,
            'sentence_count': sentence_count,
            'average_word_length': sum(len(w) for w in words) / word_count if word_count > 0 else 0,
            'estimated_reading_time_minutes': word_count // 200  # Average 200 words per minute
        }
