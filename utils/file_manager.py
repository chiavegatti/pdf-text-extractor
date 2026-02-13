"""
File Manager Module

Handles file and directory operations, scanning, and tracking processed files.
"""

import os
import glob
import logging
from pathlib import Path
from typing import List, Set, Optional, Tuple
from datetime import datetime


class FileManager:
    """Manages file operations and tracking."""
    
    def __init__(
        self,
        log_file: str = "logs/processing.log",
        logger: Optional[logging.Logger] = None
    ):
        """
        Initialize file manager.
        
        Args:
            log_file: Path to the processing log file
            logger: Optional logger instance
        """
        self.log_file = log_file
        self.logger = logger or logging.getLogger(__name__)
        self.processed_files: Set[str] = set()
        self._load_processed_files()
    
    def _load_processed_files(self):
        """Load previously processed files from log."""
        if os.path.exists(self.log_file):
            try:
                with open(self.log_file, 'r', encoding='utf-8') as f:
                    for line in f:
                        # Extract file paths from log entries
                        if ' -> ' in line:
                            source = line.split(' -> ')[0].split("'")[1]
                            self.processed_files.add(os.path.normpath(source))
            except Exception as e:
                self.logger.warning(f"Failed to load processed files log: {e}")
    
    def is_processed(self, file_path: str) -> bool:
        """
        Check if a file has already been processed.
        
        Args:
            file_path: Path to check
            
        Returns:
            True if file was already processed
        """
        return os.path.normpath(file_path) in self.processed_files
    
    def mark_processed(self, source_path: str, dest_path: str):
        """
        Mark a file as processed and log the operation.
        
        Args:
            source_path: Source file path
            dest_path: Destination file path
        """
        normalized_source = os.path.normpath(source_path)
        self.processed_files.add(normalized_source)
        
        # Ensure log directory exists
        log_dir = os.path.dirname(self.log_file)
        if log_dir:
            os.makedirs(log_dir, exist_ok=True)
        
        # Append to log file
        try:
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            with open(self.log_file, 'a', encoding='utf-8') as f:
                f.write(f"[{timestamp}] '{source_path}' -> '{dest_path}'\n")
        except Exception as e:
            self.logger.error(f"Failed to write to log file: {e}")
    
    def find_files(
        self,
        directory: str,
        pattern: str = "**/*.pdf",
        recursive: bool = True
    ) -> List[str]:
        """
        Find files matching a pattern in a directory.
        
        Args:
            directory: Directory to search
            pattern: Glob pattern (e.g., "*.pdf", "**/*.txt")
            recursive: Search recursively in subdirectories
            
        Returns:
            List of file paths
        """
        if not os.path.exists(directory):
            self.logger.error(f"Directory not found: {directory}")
            return []
        
        if not os.path.isdir(directory):
            self.logger.error(f"Not a directory: {directory}")
            return []
        
        try:
            search_pattern = os.path.join(directory, pattern)
            files = glob.glob(search_pattern, recursive=recursive)
            
            # Convert to absolute paths and normalize
            files = [os.path.abspath(f) for f in files if os.path.isfile(f)]
            
            self.logger.info(
                f"Found {len(files)} files matching '{pattern}' in {directory}"
            )
            return files
            
        except Exception as e:
            self.logger.error(f"Error finding files in {directory}: {e}")
            return []
    
    def find_pdfs(self, directory: str, recursive: bool = True) -> List[str]:
        """Find all PDF files in a directory."""
        pattern = "**/*.pdf" if recursive else "*.pdf"
        return self.find_files(directory, pattern, recursive)
    
    def find_text_files(self, directory: str, recursive: bool = True) -> List[str]:
        """Find all .txt files in a directory."""
        pattern = "**/*.txt" if recursive else "*.txt"
        return self.find_files(directory, pattern, recursive)
    
    def get_output_path(
        self,
        input_path: str,
        output_dir: str,
        new_extension: Optional[str] = None,
        preserve_structure: bool = False,
        base_input_dir: Optional[str] = None
    ) -> str:
        """
        Generate output path for a processed file.
        
        Args:
            input_path: Original file path
            output_dir: Output directory
            new_extension: New file extension (e.g., '.txt'), None to keep original
            preserve_structure: Preserve subdirectory structure
            base_input_dir: Base directory to calculate relative path from
            
        Returns:
            Output file path
        """
        input_path = os.path.abspath(input_path)
        filename = os.path.basename(input_path)
        
        # Change extension if specified
        if new_extension:
            name_without_ext = os.path.splitext(filename)[0]
            filename = name_without_ext + new_extension
        
        if preserve_structure and base_input_dir:
            # Calculate relative path from base directory
            try:
                rel_path = os.path.relpath(
                    os.path.dirname(input_path),
                    base_input_dir
                )
                output_path = os.path.join(output_dir, rel_path, filename)
            except ValueError:
                # Paths on different drives (Windows)
                output_path = os.path.join(output_dir, filename)
        else:
            # Flat structure - just filename
            output_path = os.path.join(output_dir, filename)
        
        return os.path.normpath(output_path)
    
    def ensure_directory(self, directory: str) -> bool:
        """
        Ensure a directory exists, creating it if necessary.
        
        Args:
            directory: Directory path
            
        Returns:
            True if directory exists or was created successfully
        """
        try:
            os.makedirs(directory, exist_ok=True)
            return True
        except Exception as e:
            self.logger.error(f"Failed to create directory {directory}: {e}")
            return False
    
    def validate_path(self, path: str, must_exist: bool = False) -> Tuple[bool, str]:
        """
        Validate a file or directory path.
        
        Args:
            path: Path to validate
            must_exist: Whether the path must already exist
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not path:
            return False, "Path is empty"
        
        if must_exist and not os.path.exists(path):
            return False, f"Path does not exist: {path}"
        
        # Check if path is accessible
        try:
            os.path.normpath(path)
            return True, ""
        except Exception as e:
            return False, f"Invalid path: {e}"
    
    def get_file_size(self, file_path: str) -> int:
        """Get file size in bytes."""
        try:
            return os.path.getsize(file_path)
        except Exception:
            return 0
    
    def format_size(self, size_bytes: int) -> str:
        """Format file size in human-readable format."""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.2f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.2f} TB"
