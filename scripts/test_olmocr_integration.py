#!/usr/bin/env python3
"""
Test script for OLMOCR integration
Tests both local and web API modes (if available)
"""

import sys
import os
import logging
from pathlib import Path

# Add the parent directory to the path so we can import our modules
sys.path.append(str(Path(__file__).parent.parent))

from document_processor.olmocr_engine import OLMOCREngine
from document_processor.hybrid_pdf_processor import HybridPDFProcessor
from document_processor.ocr_engine import OCREngine

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_olmocr_availability():
    """Test OLMOCR availability in different modes"""
    print("🔍 Testing OLMOCR Availability")
    print("=" * 50)
    
    # Test local mode
    print("1. Testing local OLMOCR installation...")
    try:
        local_engine = OLMOCREngine(use_local=True)
        if local_engine.is_available():
            print("   ✅ Local OLMOCR is available")
            return True, "local"
        else:
            print("   ❌ Local OLMOCR is not available")
    except Exception as e:
        print(f"   ❌ Local OLMOCR failed: {e}")
    
    # Test web API mode
    print("2. Testing OLMOCR web API...")
    try:
        web_engine = OLMOCREngine(use_local=False)
        if web_engine.is_available():
            print("   ✅ OLMOCR web API is available")
            return True, "web"
        else:
            print("   ❌ OLMOCR web API is not available")
    except Exception as e:
        print(f"   ❌ OLMOCR web API failed: {e}")
    
    print("   ❌ No OLMOCR mode is available")
    return False, None

def test_olmocr_with_sample_images():
    """Test OLMOCR with sample images"""
    print("\n🖼️  Testing OLMOCR with Sample Images")
    print("=" * 50)
    
    # Find sample images
    test_images_dir = Path(__file__).parent.parent / "test_images"
    sample_images = []
    
    # Look for test images
    for pattern in ["*.png", "*.jpg", "*.jpeg"]:
        sample_images.extend(test_images_dir.glob(pattern))
    
    if not sample_images:
        print("   ❌ No sample images found in test_images directory")
        return False
    
    print(f"   Found {len(sample_images)} sample images")
    
    # Test with first available image
    test_image = sample_images[0]
    print(f"   Testing with: {test_image.name}")
    
    # Test local mode first
    try:
        local_engine = OLMOCREngine(use_local=True)
        if local_engine.is_available():
            print("   Testing local OLMOCR...")
            result = local_engine.process_image_file(str(test_image))
            if result.get('success', False):
                print("   ✅ Local OLMOCR test successful")
                print(f"   📝 Extracted text length: {len(result.get('text', ''))}")
                print(f"   🎯 Confidence: {result.get('confidence', 0):.2f}")
                return True
            else:
                print(f"   ❌ Local OLMOCR test failed: {result.get('error', 'Unknown error')}")
    except Exception as e:
        print(f"   ❌ Local OLMOCR test error: {e}")
    
    # Test web API mode
    try:
        web_engine = OLMOCREngine(use_local=False)
        if web_engine.is_available():
            print("   Testing OLMOCR web API...")
            result = web_engine.process_image_file(str(test_image))
            if result.get('success', False):
                print("   ✅ OLMOCR web API test successful")
                print(f"   📝 Extracted text length: {len(result.get('text', ''))}")
                print(f"   🎯 Confidence: {result.get('confidence', 0):.2f}")
                return True
            else:
                print(f"   ❌ OLMOCR web API test failed: {result.get('error', 'Unknown error')}")
    except Exception as e:
        print(f"   ❌ OLMOCR web API test error: {e}")
    
    print("   ❌ All OLMOCR tests failed")
    return False

def test_hybrid_processor_with_olmocr():
    """Test hybrid processor with OLMOCR integration"""
    print("\n📄 Testing Hybrid Processor with OLMOCR")
    print("=" * 50)
    
    # Find a test PDF
    test_images_dir = Path(__file__).parent.parent / "test_images"
    test_pdfs = list(test_images_dir.glob("*.pdf"))
    
    if not test_pdfs:
        print("   ❌ No test PDFs found")
        return False
    
    test_pdf = test_pdfs[0]
    print(f"   Testing with: {test_pdf.name}")
    
    # Test with OLMOCR enabled
    try:
        processor = HybridPDFProcessor(use_olmocr=True, olmocr_local=False)
        print("   Processing PDF with OLMOCR...")
        
        # Create output directory
        output_dir = test_images_dir / "olmocr_test_output"
        output_dir.mkdir(exist_ok=True)
        
        result = processor.process_hybrid_pdf(str(test_pdf), str(output_dir))
        
        if result:
            print("   ✅ Hybrid processor with OLMOCR test successful")
            print(f"   📄 Pages processed: {result.get('page_count', 0)}")
            print(f"   📝 Text pages: {result.get('text_pages', 0)}")
            print(f"   🖼️  Image pages: {result.get('image_pages', 0)}")
            print(f"   🎯 Average confidence: {result.get('average_confidence', 0):.2f}")
            return True
        else:
            print("   ❌ Hybrid processor test failed")
            return False
            
    except Exception as e:
        print(f"   ❌ Hybrid processor test error: {e}")
        return False

