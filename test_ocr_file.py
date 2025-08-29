#!/usr/bin/env python3
"""
OCR File Testing Script
Test the OCR engine with your own files (images, PDFs, DOCX)
"""

import sys
import os
from pathlib import Path
import argparse

# Add the project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from document_processor.ocr_engine import OCREngine
from document_processor.document_parser import DocumentParser

def test_image_file(image_path: str):
    """Test OCR with an image file"""
    print(f"🔍 Testing OCR with image: {image_path}")
    print("=" * 60)
    
    try:
        # Initialize OCR engine
        ocr_engine = OCREngine()
        
        # Process the image
        print("Processing image with OCR...")
        results = ocr_engine.process_image_file(image_path)
        
        if 'error' in results:
            print(f"❌ Error: {results['error']}")
            return
        
        # Display results
        print(f"✅ OCR completed successfully!")
        print(f"📊 Confidence Score: {results.get('confidence', 'N/A'):.2f}")
        print()
        
        print("📝 EXTRACTED TEXT:")
        print("-" * 40)
        print(results.get('combined_text', 'No text extracted'))
        print()
        
        # Show individual engine results
        if results.get('tesseract_text'):
            print("🔤 Tesseract Results:")
            print("-" * 20)
            print(results['tesseract_text'][:200] + "..." if len(results['tesseract_text']) > 200 else results['tesseract_text'])
            print()
        
        if results.get('easyocr_text'):
            print("🤖 EasyOCR Results:")
            print("-" * 20)
            print(results['easyocr_text'][:200] + "..." if len(results['easyocr_text']) > 200 else results['easyocr_text'])
            print()
        
        # Save results to file
        output_file = f"ocr_results_{Path(image_path).stem}.txt"
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(f"OCR Results for: {image_path}\n")
            f.write("=" * 50 + "\n\n")
            f.write("Combined Text:\n")
            f.write(results.get('combined_text', 'No text extracted'))
            f.write("\n\nTesseract Text:\n")
            f.write(results.get('tesseract_text', 'No text extracted'))
            f.write("\n\nEasyOCR Text:\n")
            f.write(results.get('easyocr_text', 'No text extracted'))
        
        print(f"💾 Results saved to: {output_file}")
        
    except Exception as e:
        print(f"❌ Error testing image: {e}")

def test_document_file(file_path: str):
    """Test document parsing with PDF/DOCX files"""
    print(f"📄 Testing document parsing: {file_path}")
    print("=" * 60)
    
    try:
        # Initialize document parser
        parser = DocumentParser()
        
        # Get document summary
        print("Analyzing document...")
        summary = parser.get_document_summary(file_path)
        
        print(f"✅ Document analyzed successfully!")
        print(f"📊 Document Type: {summary['document_type']}")
        print(f"📄 File Path: {summary['file_path']}")
        print(f"🔐 Document Hash: {summary['document_hash'][:16]}...")
        print()
        
        if summary['document_type'] == 'pdf':
            print(f"📖 Pages: {summary['page_count']}")
            print(f"📝 Total Text Length: {summary['total_text_length']:,} characters")
            print(f"🖼️  Total Images: {summary['total_images']}")
        else:  # docx
            print(f"📝 Paragraphs: {summary['paragraphs_count']}")
            print(f"📊 Tables: {summary['tables_count']}")
            print(f"📝 Total Text Length: {summary['total_text_length']:,} characters")
        
        print()
        
        # Extract text content
        print("📝 EXTRACTED TEXT CONTENT:")
        print("-" * 40)
        text_content = parser.extract_text_only(file_path)
        
        # Show first 500 characters
        preview = text_content[:500]
        if len(text_content) > 500:
            preview += "...\n\n[Content truncated - see full file for complete text]"
        
        print(preview)
        print()
        
        # Save results to file
        output_file = f"document_results_{Path(file_path).stem}.txt"
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(f"Document Analysis Results for: {file_path}\n")
            f.write("=" * 50 + "\n\n")
            f.write(f"Document Type: {summary['document_type']}\n")
            f.write(f"Document Hash: {summary['document_hash']}\n")
            f.write(f"Metadata: {summary['metadata']}\n\n")
            f.write("Full Text Content:\n")
            f.write("-" * 30 + "\n")
            f.write(text_content)
        
        print(f"💾 Results saved to: {output_file}")
        
    except Exception as e:
        print(f"❌ Error testing document: {e}")

def main():
    """Main function"""
    parser = argparse.ArgumentParser(description='Test OCR with your own files')
    parser.add_argument('file_path', help='Path to the file to test (image, PDF, or DOCX)')
    parser.add_argument('--type', choices=['auto', 'image', 'document'], 
                       default='auto', help='Force file type detection')
    
    args = parser.parse_args()
    
    file_path = Path(args.file_path)
    
    if not file_path.exists():
        print(f"❌ File not found: {file_path}")
        return
    
    print("🔍 OCR File Testing Tool")
    print("=" * 60)
    print(f"📁 File: {file_path}")
    print(f"📏 Size: {file_path.stat().st_size / 1024:.1f} KB")
    print()
    
    # Determine file type
    if args.type == 'auto':
        if file_path.suffix.lower() in ['.png', '.jpg', '.jpeg', '.bmp', '.tiff', '.gif']:
            file_type = 'image'
        elif file_path.suffix.lower() in ['.pdf', '.docx']:
            file_type = 'document'
        else:
            print(f"❌ Unsupported file type: {file_path.suffix}")
            print("Supported types: PNG, JPG, JPEG, BMP, TIFF, GIF, PDF, DOCX")
            return
    else:
        file_type = args.type
    
    print(f"🔍 Detected Type: {file_type.upper()}")
    print()
    
    # Test based on file type
    if file_type == 'image':
        test_image_file(str(file_path))
    else:  # document
        test_document_file(str(file_path))
    
    print("\n" + "=" * 60)
    print("✅ Testing completed!")

if __name__ == "__main__":
    if len(sys.argv) == 1:
        # No arguments provided, show usage
        print("🔍 OCR File Testing Tool")
        print("=" * 60)
        print("Usage: python test_ocr_file.py <file_path>")
        print()
        print("Examples:")
        print("  python test_ocr_file.py my_image.png")
        print("  python test_ocr_file.py document.pdf")
        print("  python test_ocr_file.py workbook.docx")
        print()
        print("Supported file types:")
        print("  Images: PNG, JPG, JPEG, BMP, TIFF, GIF")
        print("  Documents: PDF, DOCX")
        print()
        print("The tool will automatically detect the file type and run appropriate tests.")
    else:
        main()
