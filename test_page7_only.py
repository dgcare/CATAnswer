#!/usr/bin/env python3
"""
Test PaddleOCR Docker Container on Page 7 Only
"""
import fitz  # PyMuPDF
import os
import json
import subprocess

def extract_page7_as_image(pdf_path, output_dir="temp_images"):
    """Extract only page 7 as image for OCR processing"""
    if not os.path.exists(pdf_path):
        print(f"❌ PDF file not found: {pdf_path}")
        return None
    
    # Create output directory
    os.makedirs(output_dir, exist_ok=True)
    
    # Open PDF
    doc = fitz.open(pdf_path)
    page_count = len(doc)
    print(f"📄 PDF opened: {page_count} pages")
    
    if page_count < 7:
        print(f"❌ PDF only has {page_count} pages, cannot extract page 7")
        doc.close()
        return None
    
    try:
        # Extract page 7 (index 6)
        page = doc.load_page(6)  # 0-indexed, so page 7 is index 6
        # High resolution for better OCR
        mat = fitz.Matrix(4.0, 4.0)
        pix = page.get_pixmap(matrix=mat)
        img_data = pix.tobytes("png")
        
        # Save image
        image_path = os.path.join(output_dir, "page_007.png")
        with open(image_path, "wb") as f:
            f.write(img_data)
        
        print(f"  📖 Page 7 extracted: {image_path}")
        print(f"  📏 Image size: {pix.width} x {pix.height}")
        
        pix = None
        doc.close()
        return image_path
        
    except Exception as e:
        print(f"  ❌ Error processing page 7: {e}")
        doc.close()
        return None

def run_paddleocr_on_page7(image_path):
    """Run PaddleOCR in Docker container on page 7"""
    print(f"\n🔍 Running PaddleOCR on: {image_path}")
    
    # Create the Python script content
    python_script = f"""
import sys
sys.path.append('/workspace')
from paddleocr import PaddleOCR
import json

try:
    print("🚀 Initializing PaddleOCR...")
    ocr = PaddleOCR(lang='ch')
    print("✅ PaddleOCR initialized successfully")
    
    print(f"🔍 Processing image: /workspace/{image_path}")
    ocr_result = ocr.ocr('/workspace/{image_path}')
    
    print(f"🔍 Raw OCR result type: {{type(ocr_result)}}")
    print(f"🔍 Raw OCR result length: {{len(ocr_result) if ocr_result else 0}}")
    
    if ocr_result and len(ocr_result) > 0 and ocr_result[0]:
        print(f"📝 Found {{len(ocr_result[0])}} text blocks")
        
        extracted_text = []
        total_confidence = 0.0
        text_count = 0
        
        for i, line in enumerate(ocr_result[0]):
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
                        
                        print(f"  Block {{i+1}}: '{{text.strip()}}' (confidence: {{confidence:.3f}})")
        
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
        
        print(f"\\n📊 OCR Summary:")
        print(f"  Total text blocks: {{text_count}}")
        print(f"  Total characters: {{len(combined_text)}}")
        print(f"  Average confidence: {{avg_confidence:.3f}}")
        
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
        print("❌ No text detected in the image")
    
    print("\\n📄 Full JSON output:")
    print(json.dumps(output, ensure_ascii=False, indent=2))
    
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
    print(f"❌ Error: {{e}}")
    print("\\n📄 Full JSON output:")
    print(json.dumps(output, ensure_ascii=False, indent=2))
"""
    
    # Run PaddleOCR in Docker container
    cmd = [
        "docker", "run", "--rm", "-v", f"{os.getcwd()}:/workspace",
        "paddleocr-m1-mac:latest", "python", "-c", python_script
    ]
    
    try:
        print("🤖 Starting Docker container...")
        result = subprocess.run(cmd, capture_output=True, text=True, cwd=os.getcwd())
        
        if result.returncode == 0:
            print("✅ Docker command completed successfully")
            print("\n📋 Docker Output:")
            print("=" * 60)
            print(result.stdout)
            if result.stderr:
                print("\n⚠️ Docker Warnings/Errors:")
                print("=" * 60)
                print(result.stderr)
        else:
            print(f"❌ Docker command failed with return code: {result.returncode}")
            print(f"Error output: {result.stderr}")
            
    except Exception as e:
        print(f"❌ Error running Docker: {e}")

def main():
    """Main function to test PaddleOCR Docker on page 7 only"""
    pdf_path = "test_images/Lighthouse Grammar 6.pdf"
    
    if not os.path.exists(pdf_path):
        print(f"❌ PDF file not found: {pdf_path}")
        return
    
    print("🚀 Testing PaddleOCR Docker Container on Page 7 Only")
    print("=" * 60)
    
    # Step 1: Extract page 7 as image
    print("\n📖 Step 1: Extracting page 7 as image...")
    image_path = extract_page7_as_image(pdf_path)
    
    if not image_path:
        print("❌ Failed to extract page 7")
        return
    
    print(f"✅ Page 7 extracted successfully")
    
    # Step 2: Run PaddleOCR in Docker
    print("\n🤖 Step 2: Running PaddleOCR in Docker...")
    run_paddleocr_on_page7(image_path)
    
    print("\n✅ Page 7 OCR test completed!")

if __name__ == "__main__":
    main()