def compare_ocr_engines():
    """Compare OLMOCR with standard OCR engines"""
    print("\n⚖️  Comparing OCR Engines")
    print("=" * 50)
    
    # Find a test image
    test_images_dir = Path(__file__).parent.parent / "test_images"
    sample_images = []
    
    for pattern in ["*.png", "*.jpg", "*.jpeg"]:
        sample_images.extend(test_images_dir.glob(pattern))
    
    if not sample_images:
        print("   ❌ No sample images found")
        return False
    
    test_image = sample_images[0]
    print(f"   Testing with: {test_image.name}")
    
    # Test standard OCR
    print("   Testing standard OCR...")
    try:
        standard_engine = OCREngine()
        standard_result = standard_engine.process_image_file(str(test_image))
        standard_text = standard_result.get('combined_text', '')
        standard_confidence = standard_result.get('confidence', 0)
        print(f"   📝 Standard OCR text length: {len(standard_text)}")
        print(f"   🎯 Standard OCR confidence: {standard_confidence:.2f}")
    except Exception as e:
        print(f"   ❌ Standard OCR failed: {e}")
        return False
    
    # Test OLMOCR
    print("   Testing OLMOCR...")
    try:
        olmocr_engine = OLMOCREngine(use_local=False)
        if olmocr_engine.is_available():
            olmocr_result = olmocr_engine.process_image_file(str(test_image))
            if olmocr_result.get('success', False):
                olmocr_text = olmocr_result.get('text', '')
                olmocr_confidence = olmocr_result.get('confidence', 0)
                print(f"   📝 OLMOCR text length: {len(olmocr_text)}")
                print(f"   🎯 OLMOCR confidence: {olmocr_confidence:.2f}")
                
                # Compare results
                print("\n   📊 Comparison:")
                print(f"   Standard OCR: {len(standard_text)} chars, confidence {standard_confidence:.2f}")
                print(f"   OLMOCR:       {len(olmocr_text)} chars, confidence {olmocr_confidence:.2f}")
                
                if len(olmocr_text) > len(standard_text):
                    print("   ✅ OLMOCR extracted more text")
                elif len(olmocr_text) < len(standard_text):
                    print("   ⚠️  Standard OCR extracted more text")
                else:
                    print("   ➖ Similar text length")
                
                return True
            else:
                print(f"   ❌ OLMOCR failed: {olmocr_result.get('error', 'Unknown error')}")
        else:
            print("   ❌ OLMOCR not available")
    except Exception as e:
        print(f"   ❌ OLMOCR test error: {e}")
    
    return False

def main():
    """Main test function"""
    print("🧪 OLMOCR Integration Test Suite")
    print("=" * 60)
    
    # Test 1: Availability
    available, mode = test_olmocr_availability()
    if not available:
        print("\n❌ OLMOCR is not available in any mode")
        print("   This could be due to:")
        print("   - No local OLMOCR installation")
        print("   - No internet connection for web API")
        print("   - Missing dependencies")
        return False
    
    print(f"\n✅ OLMOCR is available in {mode} mode")
    
    # Test 2: Sample image processing
    if not test_olmocr_with_sample_images():
        print("\n❌ OLMOCR sample image test failed")
        return False
    
    # Test 3: Hybrid processor integration
    if not test_hybrid_processor_with_olmocr():
        print("\n❌ Hybrid processor with OLMOCR test failed")
        return False
    
    # Test 4: Engine comparison
    if not compare_ocr_engines():
        print("\n❌ OCR engine comparison test failed")
        return False
    
    print("\n🎉 All OLMOCR integration tests passed!")
    print("\n📋 Summary:")
    print("   ✅ OLMOCR engine created and integrated")
    print("   ✅ Hybrid processor updated with OLMOCR support")
    print("   ✅ Test script validates functionality")
    print("   ✅ Ready for use in your document processing pipeline")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

