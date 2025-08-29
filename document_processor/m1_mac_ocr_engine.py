#!/usr/bin/env python3
"""
M1 Mac Optimized OCR Engine
Uses EasyOCR with advanced preprocessing for high accuracy
Optimized for Chinese text and handwriting recognition
"""

import logging
import numpy as np
from PIL import Image
import cv2
from pathlib import Path
import sys
import os
import time

# Add the project root to Python path for imports
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

logger = logging.getLogger(__name__)

class M1MacOCREngine:
    """
    M1 Mac Optimized OCR Engine using EasyOCR with advanced preprocessing
    """
    
    def __init__(self, languages=['ch_tra', 'en'], gpu=False):
        """
        Initialize M1 Mac optimized OCR engine
        
        Args:
            languages: List of language codes
            gpu: Whether to use GPU (False for M1 Mac compatibility)
        """
        try:
            import easyocr
            logger.info("🚀 Initializing EasyOCR for M1 Mac...")
            
            # Initialize EasyOCR with Chinese and English support
            self.reader = easyocr.Reader(
                languages,  # Traditional Chinese + English
                gpu=gpu,   # CPU mode for M1 Mac compatibility
                verbose=False  # Reduce output noise
            )
            
            logger.info(f"✅ EasyOCR initialized successfully with languages: {languages}")
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize EasyOCR: {e}")
            raise
    
    def preprocess_image(self, image):
        """
        Advanced image preprocessing for better OCR results
        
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
            
            # Store original for comparison
            original = image_array.copy()
            
            # Multiple preprocessing strategies
            processed_images = []
            
            # Strategy 1: Grayscale with CLAHE
            if len(image_array.shape) == 3:
                gray = cv2.cvtColor(image_array, cv2.COLOR_RGB2GRAY)
            else:
                gray = image_array
            
            # Apply CLAHE (Contrast Limited Adaptive Histogram Equalization)
            clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8,8))
            enhanced_gray = clahe.apply(gray)
            
            # Convert back to RGB
            enhanced_rgb = cv2.cvtColor(enhanced_gray, cv2.COLOR_GRAY2RGB)
            processed_images.append(enhanced_rgb)
            
            # Strategy 2: Denoising
            denoised = cv2.fastNlMeansDenoisingColored(image_array, None, 10, 10, 7, 21)
            processed_images.append(denoised)
            
            # Strategy 3: Bilateral filtering for edge preservation
            bilateral = cv2.bilateralFilter(image_array, 9, 75, 75)
            processed_images.append(bilateral)
            
            # Strategy 4: Unsharp masking for sharpening
            gaussian = cv2.GaussianBlur(image_array, (0, 0), 2.0)
            unsharp = cv2.addWeighted(image_array, 1.5, gaussian, -0.5, 0)
            processed_images.append(unsharp)
            
            # Strategy 5: Original image (sometimes best)
            processed_images.append(original)
            
            return processed_images
            
        except Exception as e:
            logger.error(f"Error in image preprocessing: {e}")
            return [image]
    
    def extract_text(self, image_input):
        """
        Extract text using advanced preprocessing and multiple strategies
        
        Args:
            image_input: PIL Image, numpy array, or file path
            
        Returns:
            Dictionary with OCR results
        """
        start_time = time.time()
        
        try:
            # Handle different input types
            if isinstance(image_input, str) or isinstance(image_input, Path):
                # File path - EasyOCR can handle this directly
                image_path = str(image_input)
                if not os.path.exists(image_path):
                    return {
                        'success': False,
                        'error': f'File not found: {image_path}',
                        'extracted_text': [],
                        'combined_text': '',
                        'total_text_length': 0,
                        'confidence': 0.0,
                        'text_count': 0,
                        'source': 'easyocr',
                        'processing_time': time.time() - start_time
                    }
                
                # Try direct file processing first
                logger.info("🔍 Processing file directly...")
                results = self.reader.readtext(image_path)
                
                if results and len(results) > 0:
                    return self._process_easyocr_results(results, start_time)
            
            # Process as image with multiple preprocessing strategies
            if hasattr(image_input, 'convert'):
                # Convert PIL Image to numpy array
                image_array = np.array(image_input)
            else:
                image_array = image_input
            
            # Get multiple preprocessed versions
            processed_images = self.preprocess_image(image_array)
            
            best_result = None
            best_confidence = 0.0
            
            # Try each preprocessing strategy
            for i, processed_image in enumerate(processed_images):
                try:
                    logger.info(f"🔄 Trying preprocessing strategy {i+1}/{len(processed_images)}...")
                    
                    results = self.reader.readtext(processed_image)
                    
                    if results and len(results) > 0:
                        # Calculate total confidence
                        total_conf = sum(conf for _, _, conf in results)
                        avg_conf = total_conf / len(results)
                        
                        logger.info(f"📊 Strategy {i+1} results: {len(results)} text blocks, avg confidence: {avg_conf:.3f}")
                        
                        # Keep the best result
                        if avg_conf > best_confidence:
                            best_confidence = avg_conf
                            best_result = results
                            
                            # If we get very high confidence, use it immediately
                            if avg_conf > 0.9:
                                logger.info(f"🎯 High confidence result found with strategy {i+1}")
                                break
                
                except Exception as e:
                    logger.warning(f"Strategy {i+1} failed: {e}")
                    continue
            
            if best_result:
                return self._process_easyocr_results(best_result, start_time)
            else:
                return {
                    'success': False,
                    'error': 'All preprocessing strategies failed',
                    'extracted_text': [],
                    'combined_text': '',
                    'total_text_length': 0,
                    'confidence': 0.0,
                    'text_count': 0,
                    'source': 'easyocr',
                    'processing_time': time.time() - start_time
                }
                
        except Exception as e:
            logger.error(f"Error in text extraction: {e}")
            return {
                'success': False,
                'error': str(e),
                'extracted_text': [],
                'combined_text': '',
                'total_text_length': 0,
                'confidence': 0.0,
                'text_count': 0,
                'source': 'easyocr',
                'processing_time': time.time() - start_time
            }
    
    def _process_easyocr_results(self, results, start_time):
        """Process EasyOCR results into standardized format"""
        extracted_text = []
        total_confidence = 0.0
        text_count = 0
        
        for (bbox, text, confidence) in results:
            if text and text.strip():
                extracted_text.append({
                    'text': text.strip(),
                    'confidence': float(confidence),
                    'bbox': bbox
                })
                total_confidence += float(confidence)
                text_count += 1
        
        avg_confidence = total_confidence / text_count if text_count > 0 else 0.0
        combined_text = ' '.join([item['text'] for item in extracted_text])
        
        return {
            'success': True,
            'extracted_text': extracted_text,
            'combined_text': combined_text,
            'total_text_length': len(combined_text),
            'confidence': avg_confidence,
            'text_count': text_count,
            'source': 'easyocr',
            'processing_time': time.time() - start_time
        }
    
    def process_image_file(self, image_path):
        """Process image file with M1 Mac optimized OCR"""
        return self.extract_text(image_path)
    
    def process_image_array(self, image_input):
        """Process image input with M1 Mac optimized OCR"""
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

def test_m1_mac_ocr():
    """Test the M1 Mac optimized OCR engine"""
    try:
        print("🚀 Testing M1 Mac Optimized OCR Engine...")
        
        # Initialize engine
        ocr_engine = M1MacOCREngine()
        print("✅ OCR Engine initialized successfully")
        
        # Test with a sample image
        test_image = "test_images/Lighthouse Grammar 6.pdf"
        if os.path.exists(test_image):
            print(f"🔍 Testing with: {test_image}")
            result = ocr_engine.process_image_file(test_image)
            
            if result.get('success'):
                print(f"✅ OCR successful!")
                print(f"📝 Text length: {result.get('total_text_length', 0)} characters")
                print(f"📊 Confidence: {result.get('confidence', 0):.2f}")
                print(f"⏱️ Processing time: {result.get('processing_time', 0):.2f}s")
            else:
                print(f"❌ OCR failed: {result.get('error', 'Unknown error')}")
        else:
            print("📝 No test image found, engine ready for use")
            
    except Exception as e:
        print(f"❌ Error testing M1 Mac OCR: {e}")

if __name__ == "__main__":
    test_m1_mac_ocr()
