#!/usr/bin/env python3
"""
PDF Text Extractor - Main Application

A modern, robust tool for extracting text from PDF files and sanitizing text output.

Usage:
    Interactive mode:
        python pdf_processor.py
    
    Command-line mode:
        python pdf_processor.py --mode extract --input ./pdfs --output ./texts
        python pdf_processor.py --mode sanitize --input ./texts --output ./clean
        python pdf_processor.py --mode full --input ./pdfs --output ./output
"""

import os
import sys
import argparse
import logging
from typing import Optional, List, Tuple
from pathlib import Path

try:
    from tqdm import tqdm
    TQDM_AVAILABLE = True
except ImportError:
    TQDM_AVAILABLE = False

from config import Config, ProcessingMode, ExitCode
from utils import PDFExtractor, TextSanitizer, FileManager, UserInterface


class PDFProcessor:
    """Main application class for PDF processing."""
    
    def __init__(self, verbose: bool = False, dry_run: bool = False):
        """
        Initialize PDF Processor.
        
        Args:
            verbose: Enable verbose logging
            dry_run: Preview actions without executing
        """
        self.verbose = verbose
        self.dry_run = dry_run
        
        # Setup logging
        self._setup_logging()
        
        # Initialize components
        self.extractor = PDFExtractor(logger=self.logger)
        self.file_manager = FileManager(
            log_file=str(Config.LOG_FILE),
            logger=self.logger
        )
        
        # Statistics
        self.stats = {
            'processed': 0,
            'failed': 0,
            'skipped': 0,
            'total': 0
        }
    
    def _setup_logging(self):
        """Configure logging."""
        Config.ensure_directories()
        
        # Create logger
        self.logger = logging.getLogger(Config.APP_NAME)
        self.logger.setLevel(logging.DEBUG)
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_level = logging.DEBUG if self.verbose else logging.INFO
        console_handler.setLevel(console_level)
        console_formatter = logging.Formatter('%(levelname)s: %(message)s')
        console_handler.setFormatter(console_formatter)
        
        # File handler
        file_handler = logging.FileHandler(Config.LOG_FILE, encoding='utf-8')
        file_handler.setLevel(logging.DEBUG)
        file_formatter = logging.Formatter(Config.LOG_FORMAT, Config.LOG_DATE_FORMAT)
        file_handler.setFormatter(file_formatter)
        
        # Add handlers
        self.logger.addHandler(console_handler)
        self.logger.addHandler(file_handler)
    
    def extract_pdfs(
        self,
        input_dir: str,
        output_dir: str,
        recursive: bool = True,
        force: bool = False
    ) -> bool:
        """
        Extract text from PDF files.
        
        Args:
            input_dir: Directory containing PDF files
            output_dir: Directory for extracted text files
            recursive: Process subdirectories
            force: Reprocess already processed files
            
        Returns:
            True if successful
        """
        UserInterface.print_section("PDF Text Extraction")
        
        # Find PDF files
        pdf_files = self.file_manager.find_pdfs(input_dir, recursive)
        
        if not pdf_files:
            UserInterface.print_warning(f"No PDF files found in {input_dir}")
            return False
        
        self.stats['total'] = len(pdf_files)
        UserInterface.print_info(f"Found {len(pdf_files)} PDF files")
        
        if self.dry_run:
            UserInterface.print_info("DRY RUN - No files will be processed")
            for pdf_file in pdf_files:
                print(f"  Would process: {pdf_file}")
            return True
        
        # Ensure output directory exists
        if not self.file_manager.ensure_directory(output_dir):
            UserInterface.print_error(f"Failed to create output directory: {output_dir}")
            return False
        
        # Process files
        iterator = tqdm(pdf_files, desc="Extracting PDFs") if TQDM_AVAILABLE else pdf_files
        
        for pdf_file in iterator:
            self._process_pdf(pdf_file, input_dir, output_dir, force)
        
        self._print_statistics()
        return True
    
    def _process_pdf(
        self,
        pdf_file: str,
        input_dir: str,
        output_dir: str,
        force: bool
    ):
        """Process a single PDF file."""
        # Check if already processed
        if not force and self.file_manager.is_processed(pdf_file):
            if self.verbose:
                self.logger.info(f"Skipping already processed: {pdf_file}")
            self.stats['skipped'] += 1
            return
        
        # Generate output path
        output_path = self.file_manager.get_output_path(
            pdf_file,
            output_dir,
            new_extension='.txt',
            preserve_structure=False,
            base_input_dir=input_dir
        )
        
        # Extract text
        success, error = self.extractor.extract_to_file(pdf_file, output_path)
        
        if success:
            self.file_manager.mark_processed(pdf_file, output_path)
            self.stats['processed'] += 1
            if self.verbose:
                UserInterface.print_success(f"Extracted: {os.path.basename(pdf_file)}")
        else:
            self.stats['failed'] += 1
            UserInterface.print_error(f"Failed: {os.path.basename(pdf_file)} - {error}")
    
    def sanitize_texts(
        self,
        input_dir: str,
        output_dir: str,
        recursive: bool = True,
        force: bool = False,
        preserve_accents: bool = False
    ) -> bool:
        """
        Sanitize text files.
        
        Args:
            input_dir: Directory containing text files
            output_dir: Directory for sanitized files
            recursive: Process subdirectories
            force: Reprocess already processed files
            preserve_accents: Keep accented characters
            
        Returns:
            True if successful
        """
        UserInterface.print_section("Text Sanitization")
        
        # Find text files
        txt_files = self.file_manager.find_text_files(input_dir, recursive)
        
        if not txt_files:
            UserInterface.print_warning(f"No text files found in {input_dir}")
            return False
        
        self.stats['total'] = len(txt_files)
        UserInterface.print_info(f"Found {len(txt_files)} text files")
        
        if self.dry_run:
            UserInterface.print_info("DRY RUN - No files will be processed")
            for txt_file in txt_files:
                print(f"  Would sanitize: {txt_file}")
            return True
        
        # Ensure output directory exists
        if not self.file_manager.ensure_directory(output_dir):
            UserInterface.print_error(f"Failed to create output directory: {output_dir}")
            return False
        
        # Create sanitizer
        sanitizer = TextSanitizer(
            preserve_accents=preserve_accents,
            logger=self.logger
        )
        
        # Process files
        iterator = tqdm(txt_files, desc="Sanitizing texts") if TQDM_AVAILABLE else txt_files
        
        for txt_file in iterator:
            self._process_text(txt_file, input_dir, output_dir, force, sanitizer)
        
        self._print_statistics()
        return True
    
    def _process_text(
        self,
        txt_file: str,
        input_dir: str,
        output_dir: str,
        force: bool,
        sanitizer: TextSanitizer
    ):
        """Process a single text file."""
        # Check if already processed
        if not force and self.file_manager.is_processed(txt_file):
            if self.verbose:
                self.logger.info(f"Skipping already processed: {txt_file}")
            self.stats['skipped'] += 1
            return
        
        # Generate output path
        output_path = self.file_manager.get_output_path(
            txt_file,
            output_dir,
            preserve_structure=False,
            base_input_dir=input_dir
        )
        
        # Sanitize text
        success, error = sanitizer.sanitize_file(txt_file, output_path)
        
        if success:
            self.file_manager.mark_processed(txt_file, output_path)
            self.stats['processed'] += 1
            if self.verbose:
                UserInterface.print_success(f"Sanitized: {os.path.basename(txt_file)}")
        else:
            self.stats['failed'] += 1
            UserInterface.print_error(f"Failed: {os.path.basename(txt_file)} - {error}")
    
    def process_full_pipeline(
        self,
        input_dir: str,
        output_dir: str,
        recursive: bool = True,
        force: bool = False,
        preserve_accents: bool = False
    ) -> bool:
        """
        Run full pipeline: extract PDFs then sanitize.
        
        Args:
            input_dir: Directory containing PDF files
            output_dir: Final output directory
            recursive: Process subdirectories
            force: Reprocess already processed files
            preserve_accents: Keep accented characters
            
        Returns:
            True if successful
        """
        UserInterface.print_header("Full Pipeline: Extract + Sanitize")
        
        # Create temporary directory for extracted texts
        temp_dir = os.path.join(output_dir, '_temp_extracted')
        
        # Step 1: Extract PDFs
        self.stats = {'processed': 0, 'failed': 0, 'skipped': 0, 'total': 0}
        success1 = self.extract_pdfs(input_dir, temp_dir, recursive, force)
        
        if not success1:
            UserInterface.print_error("PDF extraction failed")
            return False
        
        # Step 2: Sanitize extracted texts
        self.stats = {'processed': 0, 'failed': 0, 'skipped': 0, 'total': 0}
        success2 = self.sanitize_texts(temp_dir, output_dir, recursive, force, preserve_accents)
        
        # Cleanup temp directory
        if os.path.exists(temp_dir):
            try:
                import shutil
                shutil.rmtree(temp_dir)
                self.logger.info(f"Cleaned up temporary directory: {temp_dir}")
            except Exception as e:
                self.logger.warning(f"Failed to cleanup temp directory: {e}")
        
        return success1 and success2
    
    def _print_statistics(self):
        """Print processing statistics."""
        stats_dict = {
            'Total files': self.stats['total'],
            'Successfully processed': self.stats['processed'],
            'Failed': self.stats['failed'],
            'Skipped (already processed)': self.stats['skipped']
        }
        UserInterface.print_statistics(stats_dict, "Processing Summary")


