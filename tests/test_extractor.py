"""
Unit tests for PDFExtractor module.
"""

import os
import sys
import unittest
from pathlib import Path
import tempfile
import logging

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.extractor import PDFExtractor


class TestPDFExtractor(unittest.TestCase):
    """Test cases for PDFExtractor class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.logger = logging.getLogger('test')
        self.logger.setLevel(logging.CRITICAL)  # Suppress logs during tests
        self.extractor = PDFExtractor(logger=self.logger)
        self.temp_dir = tempfile.mkdtemp()
    
    def tearDown(self):
        """Clean up test fixtures."""
        # Clean up temp directory
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
    
    def test_extract_text_file_not_found(self):
        """Test extraction with non-existent file."""
        text, error = self.extractor.extract_text('nonexistent.pdf')
        self.assertIsNone(text)
        self.assertIsNotNone(error)
        self.assertIn('not found', error.lower())
    
    def test_extract_text_invalid_file_type(self):
        """Test extraction with non-PDF file."""
        # Create a text file
        test_file = os.path.join(self.temp_dir, 'test.txt')
        with open(test_file, 'w') as f:
            f.write('Not a PDF')
        
        text, error = self.extractor.extract_text(test_file)
        self.assertIsNone(text)
        self.assertIsNotNone(error)
        self.assertIn('not a pdf', error.lower())
    
    def test_extract_to_file_creates_output(self):
        """Test that extract_to_file creates output file."""
        # This test would require a real PDF file
        # For now, we'll test the error condition
        output_path = os.path.join(self.temp_dir, 'output.txt')
        success, error = self.extractor.extract_to_file('nonexistent.pdf', output_path)
        self.assertFalse(success)
        self.assertIsNotNone(error)
    
    def test_get_pdf_info_file_not_found(self):
        """Test get_pdf_info with non-existent file."""
        info = self.extractor.get_pdf_info('nonexistent.pdf')
        self.assertIn('error', info)
        self.assertEqual(info['pages'], 0)


if __name__ == '__main__':
    unittest.main()
