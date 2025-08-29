#!/usr/bin/env python3
"""
OCR Validation Test Runner
Tests the OCR engine's ability to recognize Chinese text and handwriting
"""

import sys
import os
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from document_processor.ocr_testing import run_ocr_validation

def main():
    """Main function to run OCR validation"""
    print("🔍 OCR Validation Test Runner")
    print("=" * 50)
    print("Testing OCR engine for Chinese text and handwriting recognition...")
    print()
    
    try:
        # Run OCR validation tests
        results = run_ocr_validation()
        
        if results:
            print("\n✅ OCR validation completed successfully!")
            print(f"📊 Test results saved to: test_images/ocr_test_results.json")
            
            # Check if system is ready for production
            summary = results.get('test_summary', {})
            successful_tests = summary.get('successful_tests', 0)
            total_tests = summary.get('total_tests', 0)
            
            if successful_tests == total_tests:
                print("🎉 All OCR tests passed! System is ready for production use.")
            else:
                print(f"⚠️  {successful_tests}/{total_tests} tests passed. Review results before production use.")
        else:
            print("❌ OCR validation failed. Check logs for details.")
            return 1
            
    except Exception as e:
        print(f"❌ Error running OCR validation: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
