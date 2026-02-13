# Changelog

All notable changes to this project will be documented in this file.

## [2.0.0] - 2026-02-13

### 🎉 Major Rewrite

Complete restructuring of the project with modern Python practices and enhanced functionality.

### ✨ Added

- **Unified Script**: Single `pdf_processor.py` replacing 3 separate scripts
- **Modular Architecture**: Organized code into `utils/` package with separate modules:
  - `extractor.py` - PDF text extraction
  - `sanitizer.py` - Text sanitization 
  - `file_manager.py` - File operations and tracking
  - `ui.py` - User interface utilities
- **Dual Interface**: 
  - Interactive menu mode (default)
  - Command-line arguments mode for automation
- **Enhanced Features**:
  - Progress bars with `tqdm` integration
  - Comprehensive logging system
  - Configurable sanitization options
  - Preserve accents option
  - Dry-run mode
  - Force reprocess option
  - Verbose output mode
- **Better Error Handling**: Graceful error handling with detailed messages
- **Smart Caching**: Automatic tracking of processed files
- **Configuration System**: Centralized configuration in `config.py`
- **Unit Tests**: Comprehensive test suite with 30+ test cases
- **Documentation**: 
  - Complete README in English
  - Inline code documentation
  - Usage examples

### 🔧 Changed

- **Language**: All documentation and code comments now in English
- **User Experience**: 
  - More intuitive directory selection
  - Better input validation
  - Clear progress indicators
  - Detailed statistics after processing
- **Code Quality**:
  - Type hints throughout
  - PEP 8 compliance
  - Modular design following SOLID principles
  - DRY (Don't Repeat Yourself) implementation

### 🗑️ Removed

- `extrair-texto-de-pdf.py` - Replaced by unified solution
- `sanitizar-texto.py` - Replaced by unified solution
- `extrair-e-sanitizar-pdf.py` - Replaced by unified solution
- Code duplication across scripts
- Hard-coded configuration values

### 🐛 Fixed

- Crash on invalid user input
- Log file creation errors
- Non-existent directory handling
- Path normalization issues on Windows
- Unicode handling in text files

### 📦 Dependencies

- `PyPDF2>=3.0.0` - PDF processing
- `tqdm>=4.65.0` - Progress bars

## [1.0.0] - Previous Version

### Initial Release

- Basic PDF text extraction
- Basic text sanitization  
- Separate scripts for each function
- Portuguese documentation
