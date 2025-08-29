#!/usr/bin/env python3
"""
Simple PaddleOCR Test on Page 7
"""
import subprocess
import os

def test_page7_ocr():
    """Test PaddleOCR on page 7 with proper memory allocation"""
    
    # Check if page 7 image exists
    image_path = "temp_images/page_007.png"
    if not os.path.exists(image_path):
        print(f"❌ Image not found: {image_path}")
        return
    
    print("🚀 Testing PaddleOCR on Page 7")
    print("=" * 50)
    
    # Simple OCR command with memory allocation
    cmd = [
        "docker", "run", "--rm", 
        "--memory=4g", "--memory-swap=4g",
        "-v", f"{os.getcwd()}:/workspace",
        "paddleocr-m1-mac:latest", 
        "python", "-c",
        """
from paddleocr import PaddleOCR
import json

try:
    print("🚀 Initializing PaddleOCR...")
    ocr = PaddleOCR(lang='ch')
    print("✅ PaddleOCR ready!")
    
    print("🔍 Processing page 7...")
    result = ocr.ocr('/workspace/temp_images/page_007.png')
    
    if result and len(result) > 0 and result[0]:
        print(f"📝 Found {len(result[0])} text blocks")
        
        extracted_text = []
        total_confidence = 0.0
        text_count = 0
        
        for i, line in enumerate(result[0]):
            if line and len(line) >= 2:
                text_info = line[1]
                if text_info and len(text_info) >= 2:
                    text = text_info[0]
                    confidence = text_info[1]
                    
                    if text and text.strip():
                        extracted_text.append({
                            'text': text.strip(),
                            'confidence': float(confidence)
                        })
                        total_confidence += float(confidence)
                        text_count += 1
                        
                        print(f"  Block {i+1}: '{text.strip()}' (confidence: {confidence:.3f})")
        
        if text_count > 0:
            avg_confidence = total_confidence / text_count
            combined_text = ' '.join([item['text'] for item in extracted_text])
            
            print(f"\\n📊 OCR Summary:")
            print(f"  Total text blocks: {text_count}")
            print(f"  Total characters: {len(combined_text)}")
            print(f"  Average confidence: {avg_confidence:.3f}")
            print(f"\\n📄 Full text:")
            print(combined_text)
        else:
            print("❌ No text extracted")
    else:
        print("❌ No text detected")
        
except Exception as e:
    print(f"❌ Error: {e}")
"""
    ]
    
    try:
        print("🤖 Running PaddleOCR in Docker...")
        result = subprocess.run(cmd, capture_output=True, text=True, cwd=os.getcwd())
        
        if result.returncode == 0:
            print("✅ OCR completed successfully!")
            print("\n📋 Output:")
            print("=" * 50)
            print(result.stdout)
        else:
            print(f"❌ OCR failed with return code: {result.returncode}")
            if result.stderr:
                print(f"Error: {result.stderr}")
            
    except Exception as e:
        print(f"❌ Error running Docker: {e}")

if __name__ == "__main__":
    test_page7_ocr()
