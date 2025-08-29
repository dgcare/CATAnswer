#!/usr/bin/env python3
"""
Test PaddleOCR Docker Container with PDF Processing
Processes PDF pages as images and extracts text with layout preservation
"""
import fitz  # PyMuPDF
from PIL import Image
import io
import numpy as np
from pathlib import Path
import json
import os

def extract_pdf_pages_as_images(pdf_path, output_dir="temp_images"):
    """Extract PDF pages as images for OCR processing"""
    if not os.path.exists(pdf_path):
        print(f"❌ PDF file not found: {pdf_path}")
        return []
    
    # Create output directory
    os.makedirs(output_dir, exist_ok=True)
    
    # Open PDF
    doc = fitz.open(pdf_path)
    page_count = len(doc)
    print(f"📄 PDF opened: {page_count} pages")
    
    image_paths = []
    for page_num in range(page_count):
        try:
            page = doc.load_page(page_num)
            # Higher resolution for better OCR
            mat = fitz.Matrix(4.0, 4.0)
            pix = page.get_pixmap(matrix=mat)
            img_data = pix.tobytes("png")
            
            # Save image
            image_path = os.path.join(output_dir, f"page_{page_num + 1:03d}.png")
            with open(image_path, "wb") as f:
                f.write(img_data)
            
            image_paths.append(image_path)
            print(f"  📖 Page {page_num + 1}: {image_path}")
            
            pix = None
        except Exception as e:
            print(f"  ❌ Error processing page {page_num + 1}: {e}")
    
    doc.close()
    return image_paths

def run_paddleocr_docker(image_paths, output_file="ocr_results.json"):
    """Run PaddleOCR in Docker container on the extracted images"""
    import subprocess
    
    results = []
    
    for i, image_path in enumerate(image_paths):
        print(f"\n🔍 Processing image {i+1}/{len(image_paths)}: {image_path}")
        
        # Run PaddleOCR in Docker container
        cmd = [
            "docker", "run", "--rm", "-v", f"{os.getcwd()}:/workspace",
            "paddleocr-m1-mac:latest", "python", "-c",
            f"""
import sys
sys.path.append('/workspace')
from paddleocr import PaddleOCR
import json

try:
    ocr = PaddleOCR(lang='ch')
    result = ocr.ocr('/workspace/{image_path}')
    
    if result and result[0]:
        extracted_text = []
        total_confidence = 0.0
        text_count = 0
        
        for line in result[0]:
            if line and len(line) >= 2:
                text_info = line[1]
                if text_info and len(text_info) >= 2:
                    text = text_info[0]
                    confidence = text_info[1]
                    bbox = line[0] if line[0] else None
                    
                    if text and text.strip():
                        extracted_text.append({{
                            'text': text.strip(),
                            'confidence': float(confidence),
                            'bbox': bbox
                        }})
                        total_confidence += float(confidence)
                        text_count += 1
        
        avg_confidence = total_confidence / text_count if text_count > 0 else 0.0
        combined_text = ' '.join([item['text'] for item in extracted_text])
        
        output = {{
            'success': True,
            'file_path': '{image_path}',
            'extracted_text': extracted_text,
            'combined_text': combined_text,
            'total_text_length': len(combined_text),
            'confidence': avg_confidence,
            'text_count': text_count,
            'source': 'paddleocr_docker'
        }}
    else:
        output = {{
            'success': False,
            'file_path': '{image_path}',
            'error': 'No text detected',
            'extracted_text': [],
            'combined_text': '',
            'total_text_length': 0,
            'confidence': 0.0,
            'text_count': 0,
            'source': 'paddleocr_docker'
        }}
    
    print(json.dumps(output))
    
except Exception as e:
    output = {{
        'success': False,
        'file_path': '{image_path}',
        'error': str(e),
        'extracted_text': [],
        'combined_text': '',
        'total_text_length': 0,
        'confidence': 0.0,
        'text_count': 0,
        'source': 'paddleocr_docker'
    }}
    print(json.dumps(output))
"""
        ]
        
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, cwd=os.getcwd())
            
            if result.returncode == 0:
                # Parse the JSON output
                output_lines = result.stdout.strip().split('\n')
                for line in output_lines:
                    if line.strip() and line.strip().startswith('{'):
                        try:
                            ocr_result = json.loads(line.strip())
                            results.append(ocr_result)
                            
                            if ocr_result.get('success'):
                                print(f"  ✅ OCR successful: {ocr_result.get('total_text_length', 0)} characters")
                                print(f"  📊 Confidence: {ocr_result.get('confidence', 0):.2f}")
                                
                                # Show preview of extracted text
                                text = ocr_result.get('combined_text', '')
                                if text:
                                    preview = text[:200]
                                    if len(text) > 200:
                                        preview += "..."
                                    print(f"  📄 Preview: {preview}")
                            else:
                                print(f"  ❌ OCR failed: {ocr_result.get('error', 'Unknown error')}")
                        except json.JSONDecodeError:
                            continue
            else:
                print(f"  ❌ Docker command failed: {result.stderr}")
                results.append({
                    'success': False,
                    'file_path': image_path,
                    'error': f'Docker command failed: {result.stderr}',
                    'extracted_text': [],
                    'combined_text': '',
                    'total_text_length': 0,
                    'confidence': 0.0,
                    'text_count': 0,
                    'source': 'paddleocr_docker'
                })
                
        except Exception as e:
            print(f"  ❌ Error running Docker: {e}")
            results.append({
                'success': False,
                'file_path': image_path,
                'error': str(e),
                'extracted_text': [],
                'combined_text': '',
                'total_text_length': 0,
                'confidence': 0.0,
                'text_count': 0,
                'source': 'paddleocr_docker'
            })
    
    # Save results to JSON file
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    print(f"\n💾 Results saved to: {output_file}")
    return results

