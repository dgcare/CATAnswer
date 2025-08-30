#!/usr/bin/env python3
"""
Debug OCR Results - Check what's actually being extracted
"""

import os
import sys
import logging
from document_processor.layout_preserving_ocr import LayoutPreservingOCREngine
from document_processor.ocr_engine import OCREngine

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def main():
    """Debug OCR results"""
    
    input_pdf = "test_images/Lighthouse Grammar 6.pdf"
    
    if not os.path.exists(input_pdf):
        logger.error(f"Input PDF not found: {input_pdf}")
        sys.exit(1)
    
    logger.info("🔍 Debugging OCR Results")
    logger.info(f"📥 Input: {input_pdf}")
    
    try:
        # Initialize engines
        ocr_engine = OCREngine()
        layout_ocr = LayoutPreservingOCREngine(ocr_engine=ocr_engine)
        
        # Analyze PDF layout
        logger.info("📊 Analyzing PDF Layout...")
        layout_data = layout_ocr.analyze_pdf_layout(input_pdf)
        
        # Run OCR on images
        logger.info("🔍 Running OCR on Images...")
        layout_ocr.run_ocr_on_images()
        
        # Debug: Check OCR results for each page
        logger.info("=" * 60)
        logger.info("🔍 OCR RESULTS DEBUG")
        logger.info("=" * 60)
        
        for page_num in sorted(layout_data.keys()):
            page_layout = layout_data[page_num]
            logger.info(f"📄 Page {page_num}:")
            logger.info(f"   Content Type: {page_layout.content_type}")
            logger.info(f"   Text Blocks: {len(page_layout.text_blocks)}")
            logger.info(f"   Image Blocks: {len(page_layout.image_blocks)}")
            
            for i, image_block in enumerate(page_layout.image_blocks):
                logger.info(f"   Image {i+1}:")
                logger.info(f"     Position: ({image_block.x0:.1f}, {image_block.y0:.1f}) to ({image_block.x1:.1f}, {image_block.y1:.1f})")
                logger.info(f"     Size: {image_block.width:.1f} x {image_block.height:.1f}")
                logger.info(f"     OCR Text: '{image_block.ocr_text[:100]}{'...' if len(image_block.ocr_text) > 100 else ''}'")
                logger.info(f"     Confidence: {image_block.confidence}")
                logger.info(f"     Image Data Size: {len(image_block.image_data)} bytes")
            
            logger.info("")
        
        # Test OCR on a single image
        logger.info("=" * 60)
        logger.info("🧪 TESTING OCR ON SINGLE IMAGE")
        logger.info("=" * 60)
        
        if layout_data:
            first_page = list(layout_data.values())[0]
            if first_page.image_blocks:
                first_image = first_page.image_blocks[0]
                
                logger.info(f"Testing OCR on first image from page {first_page.page_number}")
                logger.info(f"Image size: {len(first_image.image_data)} bytes")
                
                # Convert to PIL Image
                from PIL import Image
                import io
                
                pil_image = Image.open(io.BytesIO(first_image.image_data))
                logger.info(f"PIL Image mode: {pil_image.mode}")
                logger.info(f"PIL Image size: {pil_image.size}")
                
                # Test OCR directly
                logger.info("Testing OCR directly...")
                try:
                    ocr_result = ocr_engine.extract_text_hybrid(pil_image)
                    logger.info(f"Direct OCR result: {ocr_result}")
                    
                    if ocr_result and len(ocr_result) > 0:
                        logger.info("✅ OCR is working!")
                        # Update the image block
                        combined_text = " ".join([item[1] for item in ocr_result])
                        first_image.ocr_text = combined_text
                        first_image.confidence = 0.8
                        logger.info(f"Updated OCR text: '{combined_text}'")
                    else:
                        logger.warning("⚠️ OCR returned no results")
                        
                except Exception as e:
                    logger.error(f"❌ Direct OCR failed: {e}")
                    import traceback
                    traceback.print_exc()
        
        logger.info("=" * 60)
        logger.info("🔍 DEBUG COMPLETE")
        logger.info("=" * 60)
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Debug failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
