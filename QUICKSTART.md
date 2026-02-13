# Quick Start Guide

## 🚀 Getting Started in 3 Minutes

### Prerequisites

- Python 3.7 or higher
- pip (Python package installer)

### Installation

1. **Clone or download the repository**

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

That's it! You're ready to use the tool.

### Usage Examples

#### Interactive Mode (Easiest)

Just run the script without any arguments:

```bash
python pdf_processor.py
```

You'll see a menu like this:

```
======================================================================
              PDF Text Extractor v2.0.0
======================================================================

  1. Extract text from PDFs
  2. Sanitize text files
  3. Full pipeline (Extract + Sanitize)
  0. Exit

Enter your choice:
```

Follow the prompts to:
1. Select your operation mode
2. Choose input directory
3. Choose output directory
4. Configure options (recursive, force reprocess, etc.)

#### Command-Line Mode (For Automation)

**Extract PDFs only:**
```bash
python pdf_processor.py --mode extract --input ./my-pdfs --output ./extracted-texts
```

**Sanitize text files only:**
```bash
python pdf_processor.py --mode sanitize --input ./raw-texts --output ./clean-texts
```

**Full pipeline (extract + sanitize):**
```bash
python pdf_processor.py --mode full --input ./my-pdfs --output ./final-output
```

**With options:**
```bash
# Verbose output
python pdf_processor.py --mode full --input ./pdfs -v

# Preserve accented characters
python pdf_processor.py --mode sanitize --input ./texts --preserve-accents

# Force reprocess already processed files
python pdf_processor.py --mode extract --input ./pdfs --force

# Dry run (preview without processing)
python pdf_processor.py --mode full --input ./pdfs --dry-run
```

### Common Scenarios

#### Scenario 1: Extract Text from a Folder of PDFs

```bash
python pdf_processor.py
# Select: 1 (Extract text from PDFs)
# Input directory: C:\Documents\Contracts
# Output directory: C:\Documents\Extracted
# Process subdirectories: Yes
```

#### Scenario 2: Clean Up Downloaded Text Files

```bash
python pdf_processor.py --mode sanitize --input ./downloads --output ./clean
```

#### Scenario 3: Process Research Papers

```bash
python pdf_processor.py --mode full --input ./research-papers --output ./processed --preserve-accents
```

### Understanding the Output

After processing, you'll see:

```
Processing Summary
--------------------------------------------------
  Total files: 25
  Successfully processed: 23
  Failed: 1
  Skipped (already processed): 1
```

- **Total files**: Number of files found
- **Successfully processed**: Files that were processed without errors
- **Failed**: Files that encountered errors (check logs)
- **Skipped**: Files already processed previously (use `--force` to reprocess)

### Logs

All operations are logged to: `logs/processing.log`

- Check this file if something goes wrong
- Contains detailed information about each file processed
- Includes timestamps and error messages

### Tips

1. **First time**: Use dry-run mode to preview what will happen:
   ```bash
   python pdf_processor.py --mode full --input ./pdfs --dry-run
   ```

2. **Already processed files**: The tool remembers what it has processed. To reprocess:
   ```bash
   python pdf_processor.py --mode extract --input ./pdfs --force
   ```

3. **Accented characters**: By default, non-ASCII characters are removed. To keep them:
   ```bash
   python pdf_processor.py --mode sanitize --input ./texts --preserve-accents
   ```

4. **Troubleshooting**: Enable verbose mode to see what's happening:
   ```bash
   python pdf_processor.py --mode extract --input ./pdfs -v
   ```

### Need Help?

Run with `--help` to see all options:
```bash
python pdf_processor.py --help
```

## 🎯 Migration from Old Scripts

If you were using the old scripts (`extrair-texto-de-pdf.py`, etc.), here's how to migrate:

| Old Script | New Command |
|------------|-------------|
| `python extrair-texto-de-pdf.py` | `python pdf_processor.py --mode extract` |
| `python sanitizar-texto.py` | `python pdf_processor.py --mode sanitize` |
| `python extrair-e-sanitizar-pdf.py` | `python pdf_processor.py --mode full` |

The new version has the same functionality plus many improvements!

## ⚡ Quick Reference

```bash
# Interactive mode
python pdf_processor.py

# Extract PDFs
python pdf_processor.py -m extract -i INPUT_DIR -o OUTPUT_DIR

# Sanitize texts
python pdf_processor.py -m sanitize -i INPUT_DIR -o OUTPUT_DIR

# Full pipeline
python pdf_processor.py -m full -i INPUT_DIR -o OUTPUT_DIR

# Common options
-v, --verbose         Detailed output
-f, --force          Reprocess files
--dry-run            Preview only
--preserve-accents   Keep accents
--help               Show help
```

Happy processing! 🎉