def run_interactive_mode():
    """Run application in interactive mode."""
    ui = UserInterface()
    
    while True:
        ui.clear_screen()
        
        choice = ui.show_menu(
            f"{Config.APP_NAME} v{Config.VERSION}",
            [
                "Extract text from PDFs",
                "Sanitize text files",
                "Full pipeline (Extract + Sanitize)"
            ]
        )
        
        if choice == 0:
            print("\nGoodbye!")
            return ExitCode.SUCCESS
        
        if choice == -1:
            input("\nPress Enter to continue...")
            continue
        
        # Get input directory
        input_dir = ui.get_directory_path(
            "Enter input directory",
            must_exist=True,
            default=os.getcwd()
        )
        
        if not input_dir:
            continue
        
        # Get output directory
        output_dir = ui.get_directory_path(
            "Enter output directory",
            must_exist=False,
            default=str(Config.OUTPUT_DIR)
        )
        
        if not output_dir:
            continue
        
        # Additional options
        recursive = ui.confirm("Process subdirectories recursively?", default=True)
        force = ui.confirm("Reprocess already processed files?", default=False)
        
        preserve_accents = False
        if choice in [2, 3]:  # Sanitize or Full
            preserve_accents = ui.confirm("Preserve accented characters?", default=False)
        
        verbose = ui.confirm("Enable verbose output?", default=False)
        
        # Create processor
        processor = PDFProcessor(verbose=verbose, dry_run=False)
        
        # Execute based on choice
        print()  # Blank line before processing
        
        try:
            if choice == 1:  # Extract
                processor.extract_pdfs(input_dir, output_dir, recursive, force)
            elif choice == 2:  # Sanitize
                processor.sanitize_texts(input_dir, output_dir, recursive, force, preserve_accents)
            elif choice == 3:  # Full pipeline
                processor.process_full_pipeline(
                    input_dir, output_dir, recursive, force, preserve_accents
                )
        except KeyboardInterrupt:
            print("\n\nOperation cancelled by user.")
        except Exception as e:
            ui.print_error(f"An error occurred: {e}")
            logging.exception("Unexpected error in interactive mode")
        
        input("\nPress Enter to continue...")


