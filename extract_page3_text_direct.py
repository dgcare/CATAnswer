#!/usr/bin/env python3
"""
Extract OCR text from 3rd page directly from the engine
"""

import os
import sys
from document_processor.layout_preserving_ocr import LayoutPreservingOCREngine
from document_processor.ocr_engine import OCREngine

def main():
    input_pdf = "test_images/Lighthouse Grammar 6.pdf"
    
    if not os.path.exists(input_pdf):
        print(f"❌ PDF not found: {input_pdf}")
        return
    
    print("🔍 Loading OCR results for 3rd page...")
    
    try:
        # Initialize engines
        ocr_engine = OCREngine()
        layout_ocr = LayoutPreservingOCREngine(ocr_engine=ocr_engine)
        
        # Analyze PDF layout (this loads the data into memory)
        print("📊 Analyzing PDF layout...")
        layout_data = layout_ocr.analyze_pdf_layout(input_pdf)
        
        # Run OCR on images
        print("🔍 Running OCR on images...")
        layout_ocr.run_ocr_on_images()
        
        # Get 3rd page (page number 3)
        if 3 in layout_data:
            page3 = layout_data[3]
            
            print("=" * 60)
            print("📄 OCR TEXT FROM 3RD PAGE")
            print("=" * 60)
            print(f"📖 Page Number: {page3.page_number}")
            print(f"📊 Content Type: {page3.content_type}")
            print(f"🖼️  Image Blocks: {len(page3.image_blocks)}")
            print(f"📝 Text Blocks: {len(page3.text_blocks)}")
            
            if page3.image_blocks:
                image_block = page3.image_blocks[0]  # First (and only) image block
                
                print(f"\n🔍 OCR Results:")
                print(f"   Text Length: {len(image_block.ocr_text)} characters")
                print(f"   Confidence: {image_block.confidence}")
                
                print("\n" + "=" * 60)
                print("📝 EXTRACTED OCR TEXT:")
                print("=" * 60)
                
                if image_block.ocr_text:
                    print(image_block.ocr_text)
                else:
                    print("❌ No OCR text extracted")
                    
            else:
                print("❌ No image blocks found on page 3")
                
        else:
            print(f"❌ Page 3 not found. Available pages: {list(layout_data.keys())}")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    print("=" * 60)

if __name__ == "__main__":
    main()
