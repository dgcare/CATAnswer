#!/usr/bin/env python3
"""
Layout-Preserving OCR PDF Processor
Processes PDFs while maintaining original layout and adding OCR text
"""

import os
import sys
import logging
from pathlib import Path
from document_processor.layout_preserving_ocr import LayoutPreservingOCREngine
from document_processor.ocr_engine import OCREngine

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def main():
    """Main processing function"""
    
    # Input PDF path
    input_pdf = "test_images/Lighthouse Grammar 6.pdf"
    
    # Check if input file exists
    if not os.path.exists(input_pdf):
        logger.error(f"Input PDF not found: {input_pdf}")
        sys.exit(1)
    
    # Output paths
    output_dir = "output_layout_preserved"
    os.makedirs(output_dir, exist_ok=True)
    
    output_pdf = os.path.join(output_dir, "Lighthouse_Grammar_6_OCR_Enhanced.pdf")
    layout_summary_file = os.path.join(output_dir, "layout_analysis_summary.json")
    
    logger.info("🚀 Starting Layout-Preserving OCR Processing")
    logger.info(f"📥 Input: {input_pdf}")
    logger.info(f"📤 Output: {output_pdf}")
    
    try:
        # Step 1: Initialize OCR Engine
        logger.info("🔧 Initializing OCR Engine...")
        ocr_engine = OCREngine()
        
        # Step 2: Initialize Layout-Preserving OCR Engine
        logger.info("🔧 Initializing Layout-Preserving OCR Engine...")
        layout_ocr = LayoutPreservingOCREngine(ocr_engine=ocr_engine)
        
        # Step 3: Analyze PDF Layout
        logger.info("📊 Analyzing PDF Layout...")
        layout_data = layout_ocr.analyze_pdf_layout(input_pdf)
        
        # Step 4: Run OCR on Images
        logger.info("🔍 Running OCR on Images...")
        layout_ocr.run_ocr_on_images()
        
        # Step 5: Export Layout-Preserved PDF
        logger.info("📄 Exporting Layout-Preserved PDF...")
        output_path = layout_ocr.export_layout_preserved_pdf(output_pdf)
        
        # Step 6: Generate Summary
        logger.info("📋 Generating Layout Summary...")
        summary = layout_ocr.get_layout_summary()
        
        # Save summary to file
        import json
        with open(layout_summary_file, 'w', encoding='utf-8') as f:
            json.dump(summary, f, indent=2, ensure_ascii=False)
        
        # Print summary
        logger.info("=" * 60)
        logger.info("🎉 PROCESSING COMPLETE!")
        logger.info("=" * 60)
        logger.info(f"📊 Total Pages: {summary['total_pages']}")
        logger.info(f"📝 Text Blocks: {summary['text_blocks_count']}")
        logger.info(f"🖼️  Image Blocks: {summary['image_blocks_count']}")
        logger.info(f"📊 Table Blocks: {summary['table_blocks_count']}")
        logger.info(f"🔍 Pages with OCR: {summary['pages_with_ocr']}")
        logger.info("=" * 60)
        
        # Print content type breakdown
        for content_type, count in summary['content_types'].items():
            logger.info(f"📄 {content_type.title()} Pages: {count}")
        
        logger.info("=" * 60)
        logger.info(f"📁 Output PDF: {output_path}")
        logger.info(f"📁 Layout Summary: {layout_summary_file}")
        logger.info("=" * 60)
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Processing failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
