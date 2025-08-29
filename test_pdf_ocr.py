#!/usr/bin/env python3
"""
Test PDF OCR Extraction
Show extracted text from a few pages of the scanned PDF
"""

import fitz  # PyMuPDF
from PIL import Image
import io
import numpy as np
from pathlib import Path
import sys

# Add the project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from document_processor.ocr_engine import OCREngine

def test_pdf_ocr():
    """Test OCR on a few pages of the PDF"""
    print("🔍 Testing OCR on 'Lighthouse Grammar 6.pdf'")
    print("=" * 60)
    
    try:
        # Initialize OCR engine
        ocr_engine = OCREngine()
        print("✅ OCR Engine initialized")
        
        # Open PDF
        pdf_path = "test_images/Lighthouse Grammar 6.pdf"
        doc = fitz.open(pdf_path)
        page_count = len(doc)
        print(f"📄 PDF opened: {page_count} pages")
        
        # Test first 3 pages
        for page_num in range(min(3, page_count)):
            print(f"\n📖 Processing Page {page_num + 1}:")
            print("-" * 40)
            
            try:
                # Get page
                page = doc.load_page(page_num)
                
                # Convert page to image
                mat = fitz.Matrix(2.0, 2.0)  # 2x zoom for better quality
                pix = page.get_pixmap(matrix=mat)
                
                # Convert to PIL Image
                img_data = pix.tobytes("png")
                img = Image.open(io.BytesIO(img_data))
                
                print(f"  🖼️  Image size: {img.size}")
                
                # Run OCR
                print("  🤖 Running OCR...")
                ocr_result = ocr_engine.process_image_array(img)
                
                if 'error' in ocr_result:
                    print(f"  ❌ OCR Error: {ocr_result['error']}")
                    continue
                
                # Get text content
                combined_text = ocr_result.get('combined_text', '')
                tesseract_text = ocr_result.get('tesseract_text', '')
                easyocr_text = ocr_result.get('easyocr_text', '')
                confidence = ocr_result.get('confidence', 0.0)
                
                print(f"  📝 Text length: {len(combined_text)} characters")
                print(f"  📊 Confidence: {confidence:.2f}")
                
                # Show text preview
                if combined_text:
                    preview = combined_text[:300]
                    if len(combined_text) > 300:
                        preview += "..."
                    print(f"  📄 Text preview:")
                    print(f"    {preview}")
                else:
                    print("  📄 No text extracted")
                
                # Show individual engine results
                if tesseract_text:
                    print(f"  🔤 Tesseract: {len(tesseract_text)} chars")
                if easyocr_text:
                    print(f"  🤖 EasyOCR: {len(easyocr_text)} chars")
                
                # Free memory
                pix = None
                
            except Exception as e:
                print(f"  ❌ Error processing page {page_num + 1}: {e}")
        
        doc.close()
        print("\n✅ OCR testing completed!")
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_pdf_ocr()
