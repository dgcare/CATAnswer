#!/usr/bin/env python3
"""
Test PaddleOCR on individual PDF pages
Process pages as images to avoid bus errors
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

from document_processor.paddle_ocr_engine import PaddleOCREngine

def test_paddle_ocr_pages():
    """Test PaddleOCR on individual PDF pages"""
    print("🔍 Testing PaddleOCR on 'Lighthouse Grammar 6.pdf' pages")
    print("=" * 70)
    
    try:
        # Initialize PaddleOCR engine
        print("🚀 Initializing PaddleOCR...")
        ocr_engine = PaddleOCREngine()
        print("✅ PaddleOCR initialized successfully")
        
        # Open PDF
        pdf_path = "test_images/Lighthouse Grammar 6.pdf"
        doc = fitz.open(pdf_path)
        page_count = len(doc)
        print(f"📄 PDF opened: {page_count} pages")
        
        # Test first 3 pages
        for page_num in range(min(3, page_count)):
            print(f"\n📖 Processing Page {page_num + 1}:")
            print("-" * 50)
            
            try:
                # Get page
                page = doc.load_page(page_num)
                
                # Convert page to image with high resolution
                mat = fitz.Matrix(3.0, 3.0)  # 3x zoom for better quality
                pix = page.get_pixmap(matrix=mat)
                
                # Convert to PIL Image
                img_data = pix.tobytes("png")
                img = Image.open(io.BytesIO(img_data))
                
                print(f"  🖼️  Image size: {img.size}")
                
                # Run OCR
                print("  🤖 Running PaddleOCR...")
                ocr_result = ocr_engine.process_image_array(img)
                
                if 'error' in ocr_result:
                    print(f"  ❌ OCR Error: {ocr_result['error']}")
                    continue
                
                # Get text content
                combined_text = ocr_result.get('combined_text', '')
                confidence = ocr_result.get('confidence', 0.0)
                text_count = ocr_result.get('text_count', 0)
                
                print(f"  📝 Text length: {len(combined_text)} characters")
                print(f"  📊 Confidence: {confidence:.2f}")
                print(f"  🔤 Text blocks detected: {text_count}")
                
                # Show text preview
                if combined_text:
                    preview = combined_text[:400]
                    if len(combined_text) > 400:
                        preview += "..."
                    print(f"  📄 Text preview:")
                    print(f"    {preview}")
                else:
                    print("  📄 No text extracted")
                
                # Free memory
                pix = None
                
            except Exception as e:
                print(f"  ❌ Error processing page {page_num + 1}: {e}")
        
        doc.close()
        print("\n✅ PaddleOCR testing completed!")
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_paddle_ocr_pages()
