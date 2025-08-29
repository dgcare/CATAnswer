#!/usr/bin/env python3
"""
Test PaddleOCR on M1 Mac with Python 3.10.14
Using the correct setup from the M1 Mac installation guide
"""

import fitz  # PyMuPDF
from PIL import Image
import io
import numpy as np
from pathlib import Path
import sys

# Set up the correct Python environment
import os
os.environ['PATH'] = "/opt/homebrew/bin:" + os.environ.get('PATH', '')
os.environ['PATH'] = os.path.expanduser("~/.pyenv/bin:") + os.environ.get('PATH', '')

# Add the project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def test_paddleocr_m1_mac():
    """Test PaddleOCR on M1 Mac with correct setup"""
    print("🚀 Testing PaddleOCR on M1 Mac with Python 3.10.14...")
    print("=" * 70)
    
    try:
        # Initialize PaddleOCR
        print("🔧 Initializing PaddleOCR...")
        from paddleocr import PaddleOCR
        
        ocr = PaddleOCR(
            lang='ch'  # Chinese language
        )
        print("✅ PaddleOCR initialized successfully!")
        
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
                
                # Run PaddleOCR
                print("  🤖 Running PaddleOCR...")
                results = ocr.ocr(np.array(img))
                
                if results and results[0]:
                    # Process results
                    extracted_text = []
                    total_confidence = 0.0
                    text_count = 0
                    
                    for line in results[0]:
                        if line and len(line) >= 2:
                            text_info = line[1]
                            if text_info and len(text_info) >= 2:
                                text = text_info[0]  # The actual text
                                confidence = text_info[1]  # Confidence score
                                
                                if text and text.strip():
                                    extracted_text.append({
                                        'text': text.strip(),
                                        'confidence': float(confidence),
                                        'bbox': line[0] if line[0] else None
                                    })
                                    total_confidence += float(confidence)
                                    text_count += 1
                    
                    # Calculate average confidence
                    avg_confidence = total_confidence / text_count if text_count > 0 else 0.0
                    
                    # Combine all text
                    combined_text = ' '.join([item['text'] for item in extracted_text])
                    
                    print(f"  📝 Text length: {len(combined_text)} characters")
                    print(f"  📊 Confidence: {avg_confidence:.2f}")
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
                else:
                    print("  📄 No text extracted")
                
                # Free memory
                pix = None
                
            except Exception as e:
                print(f"  ❌ Error processing page {page_num + 1}: {e}")
        
        doc.close()
        print("\n✅ PaddleOCR M1 Mac testing completed!")
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_paddleocr_m1_mac()
