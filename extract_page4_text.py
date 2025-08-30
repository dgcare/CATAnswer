#!/usr/bin/env python3
"""
Extract OCR text from page_004.png
"""

import os
import sys
import logging
from pathlib import Path
from document_processor.ocr_engine import OCREngine
from PIL import Image

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def extract_text_from_image(image_path: str):
    """
    Extracts text from a single image using the OCR engine.
    """
    if not os.path.exists(image_path):
        logger.error(f"Image file not found: {image_path}")
        return

    logger.info(f"🔍 Extracting text from image: {image_path}")

    try:
        # Initialize OCR engine
        ocr_engine = OCREngine()
        
        # Load the image
        pil_image = Image.open(image_path).convert("RGB")
        logger.info(f"✅ Image loaded: {pil_image.size}")

        # Extract text using the hybrid OCR method
        ocr_results = ocr_engine.extract_text_hybrid(pil_image)
        
        logger.info("✅ Text extraction completed")
        
        print("\n" + "=" * 60)
        print(f"📄 EXTRACTED TEXT FROM {os.path.basename(image_path)}")
        print("=" * 60)
        
        if ocr_results:
            # Display the full OCR results structure
            print("🔍 Full OCR Results Structure:")
            print(f"   Type: {type(ocr_results)}")
            print(f"   Content: {ocr_results}")
            
            # Extract and display the text
            if hasattr(ocr_results, 'get'):
                # Dictionary format
                combined_text = ocr_results.get('combined_text', '')
                tesseract_text = ocr_results.get('tesseract_text', '')
                easyocr_text = ocr_results.get('easyocr_text', '')
                
                print(f"\n📝 Tesseract Text:")
                print(tesseract_text)
                print(f"\n📝 EasyOCR Text:")
                print(easyocr_text)
                print(f"\n📝 Combined Text:")
                print(combined_text)
                
            elif isinstance(ocr_results, str):
                # String format
                print(f"\n📝 Extracted Text:")
                print(ocr_results)
            else:
                print(f"\n📝 Raw Results:")
                print(ocr_results)
        else:
            print("❌ No text extracted from the image.")
            
    except Exception as e:
        logger.error(f"Error during text extraction from {image_path}: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    # Path to page_004.png
    image_file = "temp_images/page_004.png"
    
    if os.path.exists(image_file):
        extract_text_from_image(image_file)
    else:
        print(f"❌ Image file not found: {image_file}")
        print("Available images in temp_images:")
        if os.path.exists("temp_images"):
            for f in os.listdir("temp_images"):
                if f.endswith('.png'):
                    print(f"   - {f}")
