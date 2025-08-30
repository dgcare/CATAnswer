#!/usr/bin/env python3
"""
Extract OCR text from 3rd page
"""

import json
import os

def main():
    # Check if the layout summary exists
    summary_file = "output_layout_preserved/layout_analysis_summary.json"
    
    if not os.path.exists(summary_file):
        print("❌ Layout summary file not found. Please run the OCR process first.")
        return
    
    # Read the summary
    with open(summary_file, 'r', encoding='utf-8') as f:
        summary = json.load(f)
    
    print("=" * 60)
    print("📄 OCR TEXT FROM 3RD PAGE")
    print("=" * 60)
    
    # Find page 3 (index 2 since pages are 0-indexed in the summary)
    if 'processing_summary' in summary and len(summary['processing_summary']) > 2:
        page3 = summary['processing_summary'][2]  # 3rd page (index 2)
        
        print(f"📖 Page Number: {page3['page_number']}")
        print(f"📊 Page Type: {page3['page_type']}")
        print(f"🔍 OCR Status: {page3['ocr_status']}")
        print(f"📏 Text Length: {page3['ocr_text_length']} characters")
        print("\n" + "=" * 60)
        print("📝 EXTRACTED OCR TEXT:")
        print("=" * 60)
        
        # Display the full OCR text
        if 'ocr_text_sample' in page3:
            print(page3['ocr_text_sample'])
        else:
            print("❌ No OCR text found in summary")
            
    else:
        print("❌ Page 3 not found in summary")
        print(f"Available pages: {len(summary.get('processing_summary', []))}")
    
    print("=" * 60)

if __name__ == "__main__":
    main()
