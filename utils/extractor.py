"""
PDF Text Extractor Module

Handles extraction of text content from PDF files using PyPDF2.
"""

import os
import logging
from pathlib import Path
from typing import Optional, Tuple
import PyPDF2


class PDFExtractor:
    """Extracts text content from PDF files."""
    
    def __init__(self, logger: Optional[logging.Logger] = None):
        """
        Initialize PDF extractor.
        
        Args:
            logger: Optional logger instance for logging operations
        """
        self.logger = logger or logging.getLogger(__name__)
    
    def extract_text(self, pdf_path: str) -> Tuple[Optional[str], Optional[str]]:
        """
        Extract text from a PDF file.
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            Tuple of (extracted_text, error_message)
            If successful: (text_content, None)
            If failed: (None, error_message)
        """
        if not os.path.exists(pdf_path):
            error_msg = f"File not found: {pdf_path}"
            self.logger.error(error_msg)
            return None, error_msg
        
        if not pdf_path.lower().endswith('.pdf'):
            error_msg = f"Not a PDF file: {pdf_path}"
            self.logger.error(error_msg)
            return None, error_msg
        
        try:
            with open(pdf_path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                
                # Check if PDF is encrypted
                if reader.is_encrypted:
                    error_msg = f"PDF is encrypted: {pdf_path}"
                    self.logger.warning(error_msg)
                    return None, error_msg
                
                # Extract text from all pages
                text_parts = []
                for page_num, page in enumerate(reader.pages, start=1):
                    try:
                        page_text = page.extract_text()
                        if page_text:
                            text_parts.append(page_text)
                    except Exception as e:
                        self.logger.warning(
                            f"Failed to extract text from page {page_num} of {pdf_path}: {e}"
                        )
                
                if not text_parts:
                    error_msg = f"No text extracted from PDF (possibly scanned/image-only): {pdf_path}"
                    self.logger.warning(error_msg)
                    return None, error_msg
                
                extracted_text = '\n'.join(text_parts)
                self.logger.info(f"Successfully extracted {len(extracted_text)} characters from {pdf_path}")
                return extracted_text, None
                
        except PyPDF2.errors.PdfReadError as e:
            error_msg = f"PDF read error for {pdf_path}: {e}"
            self.logger.error(error_msg)
            return None, error_msg
        except Exception as e:
            error_msg = f"Unexpected error extracting text from {pdf_path}: {e}"
            self.logger.error(error_msg)
            return None, error_msg
    
    def extract_to_file(self, pdf_path: str, output_path: str) -> Tuple[bool, Optional[str]]:
        """
        Extract text from PDF and save to a text file.
        
        Args:
            pdf_path: Path to the PDF file
            output_path: Path where the extracted text will be saved
            
        Returns:
            Tuple of (success_bool, error_message)
        """
        text, error = self.extract_text(pdf_path)
        
        if error:
            return False, error
        
        try:
            # Ensure output directory exists
            output_dir = os.path.dirname(output_path)
            if output_dir:
                os.makedirs(output_dir, exist_ok=True)
            
            # Write extracted text to file
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(text)
            
            self.logger.info(f"Saved extracted text to {output_path}")
            return True, None
            
        except Exception as e:
            error_msg = f"Failed to write output file {output_path}: {e}"
            self.logger.error(error_msg)
            return False, error_msg
    
    def get_pdf_info(self, pdf_path: str) -> dict:
        """
        Get metadata information from a PDF file.
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            Dictionary containing PDF metadata
        """
        info = {
            'pages': 0,
            'encrypted': False,
            'metadata': {}
        }
        
        try:
            with open(pdf_path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                info['pages'] = len(reader.pages)
                info['encrypted'] = reader.is_encrypted
                
                if reader.metadata:
                    info['metadata'] = {
                        key: str(value) for key, value in reader.metadata.items()
                    }
                    
        except Exception as e:
            self.logger.error(f"Failed to get PDF info for {pdf_path}: {e}")
            info['error'] = str(e)
        
        return info
