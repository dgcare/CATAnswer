#!/usr/bin/env python3
"""
Hybrid OCR Engine for M1 Mac Compatibility
Tries PaddleOCR first, falls back to EasyOCR if needed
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

class HybridOCREngine:
    """
    Hybrid OCR Engine that combines PaddleOCR and EasyOCR
    with fallback mechanisms for M1 Mac compatibility
    """
    
    def __init__(self, primary_engine='paddle', fallback_engine='easy'):
        """
        Initialize hybrid OCR engine
        
        Args:
            primary_engine: 'paddle' or 'easy'
            fallback_engine: 'easy' or 'paddle'
        """
        self.primary_engine = primary_engine
        self.fallback_engine = fallback_engine
        
        # Initialize engines
        self.paddle_ocr = None
        self.easy_ocr = None
        
        # Try to initialize PaddleOCR
        if primary_engine == 'paddle' or fallback_engine == 'paddle':
            self.paddle_ocr = self._init_paddle_ocr()
        
        # Initialize EasyOCR as fallback
        if primary_engine == 'easy' or fallback_engine == 'easy':
            self.easy_ocr = self._init_easy_ocr()
        
        logger.info(f"✅ Hybrid OCR Engine initialized - Primary: {primary_engine}, Fallback: {fallback_engine}")
    
    def _init_paddle_ocr(self):
        """Initialize PaddleOCR with error handling"""
        try:
            from paddleocr import PaddleOCR
            logger.info("🚀 Initializing PaddleOCR...")
            
            # Use minimal configuration for M1 Mac compatibility
            ocr = PaddleOCR(
                lang='ch',  # Chinese language
            )
            
            logger.info("✅ PaddleOCR initialized successfully")
            return ocr
            
        except Exception as e:
            logger.warning(f"⚠️ PaddleOCR initialization failed: {e}")
            logger.info("🔄 Falling back to EasyOCR for all processing")
            return None
    
    def _init_easy_ocr(self):
        """Initialize EasyOCR"""
        try:
            import easyocr
            logger.info("🚀 Initializing EasyOCR...")
            
            # Initialize with Chinese and English support
            reader = easyocr.Reader(
                ['ch_tra', 'en'],  # Traditional Chinese + English
                gpu=False,  # CPU mode for M1 Mac compatibility
                verbose=False
            )
            
            logger.info("✅ EasyOCR initialized successfully")
            return reader
            
        except Exception as e:
            logger.error(f"❌ EasyOCR initialization failed: {e}")
            return None
    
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
            
            # Convert back to RGB for OCR engines
            if len(denoised.shape) == 2:
                denoised = cv2.cvtColor(denoised, cv2.COLOR_GRAY2RGB)
            
            return denoised
            
        except Exception as e:
            logger.error(f"Error preprocessing image: {e}")
            return image
    
    def _extract_text_paddle(self, image_input):
        """Extract text using PaddleOCR"""
        if not self.paddle_ocr:
            return None
        
        try:
            if isinstance(image_input, str) or isinstance(image_input, Path):
                # File path
                results = self.paddle_ocr.predict(str(image_input))
            else:
                # PIL Image or numpy array
                if hasattr(image_input, 'convert'):
                    image_array = np.array(image_input)
                else:
                    image_array = image_input
                
                processed_image = self.preprocess_image(image_array)
                results = self.paddle_ocr.predict(processed_image)
            
            # Process PaddleOCR results
            extracted_text = []
            total_confidence = 0.0
            text_count = 0
            
            if results and results[0]:
                for line in results[0]:
                    if line and len(line) >= 2:
                        text_info = line[1]
                        if text_info and len(text_info) >= 2:
                            text = text_info[0]
                            confidence = text_info[1]
                            
                            if text and text.strip():
                                extracted_text.append({
                                    'text': text.strip(),
                                    'confidence': float(confidence),
                                    'bbox': line[0] if line[0] else None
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
                'source': 'paddleocr'
            }
            
        except Exception as e:
            logger.error(f"PaddleOCR extraction failed: {e}")
            return None
    
    def _extract_text_easy(self, image_input):
        """Extract text using EasyOCR"""
        if not self.easy_ocr:
            return None
        
        try:
            if isinstance(image_input, str) or isinstance(image_input, Path):
                # File path
                results = self.easy_ocr.readtext(str(image_input))
            else:
                # PIL Image or numpy array
                if hasattr(image_input, 'convert'):
                    image_array = np.array(image_input)
                else:
                    image_array = image_input
                
                processed_image = self.preprocess_image(image_array)
                results = self.easy_ocr.readtext(processed_image)
            
            # Process EasyOCR results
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
                'source': 'easyocr'
            }
            
        except Exception as e:
            logger.error(f"EasyOCR extraction failed: {e}")
            return None
    
    def extract_text(self, image_input):
        """
        Extract text using hybrid approach
        
        Args:
            image_input: PIL Image, numpy array, or file path
            
        Returns:
            Dictionary with OCR results
        """
        start_time = time.time()
        
        # Try primary engine first
        if self.primary_engine == 'paddle' and self.paddle_ocr:
            logger.info("🔤 Trying PaddleOCR first...")
            result = self._extract_text_paddle(image_input)
            if result and result.get('success') and result.get('total_text_length', 0) > 0:
                result['processing_time'] = time.time() - start_time
                result['engine_used'] = 'paddle'
                logger.info(f"✅ PaddleOCR successful: {result['total_text_length']} characters")
                return result
        
        # Fallback to secondary engine
        if self.fallback_engine == 'easy' and self.easy_ocr:
            logger.info("🤖 Falling back to EasyOCR...")
            result = self._extract_text_easy(image_input)
            if result and result.get('success'):
                result['processing_time'] = time.time() - start_time
                result['engine_used'] = 'easy'
                logger.info(f"✅ EasyOCR successful: {result['total_text_length']} characters")
                return result
        
        # If both engines failed, try the other one
        if self.primary_engine == 'easy' and self.easy_ocr:
            logger.info("🔄 Trying EasyOCR as last resort...")
            result = self._extract_text_easy(image_input)
            if result and result.get('success'):
                result['processing_time'] = time.time() - start_time
                result['engine_used'] = 'easy_fallback'
                return result
        
        # All engines failed
        logger.error("❌ All OCR engines failed")
        return {
            'success': False,
            'error': 'All OCR engines failed',
            'extracted_text': [],
            'combined_text': '',
            'total_text_length': 0,
            'confidence': 0.0,
            'text_count': 0,
            'source': 'none',
            'processing_time': time.time() - start_time
        }
    
    def process_image_file(self, image_path):
        """Process image file with hybrid OCR"""
        return self.extract_text(image_path)
    
    def process_image_array(self, image_input):
        """Process image input with hybrid OCR"""
        return self.extract_text(image_input)
    
    def get_engine_status(self):
        """Get status of available OCR engines"""
        return {
            'paddle_ocr': self.paddle_ocr is not None,
            'easy_ocr': self.easy_ocr is not None,
            'primary_engine': self.primary_engine,
            'fallback_engine': self.fallback_engine
        }

def test_hybrid_ocr():
    """Test the hybrid OCR engine"""
    try:
        print("🚀 Testing Hybrid OCR Engine...")
        
        # Initialize with PaddleOCR as primary, EasyOCR as fallback
        ocr_engine = HybridOCREngine(primary_engine='paddle', fallback_engine='easy')
        
        # Check engine status
        status = ocr_engine.get_engine_status()
        print(f"📊 Engine Status: {status}")
        
        # Test with a sample image
        test_image = "test_images/Lighthouse Grammar 6.pdf"
        if os.path.exists(test_image):
            print(f"🔍 Testing with: {test_image}")
            result = ocr_engine.process_image_file(test_image)
            
            if result.get('success'):
                print(f"✅ OCR successful!")
                print(f"📝 Text length: {result.get('total_text_length', 0)} characters")
                print(f"📊 Confidence: {result.get('confidence', 0):.2f}")
                print(f"🤖 Engine used: {result.get('engine_used', 'unknown')}")
                print(f"⏱️ Processing time: {result.get('processing_time', 0):.2f}s")
            else:
                print(f"❌ OCR failed: {result.get('error', 'Unknown error')}")
        else:
            print("📝 No test image found, engine ready for use")
            
    except Exception as e:
        print(f"❌ Error testing hybrid OCR: {e}")

if __name__ == "__main__":
    test_hybrid_ocr()
