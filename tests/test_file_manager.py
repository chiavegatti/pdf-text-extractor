"""
Unit tests for FileManager module.
"""

import os
import sys
import unittest
from pathlib import Path
import tempfile
import logging

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.file_manager import FileManager


class TestFileManager(unittest.TestCase):
    """Test cases for FileManager class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.logger = logging.getLogger('test')
        self.logger.setLevel(logging.CRITICAL)
        self.temp_dir = tempfile.mkdtemp()
        
        # Use temp log file
        self.log_file = os.path.join(self.temp_dir, 'test.log')
        self.file_manager = FileManager(log_file=self.log_file, logger=self.logger)
    
    def tearDown(self):
        """Clean up test fixtures."""
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
    
    def test_mark_processed(self):
        """Test marking a file as processed."""
        source = 'test.pdf'
        dest = 'test.txt'
        
        self.file_manager.mark_processed(source, dest)
        self.assertTrue(self.file_manager.is_processed(source))
        self.assertTrue(os.path.exists(self.log_file))
    
    def test_is_processed_false_initially(self):
        """Test that files are not processed initially."""
        self.assertFalse(self.file_manager.is_processed('new_file.pdf'))
    
    def test_find_files_empty_directory(self):
        """Test finding files in empty directory."""
        empty_dir = os.path.join(self.temp_dir, 'empty')
        os.makedirs(empty_dir)
        
        files = self.file_manager.find_files(empty_dir, '*.pdf')
        self.assertEqual(len(files), 0)
    
    def test_find_pdfs(self):
        """Test finding PDF files."""
        # Create test PDF files
        pdf1 = os.path.join(self.temp_dir, 'test1.pdf')
        pdf2 = os.path.join(self.temp_dir, 'test2.pdf')
        
        for pdf in [pdf1, pdf2]:
            with open(pdf, 'w') as f:
                f.write('fake pdf')
        
        files = self.file_manager.find_pdfs(self.temp_dir, recursive=False)
        self.assertEqual(len(files), 2)
    
    def test_find_text_files(self):
        """Test finding text files."""
        # Create test text files
        txt1 = os.path.join(self.temp_dir, 'test1.txt')
        txt2 = os.path.join(self.temp_dir, 'test2.txt')
        
        for txt in [txt1, txt2]:
            with open(txt, 'w') as f:
                f.write('test content')
        
        files = self.file_manager.find_text_files(self.temp_dir, recursive=False)
        self.assertEqual(len(files), 2)
    
    def test_get_output_path_no_structure(self):
        """Test output path generation without preserving structure."""
        input_path = '/some/path/document.pdf'
        output_dir = '/output'
        
        output_path = self.file_manager.get_output_path(
            input_path,
            output_dir,
            new_extension='.txt',
            preserve_structure=False
        )
        
        self.assertTrue(output_path.endswith('document.txt'))
        self.assertIn('output', output_path)
    
    def test_ensure_directory(self):
        """Test directory creation."""
        new_dir = os.path.join(self.temp_dir, 'new', 'nested', 'dir')
        success = self.file_manager.ensure_directory(new_dir)
        
        self.assertTrue(success)
        self.assertTrue(os.path.exists(new_dir))
    
    def test_validate_path_exists(self):
        """Test path validation for existing path."""
        valid, error = self.file_manager.validate_path(self.temp_dir, must_exist=True)
        self.assertTrue(valid)
        self.assertEqual(error, '')
    
    def test_validate_path_not_exists(self):
        """Test path validation for non-existent path."""
        valid, error = self.file_manager.validate_path(
            '/nonexistent/path',
            must_exist=True
        )
        self.assertFalse(valid)
        self.assertNotEqual(error, '')
    
    def test_get_file_size(self):
        """Test file size retrieval."""
        test_file = os.path.join(self.temp_dir, 'test.txt')
        content = 'Test content'
        
        with open(test_file, 'w') as f:
            f.write(content)
        
        size = self.file_manager.get_file_size(test_file)
        self.assertGreater(size, 0)
    
    def test_format_size(self):
        """Test file size formatting."""
        self.assertEqual(self.file_manager.format_size(500), '500.00 B')
        self.assertEqual(self.file_manager.format_size(1024), '1.00 KB')
        self.assertEqual(self.file_manager.format_size(1024 * 1024), '1.00 MB')


if __name__ == '__main__':
    unittest.main()
