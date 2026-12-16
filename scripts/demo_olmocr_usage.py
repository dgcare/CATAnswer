#!/usr/bin/env python3
"""
Demo script showing how to use OLMOCR integration
This script demonstrates the proper way to check for OLMOCR availability
and use it when available, with graceful fallback to standard OCR.
"""

import sys
import os
from pathlib import Path

# Add the parent directory to the path so we can import our modules
sys.path.append(str(Path(__file__).parent.parent))

from document_processor.olmocr_engine import OLMOCREngine
from document_processor.ocr_engine import OCREngine
from document_processor.hybrid_pdf_processor import HybridPDFProcessor

def demo_olmocr_usage():
    """Demonstrate OLMOCR usage with proper availability checking"""
    print("🔍 OLMOCR Integration Demo")
    print("=" * 50)
    
    # Check if OLMOCR is available locally
    print("1. Checking OLMOCR availability...")
    olmocr_engine = OLMOCREngine(use_local=True)
    
    if olmocr_engine.is_available():
        print("   ✅ OLMOCR is available locally!")
        print("   🚀 You can use OLMOCR for high-accuracy OCR processing")
        
        # Show how to use OLMOCR
        print("\n2. OLMOCR Usage Example:")
        print("   ```python")
        print("   from document_processor.olmocr_engine import OLMOCREngine")
        print("   ")
        print("   # Initialize OLMOCR")
        print("   engine = OLMOCREngine(use_local=True)")
        print("   ")
        print("   # Process an image")
        print("   results = engine.process_image_file('your_image.png')")
        print("   if results['success']:")
        print("       print(f'Text: {results[\"text\"]}')")
        print("       print(f'Confidence: {results[\"confidence\"]}')")
        print("   ```")
        
        # Show hybrid processor usage
        print("\n3. Hybrid Processor with OLMOCR:")
        print("   ```python")
        print("   from document_processor.hybrid_pdf_processor import HybridPDFProcessor")
        print("   ")
        print("   # Initialize with OLMOCR")
        print("   processor = HybridPDFProcessor(use_olmocr=True, olmocr_local=True)")
        print("   ")
        print("   # Process PDF")
        print("   results = processor.process_hybrid_pdf('document.pdf', 'output_dir')")
        print("   ```")
        
    else:
        print("   ❌ OLMOCR is not available locally")
        print("   💡 To use OLMOCR, you need to:")
        print("     1. Install OLMOCR locally (requires 20GB+ GPU VRAM)")
        print("     2. Or use the web interface at https://olmocr.org")
        
        # Show fallback to standard OCR
        print("\n2. Fallback to Standard OCR:")
        print("   ```python")
        print("   from document_processor.ocr_engine import OCREngine")
        print("   ")
        print("   # Use standard OCR as fallback")
        print("   engine = OCREngine()")
        print("   results = engine.process_image_file('your_image.png')")
        print("   ```")
    
    # Show graceful fallback pattern
    print("\n3. Graceful Fallback Pattern:")
    print("   ```python")
    print("   def process_with_best_ocr(image_path):")
    print("       # Try OLMOCR first")
    print("       olmocr_engine = OLMOCREngine(use_local=True)")
    print("       if olmocr_engine.is_available():")
    print("           results = olmocr_engine.process_image_file(image_path)")
    print("           if results['success']:")
    print("               return results")
    print("       ")
    print("       # Fallback to standard OCR")
    print("       standard_engine = OCREngine()")
    print("       return standard_engine.process_image_file(image_path)")
    print("   ```")
    
    # Show installation instructions
    print("\n4. Installation Instructions:")
    print("   For local OLMOCR installation:")
    print("   ```bash")
    print("   # 1. Install system dependencies")
    print("   sudo apt-get install poppler-utils ttf-mscorefonts-installer")
    print("   ")
    print("   # 2. Create conda environment")
    print("   conda create -n olmocr python=3.11")
    print("   conda activate olmocr")
    print("   ")
    print("   # 3. Install OLMOCR")
    print("   git clone https://github.com/allenai/olmocr.git")
    print("   cd olmocr")
    print("   pip install -e .[gpu]")
    print("   ```")
    print("   ")
    print("   For web interface:")
    print("   - Visit https://olmocr.org")
    print("   - Upload your images/PDFs directly")
    print("   - Download extracted text")
    
    # Show current status
    print("\n5. Current Status:")
    print(f"   OLMOCR Local: {'✅ Available' if olmocr_engine.is_available() else '❌ Not Available'}")
    
    # Test standard OCR as fallback
    print("\n6. Testing Standard OCR Fallback:")
    try:
        standard_engine = OCREngine()
        print("   ✅ Standard OCR engine initialized successfully")
        print("   📝 You can use standard OCR for immediate processing")
    except Exception as e:
        print(f"   ❌ Standard OCR failed: {e}")
    
    print("\n🎉 Demo completed!")
    print("   Check the documentation at docs/OLMOCR_INTEGRATION.md for more details")

if __name__ == "__main__":
    demo_olmocr_usage()