def main():
    """Main function to test PaddleOCR Docker with PDF"""
    pdf_path = "test_images/Lighthouse Grammar 6.pdf"
    
    if not os.path.exists(pdf_path):
        print(f"❌ PDF file not found: {pdf_path}")
        return
    
    print("🚀 Testing PaddleOCR Docker Container with PDF")
    print("=" * 60)
    
    # Step 1: Extract PDF pages as images
    print("\n📖 Step 1: Extracting PDF pages as images...")
    image_paths = extract_pdf_pages_as_images(pdf_path)
    
    if not image_paths:
        print("❌ No images extracted from PDF")
        return
    
    print(f"✅ Extracted {len(image_paths)} images")
    
    # Step 2: Run PaddleOCR in Docker
    print("\n🤖 Step 2: Running PaddleOCR in Docker...")
    results = run_paddleocr_docker(image_paths)
    
    # Step 3: Summary
    print("\n📊 Step 3: OCR Results Summary")
    print("=" * 60)
    
    successful_ocr = [r for r in results if r.get('success')]
    failed_ocr = [r for r in results if not r.get('success')]
    
    print(f"✅ Successful OCR: {len(successful_ocr)}/{len(results)}")
    print(f"❌ Failed OCR: {len(failed_ocr)}/{len(results)}")
    
    if successful_ocr:
        total_chars = sum(r.get('total_text_length', 0) for r in successful_ocr)
        avg_confidence = sum(r.get('confidence', 0) for r in successful_ocr) / len(successful_ocr)
        print(f"📝 Total characters extracted: {total_chars}")
        print(f"📊 Average confidence: {avg_confidence:.2f}")
    
    if failed_ocr:
        print(f"\n❌ Failed OCR details:")
        for result in failed_ocr:
            print(f"  - {result.get('file_path', 'Unknown')}: {result.get('error', 'Unknown error')}")

if __name__ == "__main__":
    main()
