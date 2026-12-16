# OLMOCR Integration Guide

This document explains how to use the newly integrated OLMOCR (Optical Character Recognition) engine in your document processing pipeline.

## What is OLMOCR?

OLMOCR is an AI-powered OCR tool developed by AllenAI that offers:
- **High accuracy** text extraction from images and PDFs
- **Multi-language support** (12+ languages including Chinese, Japanese, Korean, etc.)
- **Handwriting recognition** capabilities
- **Layout preservation** for complex documents
- **Privacy-focused** processing

## Installation Options

### Option 1: Web Interface (Recommended for M1 Mac)
Since OLMOCR requires significant GPU resources (15GB+ VRAM) for local installation, the web interface is recommended for most users, especially those on M1/M2 Macs.

**Requirements:**
- Internet connection
- Web browser

**Usage:**
- Visit [https://olmocr.org](https://olmocr.org) for online processing
- Upload your images or PDFs directly through the web interface
- Download the extracted text

**Note:** OLMOCR doesn't provide a public web API, only a web interface for manual processing.

### Option 2: Local Installation (Advanced Users)
For users with powerful GPU setups, local installation is possible.

**System Requirements:**
- NVIDIA GPU with 15GB+ VRAM (RTX 4090, L40S, A100, H100)
- 30GB+ free disk space
- CUDA 12.4+
- **Note**: M1/M2 Macs are not supported due to CUDA requirements

**Installation Steps:**
```bash
# 1. Install system dependencies (Ubuntu/Debian)
sudo apt-get update
sudo apt-get install poppler-utils ttf-mscorefonts-installer msttcorefonts fonts-crosextra-caladea fonts-crosextra-carlito gsfonts lcdf-typetools

# 2. Create conda environment
conda create -n olmocr python=3.11
conda activate olmocr

# 3. Clone and install OLMOCR
git clone https://github.com/allenai/olmocr.git
cd olmocr
pip install -e .[gpu] --find-links https://flashinfer.ai/whl/cu124/torch2.4/flashinfer/

# 4. Update requirements.txt (uncomment OLMOCR dependencies)
# Uncomment the OLMOCR section in requirements.txt
```

## Usage Examples

### 1. Basic Image Processing (Local Installation Only)
```python
from document_processor.olmocr_engine import OLMOCREngine

# Initialize engine (requires local OLMOCR installation)
engine = OLMOCREngine(use_local=True)

# Check if OLMOCR is available
if engine.is_available():
    # Process an image
    results = engine.process_image_file("document.png")
    
    if results['success']:
        print(f"Extracted text: {results['text']}")
        print(f"Confidence: {results['confidence']}")
    else:
        print(f"Error: {results['error']}")
else:
    print("OLMOCR is not available. Please install locally or use the web interface.")
```

### 2. PDF Processing with OLMOCR (Local Installation Only)
```python
from document_processor.hybrid_pdf_processor import HybridPDFProcessor

# Initialize processor with OLMOCR (requires local installation)
processor = HybridPDFProcessor(use_olmocr=True, olmocr_local=True)

# Process PDF
results = processor.process_hybrid_pdf("document.pdf", "output_dir")

print(f"Processed {results['page_count']} pages")
print(f"Text pages: {results['text_pages']}")
print(f"Image pages: {results['image_pages']}")
print(f"Average confidence: {results['average_confidence']:.2f}")
```

### 3. Using the GUI
```bash
# Launch the updated OCR GUI
python scripts/ocr_gui.py
```

The GUI now includes three OCR engine options:
- **Standard OCR**: Tesseract + EasyOCR (local)
- **OLMOCR**: AI-powered OCR (requires local installation)
- **Hybrid**: OLMOCR + Standard OCR fallback (requires local OLMOCR)

### 4. Testing the Integration
```bash
# Run the comprehensive test suite
python scripts/test_olmocr_integration.py
```

## API Reference

### OLMOCREngine Class

#### Constructor
```python
OLMOCREngine(use_local=False, local_workspace="./olmocr_workspace")
```

**Parameters:**
- `use_local` (bool): Whether to use local installation
- `local_workspace` (str): Workspace directory for local processing

#### Methods

##### `extract_text(image_input)`
Extract text from image input (file path, numpy array, or PIL Image)

**Returns:**
```python
{
    'text': str,           # Extracted text
    'confidence': float,   # Confidence score (0-1)
    'method': str,        # Processing method used
    'success': bool       # Whether processing succeeded
}
```

##### `process_image_file(image_path)`
Process image file and extract text

##### `process_image_array(image_input)`
Process image input (PIL Image, numpy array, or file path)

##### `is_available()`
Check if OLMOCR is available for use

##### `get_supported_languages()`
Get list of supported languages

### HybridPDFProcessor Updates

The `HybridPDFProcessor` class now supports OLMOCR:

```python
processor = HybridPDFProcessor(
    ocr_engine=None,        # Optional standard OCR engine
    use_olmocr=True,        # Enable OLMOCR
    olmocr_local=False      # Use web API (not local)
)
```

## Performance Comparison

| Engine | Accuracy | Speed | GPU Required | Languages |
|--------|----------|-------|--------------|-----------|
| Tesseract | Good | Fast | No | 100+ |
| EasyOCR | Good | Medium | No | 80+ |
| OLMOCR | Excellent | Slow | Yes (20GB+) | 12+ |

## Troubleshooting

### Common Issues

1. **"OLMOCR not available"**
   - Check internet connection for web API
   - Verify local installation if using local mode
   - Check GPU requirements for local installation

2. **"API request failed"**
   - Verify internet connection
   - Check if OLMOCR web service is accessible
   - Try again after a few minutes

3. **"Local OLMOCR failed"**
   - Ensure GPU meets requirements (20GB+ VRAM)
   - Check CUDA installation
   - Verify OLMOCR installation

### Debug Mode

Enable debug logging to troubleshoot issues:

```python
import logging
logging.basicConfig(level=logging.DEBUG)

# Your OLMOCR code here
```

## Best Practices

1. **Use web API for most cases** - It's more reliable and doesn't require expensive hardware
2. **Combine with standard OCR** - Use hybrid mode for best results
3. **Test with sample images** - Verify OLMOCR works with your specific document types
4. **Monitor API usage** - Web API may have rate limits
5. **Fallback gracefully** - Always have standard OCR as backup

## Future Enhancements

- [ ] Local OLMOCR installation script
- [ ] Batch processing optimization
- [ ] Custom model fine-tuning
- [ ] Advanced layout analysis
- [ ] Multi-threaded processing

## Support

For issues related to:
- **OLMOCR integration**: Check this documentation and test scripts
- **OLMOCR itself**: Visit [AllenAI OLMOCR GitHub](https://github.com/allenai/olmocr)
- **General OCR issues**: Check existing OCR engine documentation
