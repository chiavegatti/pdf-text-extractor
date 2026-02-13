"""
Configuration Module

Centralized configuration for PDF Text Extractor.
"""

import os
from pathlib import Path


class Config:
    """Application configuration."""
    
    # Application info
    APP_NAME = "PDF Text Extractor"
    VERSION = "2.0.0"
    
    # Directory paths
    BASE_DIR = Path(__file__).parent
    LOGS_DIR = BASE_DIR / "logs"
    OUTPUT_DIR = BASE_DIR / "output"
    
    # Logging configuration
    LOG_FILE = LOGS_DIR / "processing.log"
    LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    LOG_DATE_FORMAT = '%Y-%m-%d %H:%M:%S'
    LOG_LEVEL_CONSOLE = 'INFO'
    LOG_LEVEL_FILE = 'DEBUG'
    
    # Processing defaults
    DEFAULT_MODE = 'interactive'
    DEFAULT_RECURSIVE = True
    DEFAULT_PRESERVE_STRUCTURE = False
    DEFAULT_FORCE_REPROCESS = False
    
    # Sanitization defaults
    DEFAULT_REMOVE_EXTRA_NEWLINES = True
    DEFAULT_NORMALIZE_WHITESPACE = True
    DEFAULT_REMOVE_NON_ASCII = True
    DEFAULT_PRESERVE_ACCENTS = False
    DEFAULT_TRIM_LINES = True
    
    # File patterns
    PDF_PATTERN = "**/*.pdf"
    TXT_PATTERN = "**/*.txt"
    PDF_EXTENSION = ".pdf"
    TXT_EXTENSION = ".txt"
    
    # Performance settings
    MAX_FILE_SIZE_MB = 100  # Maximum file size to process (in MB)
    CHUNK_SIZE = 8192  # Chunk size for file operations
    
    @classmethod
    def ensure_directories(cls):
        """Ensure required directories exist."""
        cls.LOGS_DIR.mkdir(parents=True, exist_ok=True)
        cls.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    
    @classmethod
    def get_log_file_path(cls, log_type: str = 'processing') -> Path:
        """
        Get path for a specific log file.
        
        Args:
            log_type: Type of log ('processing', 'errors', 'debug')
            
        Returns:
            Path to log file
        """
        return cls.LOGS_DIR / f"{log_type}.log"
    
    @classmethod
    def validate_file_size(cls, file_path: str) -> bool:
        """
        Check if file size is within acceptable limits.
        
        Args:
            file_path: Path to file
            
        Returns:
            True if file size is acceptable
        """
        try:
            size_mb = os.path.getsize(file_path) / (1024 * 1024)
            return size_mb <= cls.MAX_FILE_SIZE_MB
        except Exception:
            return False


class ProcessingMode:
    """Processing mode constants."""
    EXTRACT = 'extract'
    SANITIZE = 'sanitize'
    FULL = 'full'
    
    @classmethod
    def all_modes(cls) -> list:
        """Get list of all valid modes."""
        return [cls.EXTRACT, cls.SANITIZE, cls.FULL]
    
    @classmethod
    def is_valid(cls, mode: str) -> bool:
        """Check if mode is valid."""
        return mode in cls.all_modes()


class ExitCode:
    """Exit code constants."""
    SUCCESS = 0
    GENERAL_ERROR = 1
    INVALID_ARGS = 2
    FILE_NOT_FOUND = 3
    PERMISSION_ERROR = 4
    KEYBOARD_INTERRUPT = 130
