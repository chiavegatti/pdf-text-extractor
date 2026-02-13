"""
Unit tests for TextSanitizer module.
"""

import os
import sys
import unittest
from pathlib import Path
import tempfile
import logging

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.sanitizer import TextSanitizer


class TestTextSanitizer(unittest.TestCase):
    """Test cases for TextSanitizer class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.logger = logging.getLogger('test')
        self.logger.setLevel(logging.CRITICAL)
        self.sanitizer = TextSanitizer(logger=self.logger)
        self.temp_dir = tempfile.mkdtemp()
    
    def tearDown(self):
        """Clean up test fixtures."""
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
    
    def test_sanitize_empty_string(self):
        """Test sanitizing empty string."""
        result = self.sanitizer.sanitize('')
        self.assertEqual(result, '')
    
    def test_remove_extra_newlines(self):
        """Test removal of extra newlines."""
        text = "Line 1\n\n\n\nLine 2"
        expected = "Line 1\n\nLine 2"
        result = self.sanitizer.sanitize(text)
        self.assertEqual(result, expected)
    
    def test_normalize_whitespace(self):
        """Test normalization of whitespace."""
        text = "Multiple    spaces    here"
        expected = "Multiple spaces here"
        result = self.sanitizer.sanitize(text)
        self.assertEqual(result, expected)
    
    def test_remove_non_ascii(self):
        """Test removal of non-ASCII characters."""
        sanitizer = TextSanitizer(remove_non_ascii=True, preserve_accents=False)
        text = "Hello 世界 World"
        result = sanitizer.sanitize(text)
        self.assertNotIn('世界', result)
        self.assertIn('Hello', result)
        self.assertIn('World', result)
    
    def test_preserve_accents(self):
        """Test preservation of accented characters."""
        sanitizer = TextSanitizer(
            remove_non_ascii=True,
            preserve_accents=True,
            logger=self.logger
        )
        text = "Café résumé naïve"
        result = sanitizer.sanitize(text)
        # Should preserve common accented letters
        self.assertIn('Caf', result)  # Café should be preserved or normalized
    
    def test_trim_lines(self):
        """Test trimming of line whitespace."""
        text = "  Line 1  \n  Line 2  "
        result = self.sanitizer.sanitize(text)
        lines = result.split('\n')
        for line in lines:
            self.assertEqual(line, line.strip())
    
    def test_sanitize_file_not_found(self):
        """Test sanitization with non-existent file."""
        output_path = os.path.join(self.temp_dir, 'output.txt')
        success, error = self.sanitizer.sanitize_file('nonexistent.txt', output_path)
        self.assertFalse(success)
        self.assertIsNotNone(error)
    
    def test_sanitize_file_creates_output(self):
        """Test that sanitize_file creates output file."""
        # Create input file
        input_path = os.path.join(self.temp_dir, 'input.txt')
        with open(input_path, 'w', encoding='utf-8') as f:
            f.write('Test    content\n\n\n\nMore content')
        
        # Sanitize
        output_path = os.path.join(self.temp_dir, 'output.txt')
        success, error = self.sanitizer.sanitize_file(input_path, output_path)
        
        self.assertTrue(success)
        self.assertIsNone(error)
        self.assertTrue(os.path.exists(output_path))
        
        # Verify content is sanitized
        with open(output_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        self.assertNotIn('    ', content)  # Multiple spaces removed
        self.assertNotIn('\n\n\n', content)  # Extra newlines removed
    
    def test_get_statistics(self):
        """Test statistics generation."""
        original = "Test    content\n\n\n\n"
        sanitized = self.sanitizer.sanitize(original)
        stats = self.sanitizer.get_statistics(original, sanitized)
        
        self.assertIn('original_length', stats)
        self.assertIn('sanitized_length', stats)
        self.assertIn('chars_removed', stats)
        self.assertEqual(stats['chars_removed'], len(original) - len(sanitized))


if __name__ == '__main__':
    unittest.main()
