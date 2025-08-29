#!/usr/bin/env python3
"""
PaddleOCR Engine for Chinese Text and Handwriting Recognition
Based on PaddlePaddle/PaddleOCR - the best Chinese OCR solution
"""

import logging
import numpy as np
from PIL import Image
import cv2
from pathlib import Path
import sys
import os

# Add the project root to Python path for imports
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

try:
    from paddleocr import PaddleOCR
    PADDLEOCR_AVAILABLE = True
except ImportError:
    PADDLEOCR_AVAILABLE = False
    logging.warning("PaddleOCR not installed. Install with: pip install paddlepaddle paddleocr")

logger = logging.getLogger(__name__)

class PaddleOCREngine:
    """
    PaddleOCR Engine for superior Chinese text and handwriting recognition
    """
    
    def __init__(self, use_gpu=False, lang='ch'):
        """
        Initialize PaddleOCR engine
        
        Args:
            use_gpu: Whether to use GPU acceleration
            lang: Language code ('ch' for Chinese, 'en' for English, 'chinese_cht' for Traditional)
        """
        if not PADDLEOCR_AVAILABLE:
            raise ImportError("PaddleOCR not available. Install with: pip install paddlepaddle paddleocr")
        
        try:
            # Initialize PaddleOCR with Chinese language support
            self.ocr = PaddleOCR(
                lang=lang,           # Chinese language
            )
            
            logger.info(f"✅ PaddleOCR initialized successfully with language: {lang}")
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize PaddleOCR: {e}")
            raise
    
    def preprocess_image(self, image):
        """
        Preprocess image for better OCR results
        
        Args:
            image: PIL Image or numpy array
            
        Returns:
            Preprocessed numpy array
        """
        try:
            # Convert PIL Image to numpy array if needed
            if hasattr(image, 'convert'):
                image_array = np.array(image)
            else:
                image_array = image
            
            # Convert to RGB if needed
            if len(image_array.shape) == 3 and image_array.shape[2] == 4:
                image_array = cv2.cvtColor(image_array, cv2.COLOR_RGBA2RGB)
            
            # Convert to grayscale for better text detection
            if len(image_array.shape) == 3:
                gray = cv2.cvtColor(image_array, cv2.COLOR_RGB2GRAY)
            else:
                gray = image_array
            
            # Apply adaptive histogram equalization
            clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
            enhanced = clahe.apply(gray)
            
            # Denoise
            denoised = cv2.fastNlMeansDenoising(enhanced)
            
            # Convert back to RGB for PaddleOCR
            if len(denoised.shape) == 2:
                denoised = cv2.cvtColor(denoised, cv2.COLOR_GRAY2RGB)
            
            return denoised
            
        except Exception as e:
            logger.error(f"Error preprocessing image: {e}")
            return image
    
    def extract_text(self, image_input):
        """
        Extract text from image using PaddleOCR
        
        Args:
            image_input: PIL Image, numpy array, or file path
            
        Returns:
            Dictionary with OCR results
        """
        try:
            # Handle different input types
            if isinstance(image_input, str) or isinstance(image_input, Path):
                # File path
                image_path = str(image_input)
                if not os.path.exists(image_path):
                    return {'error': f'File not found: {image_path}'}
                
                # PaddleOCR can handle file paths directly
                results = self.ocr.predict(image_path)
                
            else:
                # PIL Image or numpy array
                if hasattr(image_input, 'convert'):
                    # Convert PIL Image to numpy array
                    image_array = np.array(image_input)
                else:
                    image_array = image_input
                
                # Preprocess image
                processed_image = self.preprocess_image(image_array)
                
                # Run OCR
                results = self.ocr.predict(processed_image)
            
            # Process results
            extracted_text = []
            total_confidence = 0.0
            text_count = 0
            
            if results and results[0]:
                for line in results[0]:
                    if line and len(line) >= 2:
                        # Extract text and confidence
                        text_info = line[1]
                        if text_info and len(text_info) >= 2:
                            text = text_info[0]  # The actual text
                            confidence = text_info[1]  # Confidence score
                            
                            if text and text.strip():
                                extracted_text.append({
                                    'text': text.strip(),
                                    'confidence': float(confidence),
                                    'bbox': line[0] if line[0] else None
                                })
                                total_confidence += float(confidence)
                                text_count += 1
            
            # Calculate average confidence
            avg_confidence = total_confidence / text_count if text_count > 0 else 0.0
            
            # Combine all text
            combined_text = ' '.join([item['text'] for item in extracted_text])
            
            return {
                'success': True,
                'extracted_text': extracted_text,
                'combined_text': combined_text,
                'total_text_length': len(combined_text),
                'confidence': avg_confidence,
                'text_count': text_count,
                'source': 'paddleocr'
            }
            
        except Exception as e:
            logger.error(f"Error in PaddleOCR text extraction: {e}")
            return {
                'success': False,
                'error': str(e),
                'extracted_text': [],
                'combined_text': '',
                'total_text_length': 0,
                'confidence': 0.0,
                'text_count': 0,
                'source': 'paddleocr'
            }
    
    def process_image_file(self, image_path):
        """
        Process image file with PaddleOCR
        
        Args:
            image_path: Path to image file
            
        Returns:
            OCR results dictionary
        """
        return self.extract_text(image_path)
    
    def process_image_array(self, image_input):
        """
        Process image input (PIL Image, numpy array, or file path)
        
        Args:
            image_input: PIL Image, numpy array, or file path
            
        Returns:
            OCR results dictionary
        """
        return self.extract_text(image_input)
    
    def batch_process(self, image_paths, output_dir=None):
        """
        Process multiple images in batch
        
        Args:
            image_paths: List of image file paths
            output_dir: Optional output directory for results
            
        Returns:
            List of OCR results
        """
        results = []
        
        for i, image_path in enumerate(image_paths):
            logger.info(f"Processing image {i+1}/{len(image_paths)}: {image_path}")
            
            try:
                result = self.process_image_file(image_path)
                results.append({
                    'file_path': image_path,
                    'result': result
                })
                
                # Save result to file if output directory specified
                if output_dir and result.get('success'):
                    output_path = Path(output_dir) / f"{Path(image_path).stem}_ocr.txt"
                    with open(output_path, 'w', encoding='utf-8') as f:
                        f.write(result['combined_text'])
                        
            except Exception as e:
                logger.error(f"Error processing {image_path}: {e}")
                results.append({
                    'file_path': image_path,
                    'result': {'error': str(e)}
                })
        
        return results

def test_paddle_ocr():
    """Test the PaddleOCR engine"""
    try:
        print("🚀 Testing PaddleOCR Engine...")
        
        # Initialize engine
        ocr_engine = PaddleOCREngine()
        print("✅ PaddleOCR initialized successfully")
        
        # Test with a sample image (if available)
        test_image = "test_images/Lighthouse Grammar 6.pdf"
        if os.path.exists(test_image):
            print(f"🔍 Testing with: {test_image}")
            result = ocr_engine.process_image_file(test_image)
            print(f"📊 Result: {result.get('total_text_length', 0)} characters")
            print(f"📈 Confidence: {result.get('confidence', 0):.2f}")
        else:
            print("📝 No test image found, engine ready for use")
            
    except Exception as e:
        print(f"❌ Error testing PaddleOCR: {e}")

if __name__ == "__main__":
    test_paddle_ocr()
