"""
Text Sanitizer Module

Handles sanitization and cleaning of text content with customizable rules.
"""

import os
import re
import logging
import unicodedata
from typing import Optional, Tuple


class TextSanitizer:
    """Sanitizes text content with various cleaning rules."""
    
    def __init__(
        self,
        remove_extra_newlines: bool = True,
        normalize_whitespace: bool = True,
        remove_non_ascii: bool = True,
        preserve_accents: bool = False,
        trim_lines: bool = True,
        logger: Optional[logging.Logger] = None
    ):
        """
        Initialize text sanitizer with configuration.
        
        Args:
            remove_extra_newlines: Remove multiple consecutive newlines
            normalize_whitespace: Replace multiple spaces with single space
            remove_non_ascii: Remove all non-ASCII characters
            preserve_accents: Keep accented characters (overrides remove_non_ascii for accents)
            trim_lines: Remove leading/trailing whitespace from each line
            logger: Optional logger instance
        """
        self.remove_extra_newlines = remove_extra_newlines
        self.normalize_whitespace = normalize_whitespace
        self.remove_non_ascii = remove_non_ascii
        self.preserve_accents = preserve_accents
        self.trim_lines = trim_lines
        self.logger = logger or logging.getLogger(__name__)
    
    def sanitize(self, text: str) -> str:
        """
        Apply all configured sanitization rules to text.
        
        Args:
            text: Text to sanitize
            
        Returns:
            Sanitized text
        """
        if not text:
            return ""
        
        original_length = len(text)
        
        # Apply sanitization rules
        if self.trim_lines:
            text = self._trim_lines(text)
        
        if self.remove_extra_newlines:
            text = self._remove_extra_newlines(text)
        
        if self.normalize_whitespace:
            text = self._normalize_whitespace(text)
        
        if self.remove_non_ascii:
            if self.preserve_accents:
                text = self._remove_non_ascii_preserve_accents(text)
            else:
                text = self._remove_non_ascii(text)
        
        # Final cleanup
        text = text.strip()
        
        final_length = len(text)
        self.logger.debug(
            f"Sanitized text: {original_length} -> {final_length} characters "
            f"({original_length - final_length} removed)"
        )
        
        return text
    
    def _trim_lines(self, text: str) -> str:
        """Remove leading and trailing whitespace from each line."""
        lines = text.split('\n')
        trimmed_lines = [line.strip() for line in lines]
        return '\n'.join(trimmed_lines)
    
    def _remove_extra_newlines(self, text: str) -> str:
        """Replace multiple consecutive newlines with a single newline."""
        # Replace 2+ newlines with double newline (paragraph break)
        text = re.sub(r'\n{3,}', '\n\n', text)
        return text
    
    def _normalize_whitespace(self, text: str) -> str:
        """Replace multiple spaces with a single space."""
        # Replace multiple spaces/tabs with single space
        text = re.sub(r'[ \t]+', ' ', text)
        # Clean up space before/after newlines
        text = re.sub(r' *\n *', '\n', text)
        return text
    
    def _remove_non_ascii(self, text: str) -> str:
        """Remove all non-ASCII characters."""
        return re.sub(r'[^\x00-\x7F]+', '', text)
    
    def _remove_non_ascii_preserve_accents(self, text: str) -> str:
        """
        Remove non-ASCII characters but preserve common accented letters.
        
        This normalizes Unicode characters and preserves Latin characters with diacritics.
        """
        # Normalize Unicode (decompose accents)
        text = unicodedata.normalize('NFKD', text)
        
        # Keep ASCII and Latin Extended characters (includes accented letters)
        # Range: \u0000-\u007F (ASCII) + \u0080-\u024F (Latin Extended)
        cleaned = []
        for char in text:
            if ord(char) <= 0x024F:  # ASCII + Latin Extended
                cleaned.append(char)
            elif unicodedata.category(char) in ('Mn', 'Mc'):
                # Keep combining marks (accents)
                cleaned.append(char)
        
        # Recompose characters
        text = ''.join(cleaned)
        text = unicodedata.normalize('NFC', text)
        
        return text
    
    def sanitize_file(
        self,
        input_path: str,
        output_path: str
    ) -> Tuple[bool, Optional[str]]:
        """
        Read a text file, sanitize it, and save to output path.
        
        Args:
            input_path: Path to input text file
            output_path: Path where sanitized text will be saved
            
        Returns:
            Tuple of (success_bool, error_message)
        """
        if not os.path.exists(input_path):
            error_msg = f"Input file not found: {input_path}"
            self.logger.error(error_msg)
            return False, error_msg
        
        try:
            # Read input file
            with open(input_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            # Sanitize content
            sanitized_content = self.sanitize(content)
            
            if not sanitized_content:
                self.logger.warning(f"Sanitization resulted in empty content for {input_path}")
            
            # Ensure output directory exists
            output_dir = os.path.dirname(output_path)
            if output_dir:
                os.makedirs(output_dir, exist_ok=True)
            
            # Write sanitized content
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(sanitized_content)
            
            self.logger.info(
                f"Sanitized {input_path} -> {output_path} "
                f"({len(content)} -> {len(sanitized_content)} chars)"
            )
            return True, None
            
        except Exception as e:
            error_msg = f"Failed to sanitize file {input_path}: {e}"
            self.logger.error(error_msg)
            return False, error_msg
    
    def get_statistics(self, original: str, sanitized: str) -> dict:
        """
        Get statistics about the sanitization process.
        
        Args:
            original: Original text
            sanitized: Sanitized text
            
        Returns:
            Dictionary with statistics
        """
        return {
            'original_length': len(original),
            'sanitized_length': len(sanitized),
            'chars_removed': len(original) - len(sanitized),
            'original_lines': original.count('\n') + 1,
            'sanitized_lines': sanitized.count('\n') + 1,
            'reduction_percent': round(
                (len(original) - len(sanitized)) / len(original) * 100, 2
            ) if original else 0
        }
