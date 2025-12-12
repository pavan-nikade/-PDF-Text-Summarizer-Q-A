"""
Unit tests for PDF Summarizer & Q&A Generator components.
Run with: pytest tests/ or python -m unittest discover
"""

import unittest
from unittest.mock import Mock, patch, MagicMock
import sys
from pathlib import Path
import io


# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.pdf_processor import PDFProcessor
from utils.helpers import TextFormatter, ValidationHelper


class TestPDFProcessor(unittest.TestCase):
    """Test PDF processor functionality."""
    
    def test_validate_pdf_empty_file(self):
        """Test validation of empty PDF."""
        empty_file = io.BytesIO(b"")
        is_valid, error = PDFProcessor.validate_pdf(empty_file)
        self.assertFalse(is_valid)
        self.assertIn("empty", error.lower())
    
    def test_validate_pdf_too_large(self):
        """Test validation of oversized file."""
        large_file = io.BytesIO(b"x" * (11 * 1024 * 1024))
        is_valid, error = PDFProcessor.validate_pdf(large_file)
        self.assertFalse(is_valid)
        self.assertIn("exceeds", error.lower())
    
    def test_clean_text_removes_extra_spaces(self):
        """Test text cleaning removes extra spaces."""
        dirty_text = "This   is  a    test  with   extra     spaces"
        clean_text = PDFProcessor.clean_text(dirty_text)
        self.assertNotIn("   ", clean_text)
        self.assertEqual(clean_text, "This is a test with extra spaces")
    
    def test_clean_text_removes_extra_newlines(self):
        """Test text cleaning removes extra newlines."""
        dirty_text = "Line 1\n\n\nLine 2\n\n\nLine 3"
        clean_text = PDFProcessor.clean_text(dirty_text)
        self.assertNotIn("\n\n", clean_text)
    
    def test_chunk_text_creates_chunks(self):
        """Test text chunking creates appropriate chunks."""
        text = "This is a test sentence. " * 50  # Repeat to create longer text
        chunks = PDFProcessor.chunk_text(text, chunk_size=100, overlap=10)
        
        self.assertGreater(len(chunks), 1)
        for chunk in chunks:
            self.assertLessEqual(len(chunk), 120)  # Allow some margin
    
    def test_chunk_text_empty_input(self):
        """Test chunking with empty text."""
        chunks = PDFProcessor.chunk_text("")
        self.assertEqual(len(chunks), 0)
    
    def test_get_text_stats(self):
        """Test text statistics calculation."""
        text = "This is a test. This is another test. And one more test."
        stats = PDFProcessor.get_text_stats(text)
        
        self.assertIn('character_count', stats)
        self.assertIn('word_count', stats)
        self.assertIn('sentence_count', stats)
        self.assertGreater(stats['word_count'], 0)
        self.assertEqual(stats['word_count'], 10)


class TestTextFormatter(unittest.TestCase):
    """Test text formatting utilities."""
    
    def test_format_word_count(self):
        """Test word count formatting."""
        result = TextFormatter.format_word_count(1000)
        self.assertEqual(result, "1,000 words")
    
    def test_format_reading_time(self):
        """Test reading time calculation."""
        # 200 words = 1 minute
        result = TextFormatter.format_reading_time(200)
        self.assertIn("1 minute", result)
    
    def test_format_reading_time_less_than_minute(self):
        """Test reading time less than 1 minute."""
        result = TextFormatter.format_reading_time(100)
        self.assertIn("Less than 1 minute", result)
    
    def test_truncate_text(self):
        """Test text truncation."""
        long_text = "A" * 200
        truncated = TextFormatter.truncate_text(long_text, max_length=100)
        self.assertLess(len(truncated), len(long_text))
        self.assertTrue(truncated.endswith("..."))
    
    def test_truncate_text_short_input(self):
        """Test truncation with short text."""
        short_text = "Short text"
        truncated = TextFormatter.truncate_text(short_text, max_length=100)
        self.assertEqual(truncated, short_text)


class TestValidationHelper(unittest.TestCase):
    """Test validation utilities."""
    
    def test_validate_question_empty(self):
        """Test validation of empty question."""
        is_valid, error = ValidationHelper.validate_question("")
        self.assertFalse(is_valid)
    
    def test_validate_question_too_short(self):
        """Test validation of too-short question."""
        is_valid, error = ValidationHelper.validate_question("Hi")
        self.assertFalse(is_valid)
    
    def test_validate_question_too_long(self):
        """Test validation of too-long question."""
        is_valid, error = ValidationHelper.validate_question("A" * 600)
        self.assertFalse(is_valid)
    
    def test_validate_question_valid(self):
        """Test validation of valid question."""
        is_valid, error = ValidationHelper.validate_question("What is this document about?")
        self.assertTrue(is_valid)
        self.assertEqual(error, "")
    
    def test_validate_summary_length(self):
        """Test summary length validation."""
        self.assertTrue(ValidationHelper.validate_summary_length('short'))
        self.assertTrue(ValidationHelper.validate_summary_length('medium'))
        self.assertTrue(ValidationHelper.validate_summary_length('long'))
        self.assertFalse(ValidationHelper.validate_summary_length('invalid'))


class TestIntegration(unittest.TestCase):
    """Integration tests."""
    
    def test_pipeline_text_processing(self):
        """Test complete text processing pipeline."""
        # Create sample text
        sample_text = """
        This is a sample document for testing.
        It contains multiple sentences.
        Each sentence is important for the test.
        The text needs to be processed properly.
        """
        
        # Clean text
        cleaned = PDFProcessor.clean_text(sample_text)
        self.assertGreater(len(cleaned), 0)
        
        # Get stats
        stats = PDFProcessor.get_text_stats(cleaned)
        self.assertGreater(stats['word_count'], 0)
        
        # Chunk text
        chunks = PDFProcessor.chunk_text(cleaned)
        self.assertGreater(len(chunks), 0)


class TestEdgeCases(unittest.TestCase):
    """Test edge cases and error conditions."""
    
    def test_special_characters_in_text(self):
        """Test handling of special characters."""
        text = "Hello! @#$%^&*() World?"
        cleaned = PDFProcessor.clean_text(text)
        self.assertEqual(cleaned, text)
    
    def test_unicode_characters(self):
        """Test handling of unicode characters."""
        text = "Hello 世界 مرحبا мир"
        cleaned = PDFProcessor.clean_text(text)
        self.assertIn("世界", cleaned)
    
    def test_very_long_text(self):
        """Test handling of very long text."""
        text = "word " * 10000
        chunks = PDFProcessor.chunk_text(text)
        self.assertGreater(len(chunks), 10)
    
    def test_text_with_numbers(self):
        """Test text with numbers."""
        text = "The product costs $99.99 and weighs 2.5 kg"
        stats = PDFProcessor.get_text_stats(text)
        self.assertGreater(stats['word_count'], 0)


def run_tests():
    """Run all tests."""
    unittest.main(argv=[''], exit=False, verbosity=2)


if __name__ == '__main__':
    run_tests()
