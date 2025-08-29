#!/usr/bin/env python3
"""
Test EasyOCR on Page 7 (Alternative to PaddleOCR)
"""
import subprocess
import os

def test_easyocr_page7():
    """Test EasyOCR on page 7"""
    
    image_path = "temp_images/page_007_small.png"
    if not os.path.exists(image_path):
        print(f"❌ Image not found: {image_path}")
        return
    
    print("🚀 Testing EasyOCR on Page 7")
    print("=" * 50)
    
    # EasyOCR command
    cmd = [
        "docker", "run", "--rm", 
        "--memory=4g", "--memory-swap=4g",
        "-v", f"{os.getcwd()}:/workspace",
        "paddleocr-m1-mac:latest", 
        "python", "-c",
        """
import easyocr
import json

try:
    print("🚀 Initializing EasyOCR...")
    reader = easyocr.Reader(['ch_tra', 'en'], gpu=False, verbose=False)
    print("✅ EasyOCR ready!")
    
    print("🔍 Processing page 7...")
    result = reader.readtext('/workspace/temp_images/page_007_small.png')
    
    if result and len(result) > 0:
        print(f"📝 Found {len(result)} text blocks")
        
        extracted_text = []
        total_confidence = 0.0
        text_count = 0
        
        for i, (bbox, text, confidence) in enumerate(result):
            if text and text.strip():
                extracted_text.append({
                    'text': text.strip(),
                    'confidence': float(confidence),
                    'bbox': bbox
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
            
            # Save results to JSON
            output = {
                'success': True,
                'file_path': 'temp_images/page_007_small.png',
                'extracted_text': extracted_text,
                'combined_text': combined_text,
                'total_text_length': len(combined_text),
                'confidence': avg_confidence,
                'text_count': text_count,
                'source': 'easyocr_docker'
            }
            
            with open('/workspace/easyocr_page7_results.json', 'w', encoding='utf-8') as f:
                json.dump(output, f, ensure_ascii=False, indent=2)
            
            print(f"\\n💾 Results saved to: easyocr_page7_results.json")
        else:
            print("❌ No text extracted")
    else:
        print("❌ No text detected")
        
except Exception as e:
    print(f"❌ Error: {e}")
"""
    ]
    
    try:
        print("🤖 Running EasyOCR in Docker...")
        result = subprocess.run(cmd, capture_output=True, text=True, cwd=os.getcwd())
        
        if result.returncode == 0:
            print("✅ OCR completed successfully!")
            print("\n📋 Output:")
            print("=" * 50)
            print(result.stdout)
            
            # Check if results file was created
            if os.path.exists("easyocr_page7_results.json"):
                print(f"\n💾 Results file created: easyocr_page7_results.json")
        else:
            print(f"❌ OCR failed with return code: {result.returncode}")
            if result.stderr:
                print(f"Error: {result.stderr}")
            
    except Exception as e:
        print(f"❌ Error running Docker: {e}")

if __name__ == "__main__":
    test_easyocr_page7()
