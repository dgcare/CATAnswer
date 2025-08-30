#!/usr/bin/env python3
"""
Step-by-step debug script for layout-preserving OCR
"""

import os
import sys
import logging
from document_processor.layout_preserving_ocr import LayoutPreservingOCREngine
from document_processor.ocr_engine import OCREngine

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_step_1():
    """Test 1: Basic imports and initialization"""
    logger.info("=" * 50)
    logger.info("STEP 1: Testing imports and initialization")
    logger.info("=" * 50)
    
    try:
        ocr_engine = OCREngine()
        logger.info("✅ OCR Engine initialized")
        
        layout_ocr = LayoutPreservingOCREngine(ocr_engine=ocr_engine)
        logger.info("✅ Layout OCR Engine initialized")
        
        return True
    except Exception as e:
        logger.error(f"❌ Step 1 failed: {e}")
        return False

def test_step_2():
    """Test 2: Check if PDF exists"""
    logger.info("=" * 50)
    logger.info("STEP 2: Checking PDF file")
    logger.info("=" * 50)
    
    input_pdf = "test_images/Lighthouse Grammar 6.pdf"
    
    if os.path.exists(input_pdf):
        logger.info(f"✅ PDF found: {input_pdf}")
        file_size = os.path.getsize(input_pdf)
        logger.info(f"   File size: {file_size:,} bytes")
        return True
    else:
        logger.error(f"❌ PDF not found: {input_pdf}")
        return False

def test_step_3():
    """Test 3: Test OCR on a simple image"""
    logger.info("=" * 50)
    logger.info("STEP 3: Testing OCR on simple image")
    logger.info("=" * 50)
    
    try:
        ocr_engine = OCREngine()
        
        # Create a simple test image (white background with black text)
        from PIL import Image, ImageDraw, ImageFont
        import numpy as np
        
        # Create a simple test image
        img = Image.new('RGB', (400, 100), color='white')
        draw = ImageDraw.Draw(img)
        
        # Add some text
        try:
            # Try to use a default font
            draw.text((10, 10), "Test OCR Text", fill='black')
        except:
            # If font fails, just draw some shapes
            draw.rectangle([10, 10, 390, 90], outline='black', width=2)
            draw.text((20, 20), "OCR Test", fill='black')
        
        logger.info(f"✅ Test image created: {img.size}")
        
        # Test OCR
        ocr_result = ocr_engine.extract_text_hybrid(img)
        logger.info(f"✅ OCR test completed")
        logger.info(f"   Result: {ocr_result}")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Step 3 failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_step_4():
    """Test 4: Test PDF analysis (without OCR)"""
    logger.info("=" * 50)
    logger.info("STEP 4: Testing PDF analysis")
    logger.info("=" * 50)
    
    try:
        input_pdf = "test_images/Lighthouse Grammar 6.pdf"
        ocr_engine = OCREngine()
        layout_ocr = LayoutPreservingOCREngine(ocr_engine=ocr_engine)
        
        logger.info("Starting PDF analysis...")
        layout_data = layout_ocr.analyze_pdf_layout(input_pdf)
        
        logger.info(f"✅ PDF analysis completed")
        logger.info(f"   Pages analyzed: {len(layout_data)}")
        
        # Show first page details
        if layout_data:
            first_page = list(layout_data.values())[0]
            logger.info(f"   First page: {first_page.page_number}")
            logger.info(f"   Content type: {first_page.content_type}")
            logger.info(f"   Text blocks: {len(first_page.text_blocks)}")
            logger.info(f"   Image blocks: {len(first_page.image_blocks)}")
            
            if first_page.image_blocks:
                first_image = first_page.image_blocks[0]
                logger.info(f"   First image size: {len(first_image.image_data):,} bytes")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Step 4 failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Run all test steps"""
    logger.info("🚀 Starting Step-by-Step Debug")
    
    steps = [
        test_step_1,
        test_step_2,
        test_step_3,
        test_step_4
    ]
    
    for i, step in enumerate(steps, 1):
        logger.info(f"\n🔄 Running Step {i}...")
        success = step()
        
        if not success:
            logger.error(f"❌ Step {i} failed, stopping debug")
            return False
        
        logger.info(f"✅ Step {i} completed successfully")
    
    logger.info("\n🎉 All steps completed successfully!")
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
