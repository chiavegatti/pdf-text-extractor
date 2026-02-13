# PDF Text Extractor

[![Python Version](https://img.shields.io/badge/python-3.7%2B-blue)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![GitHub Stars](https://img.shields.io/github/stars/chiavegatti/pdf-text-extractor?style=social)](https://github.com/chiavegatti/pdf-text-extractor)
[![GitHub Issues](https://img.shields.io/github/issues/chiavegatti/pdf-text-extractor)](https://github.com/chiavegatti/pdf-text-extractor/issues)

A modern, robust Python tool for extracting text from PDF files and sanitizing text output with an intuitive CLI interface.

## 🚀 Features

- **PDF Text Extraction**: Extract text content from PDF files recursively
- **Text Sanitization**: Clean extracted text with customizable rules
- **Multiple Modes**: Extract, sanitize, or do both in one pipeline
- **Interactive & CLI**: Works with interactive menus or command-line arguments
- **Progress Tracking**: Real-time progress bars and detailed statistics
- **Robust Logging**: Comprehensive logging with multiple verbosity levels
- **Error Handling**: Graceful error handling with detailed reporting
- **Smart Caching**: Skip already processed files automatically
- **Recursive Processing**: Process entire directory trees
- **Flexible Output**: Preserve directory structure or flatten output

## 📋 Requirements

- Python 3.7+
- PyPDF2
- tqdm (for progress bars)

## 🔧 Installation

1. Clone this repository:
```bash
git clone https://github.com/chiavegatti/pdf-text-extractor.git
cd pdf-text-extractor
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## 💻 Usage

### Interactive Mode

Simply run the script without arguments for an interactive menu:

```bash
python pdf_processor.py
```

You'll be presented with options to:
1. Extract text from PDFs only
2. Sanitize text files only
3. Extract and sanitize (full pipeline)

### Command-Line Mode

For automation and scripting, use command-line arguments:

```bash
# Extract text from PDFs
python pdf_processor.py --mode extract --input ./pdfs --output ./texts

# Sanitize existing text files
python pdf_processor.py --mode sanitize --input ./texts --output ./clean

# Full pipeline (extract + sanitize)
python pdf_processor.py --mode full --input ./pdfs --output ./output

# Dry run (preview without processing)
python pdf_processor.py --mode full --input ./pdfs --dry-run

# Verbose output
python pdf_processor.py --mode extract --input ./pdfs -v
```

### Command-Line Arguments

| Argument | Description | Default |
|----------|-------------|---------|
| `--mode, -m` | Processing mode: `extract`, `sanitize`, or `full` | Interactive |
| `--input, -i` | Input directory path | Current directory |
| `--output, -o` | Output directory path | `./output` |
| `--recursive, -r` | Process subdirectories recursively | `True` |
| `--dry-run` | Preview actions without executing | `False` |
| `--verbose, -v` | Enable verbose output | `False` |
| `--preserve-accents` | Keep accented characters during sanitization | `False` |
| `--force` | Reprocess already processed files | `False` |

## 📁 Project Structure

```
pdf-text-extractor/
├── pdf_processor.py         # Main entry point
├── config.py                # Configuration settings
├── requirements.txt         # Python dependencies
├── utils/
│   ├── __init__.py
│   ├── extractor.py        # PDF extraction logic
│   ├── sanitizer.py        # Text sanitization logic
│   ├── file_manager.py     # File operations
│   └── ui.py               # User interface utilities
├── tests/
│   ├── __init__.py
│   ├── test_extractor.py
│   ├── test_sanitizer.py
│   └── test_file_manager.py
└── README.md

```

## 🎯 How It Works

### Extraction Process

1. Scans input directory for PDF files (recursively if enabled)
2. Extracts text content from each PDF using PyPDF2
3. Saves extracted text to `.txt` files with matching names
4. Logs all operations and errors

### Sanitization Process

1. Scans input directory for `.txt` files
2. Applies cleaning rules:
   - Removes extra line breaks
   - Normalizes whitespace
   - Removes or preserves non-ASCII characters (configurable)
   - Trims leading/trailing spaces
3. Saves sanitized files to output directory
4. Maintains processing log to avoid duplicates

### Full Pipeline

Combines both processes: extracts text from PDFs → sanitizes output → saves to final destination.

## 📊 Output

- **Extracted Files**: `.txt` files with same name as source PDFs
- **Sanitized Files**: Clean text files in output directory
- **Logs**: Detailed processing logs in `logs/` directory
- **Statistics**: Summary of processed, skipped, and failed files

## 🔍 Examples

### Example 1: Process a folder of PDFs

```bash
python pdf_processor.py --mode full --input ./documents/pdfs
```

### Example 2: Extract with custom output

```bash
python pdf_processor.py --mode extract --input ./pdfs --output ./extracted_texts
```

### Example 3: Sanitize preserving accents

```bash
python pdf_processor.py --mode sanitize --input ./texts --preserve-accents
```

## 🐛 Troubleshooting

**Problem**: "No module named 'PyPDF2'"
- **Solution**: Run `pip install -r requirements.txt`

**Problem**: Permission denied errors
- **Solution**: Ensure you have read/write permissions for input/output directories

**Problem**: Corrupted PDF errors
- **Solution**: Use `--verbose` to see which files fail, check PDF integrity

## 🧪 Testing

Run unit tests with:

```bash
python -m pytest tests/
```

For coverage report:

```bash
python -m pytest --cov=utils tests/
```

## 📝 License

This project is open source and available under the MIT License.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📧 Support

For issues, questions, or suggestions, please open an issue on the repository.
