#!/usr/bin/env python3
"""
Resize Page 7 Image and Test OCR
"""
from PIL import Image
import os

def resize_page7_image():
    """Resize page 7 image to a smaller size for OCR testing"""
    
    input_path = "temp_images/page_007.png"
    output_path = "temp_images/page_007_small.png"
    
    if not os.path.exists(input_path):
        print(f"❌ Input image not found: {input_path}")
        return None
    
    try:
        # Open the image
        with Image.open(input_path) as img:
            print(f"📏 Original image size: {img.size}")
            
            # Resize to a reasonable size (maintain aspect ratio)
            # Target width around 2000px
            target_width = 2000
            aspect_ratio = img.height / img.width
            target_height = int(target_width * aspect_ratio)
            
            # Resize image
            resized_img = img.resize((target_width, target_height), Image.Resampling.LANCZOS)
            
            # Save resized image
            resized_img.save(output_path, "PNG", optimize=True)
            
            print(f"📏 Resized image size: {resized_img.size}")
            print(f"💾 Saved to: {output_path}")
            
            # Get file sizes
            original_size = os.path.getsize(input_path) / (1024 * 1024)  # MB
            resized_size = os.path.getsize(output_path) / (1024 * 1024)  # MB
            
            print(f"📊 File sizes:")
            print(f"  Original: {original_size:.1f} MB")
            print(f"  Resized: {resized_size:.1f} MB")
            print(f"  Reduction: {((original_size - resized_size) / original_size * 100):.1f}%")
            
            return output_path
            
    except Exception as e:
        print(f"❌ Error resizing image: {e}")
        return None

def test_resized_image_ocr():
    """Test OCR on the resized image"""
    
    image_path = "temp_images/page_007_small.png"
    if not os.path.exists(image_path):
        print(f"❌ Resized image not found: {image_path}")
        return
    
    print(f"\n🚀 Testing OCR on resized image: {image_path}")
    print("=" * 60)
    
    # Simple OCR command
    cmd = [
        "docker", "run", "--rm", 
        "--memory=4g", "--memory-swap=4g",
        "-v", f"{os.getcwd()}:/workspace",
        "paddleocr-m1-mac:latest", 
        "python", "-c",
        """
from paddleocr import PaddleOCR

try:
    print("🚀 Initializing PaddleOCR...")
    ocr = PaddleOCR(lang='ch')
    print("✅ PaddleOCR ready!")
    
    print("🔍 Processing resized page 7...")
    result = ocr.ocr('/workspace/temp_images/page_007_small.png')
    
    if result and len(result) > 0 and result[0]:
        print(f"📝 Found {len(result[0])} text blocks")
        
        for i, line in enumerate(result[0]):
            if line and len(line) >= 2:
                text_info = line[1]
                if text_info and len(text_info) >= 2:
                    text = text_info[0]
                    confidence = text_info[1]
                    
                    if text and text.strip():
                        print(f"  Block {i+1}: '{text.strip()}' (confidence: {confidence:.3f})")
        
        print("\\n✅ OCR completed successfully!")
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
            print("=" * 60)
            print(result.stdout)
        else:
            print(f"❌ OCR failed with return code: {result.returncode}")
            if result.stderr:
                print(f"Error: {result.stderr}")
            
    except Exception as e:
        print(f"❌ Error running Docker: {e}")

def main():
    """Main function"""
    print("🚀 Resize and Test Page 7 OCR")
    print("=" * 60)
    
    # Step 1: Resize the image
    print("\n📏 Step 1: Resizing page 7 image...")
    resized_path = resize_page7_image()
    
    if not resized_path:
        print("❌ Failed to resize image")
        return
    
    # Step 2: Test OCR on resized image
    print("\n🤖 Step 2: Testing OCR on resized image...")
    test_resized_image_ocr()
    
    print("\n✅ Resize and test completed!")

if __name__ == "__main__":
    import subprocess
    main()
