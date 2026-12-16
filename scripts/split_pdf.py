#!/usr/bin/env python3
"""
Simple script to test PDF splitting functionality.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from document_processor.pdf_splitter import PDFSplitter


def main():
    # Initialize the splitter
    splitter = PDFSplitter()
    
    # Test with your sample PDF
    input_pdf = "test_images/Lighthouse Grammar 6.pdf"
    
    if not os.path.exists(input_pdf):
        print(f"Test PDF not found: {input_pdf}")
        print("Please place a PDF file in the test_images directory.")
        return
    
    print("🔍 Analyzing PDF structure...")
    analysis = splitter.analyze_pdf_structure(input_pdf)
    
    print(f"\n📊 Analysis Results:")
    print(f"Total pages: {analysis['total_pages']}")
    print(f"Double-page spreads: {analysis['double_page_count']}")
    print(f"Recommended action: {analysis['recommended_action']}")
    
    if analysis['recommended_action'] == 'split_needed':
        print(f"Estimated output pages: {analysis['estimated_output_pages']}")
    
    print("\n📄 Page-by-page analysis:")
    for page_info in analysis['pages_analysis']:
        status = "🖼️ DOUBLE-PAGE" if page_info['is_double_page'] else "📄 SINGLE-PAGE"
        print(f"  Page {page_info['page_number']}: {status} "
              f"({page_info['width']:.1f}x{page_info['height']:.1f})")
    
    # Ask user if they want to proceed with splitting
    if analysis['double_page_count'] > 0:
        print(f"\n🤔 Found {analysis['double_page_count']} double-page spreads.")
        response = input("Do you want to split them? (y/n): ").lower().strip()
        
        if response in ['y', 'yes']:
            print("\n✂️ Splitting PDF...")
            output_dir = "output/split_pages"
            
            try:
                output_files = splitter.split_double_page_pdf(
                    input_pdf, 
                    output_dir, 
                    'vertical',  # left/right split
                    0,           # no overlap
                    force_split=True,
                    combine_output=True,
                    save_individual_files=False
                )
                
                print(f"\n✅ Successfully split PDF into {len(output_files)} files:")
                for file_path in output_files:
                    print(f"  📄 {file_path}")
                    
            except Exception as e:
                print(f"❌ Error during splitting: {e}")
        else:
            print("Skipping split operation.")
    else:
        print("\n✅ No double-page spreads detected. No splitting needed.")


if __name__ == "__main__":
    main()