def run_cli_mode(args):
    """Run application in CLI mode."""
    # Validate mode
    if not ProcessingMode.is_valid(args.mode):
        print(f"Error: Invalid mode '{args.mode}'. Must be one of: {', '.join(ProcessingMode.all_modes())}")
        return ExitCode.INVALID_ARGS
    
    # Validate input directory
    if not os.path.exists(args.input):
        print(f"Error: Input directory does not exist: {args.input}")
        return ExitCode.FILE_NOT_FOUND
    
    # Create processor
    processor = PDFProcessor(verbose=args.verbose, dry_run=args.dry_run)
    
    try:
        # Execute based on mode
        if args.mode == ProcessingMode.EXTRACT:
            success = processor.extract_pdfs(
                args.input,
                args.output,
                args.recursive,
                args.force
            )
        elif args.mode == ProcessingMode.SANITIZE:
            success = processor.sanitize_texts(
                args.input,
                args.output,
                args.recursive,
                args.force,
                args.preserve_accents
            )
        elif args.mode == ProcessingMode.FULL:
            success = processor.process_full_pipeline(
                args.input,
                args.output,
                args.recursive,
                args.force,
                args.preserve_accents
            )
        
        return ExitCode.SUCCESS if success else ExitCode.GENERAL_ERROR
        
    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user.")
        return ExitCode.KEYBOARD_INTERRUPT
    except Exception as e:
        print(f"Error: {e}")
        logging.exception("Unexpected error in CLI mode")
        return ExitCode.GENERAL_ERROR


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description=f"{Config.APP_NAME} v{Config.VERSION} - Extract and sanitize PDF text",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  Interactive mode:
    python pdf_processor.py

  Extract PDFs:
    python pdf_processor.py --mode extract --input ./pdfs --output ./texts

  Sanitize texts:
    python pdf_processor.py --mode sanitize --input ./texts --output ./clean

  Full pipeline:
    python pdf_processor.py --mode full --input ./pdfs --output ./output

  Dry run:
    python pdf_processor.py --mode full --input ./pdfs --dry-run
        """
    )
    
    parser.add_argument(
        '-m', '--mode',
        choices=ProcessingMode.all_modes(),
        help='Processing mode'
    )
    parser.add_argument(
        '-i', '--input',
        default=os.getcwd(),
        help='Input directory (default: current directory)'
    )
    parser.add_argument(
        '-o', '--output',
        default=str(Config.OUTPUT_DIR),
        help=f'Output directory (default: {Config.OUTPUT_DIR})'
    )
    parser.add_argument(
        '-r', '--recursive',
        action='store_true',
        default=True,
        help='Process subdirectories recursively (default: True)'
    )
    parser.add_argument(
        '--no-recursive',
        action='store_false',
        dest='recursive',
        help='Do not process subdirectories'
    )
    parser.add_argument(
        '-f', '--force',
        action='store_true',
        help='Reprocess already processed files'
    )
    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Enable verbose output'
    )
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Preview actions without executing'
    )
    parser.add_argument(
        '--preserve-accents',
        action='store_true',
        help='Keep accented characters during sanitization'
    )
    parser.add_argument(
        '--version',
        action='version',
        version=f'{Config.APP_NAME} v{Config.VERSION}'
    )
    
    args = parser.parse_args()
    
    # If no mode specified, run interactive mode
    if not args.mode:
        return run_interactive_mode()
    else:
        return run_cli_mode(args)


if __name__ == '__main__':
    sys.exit(main())
