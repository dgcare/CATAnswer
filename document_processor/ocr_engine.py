"""
OCR Engine for Educational Document Processing
Supports Traditional Chinese, Simplified Chinese, and handwriting recognition
"""

import os
import cv2
import numpy as np
from PIL import Image
import pytesseract
import easyocr
from typing import List, Dict, Tuple, Optional
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class OCREngine:
    """Multi-language OCR engine with support for Chinese and handwriting"""
    
    def __init__(self, tesseract_path: Optional[str] = None):
        """
        Initialize OCR engine
        
        Args:
            tesseract_path: Path to tesseract executable
        """
        self.tesseract_path = tesseract_path
        if tesseract_path:
            pytesseract.pytesseract.tesseract_cmd = tesseract_path
        
        # Initialize EasyOCR for better Chinese and handwriting support
        try:
            self.easyocr_reader = easyocr.Reader(
                ['ch_tra', 'en'],  # Traditional Chinese + English (compatible pair)
                gpu=False,  # Set to True if GPU available
                verbose=False  # Reduce output noise
            )
        except Exception as e:
            logger.warning(f"Failed to initialize EasyOCR with Chinese: {e}")
            try:
                # Fallback to English only
                self.easyocr_reader = easyocr.Reader(['en'], gpu=False, verbose=False)
                logger.info("EasyOCR initialized with English only")
            except Exception as e2:
                logger.error(f"Failed to initialize EasyOCR: {e2}")
                self.easyocr_reader = None
        
        # Configure Tesseract for Chinese
        self.tesseract_config = '--oem 3 --psm 6 -l chi_tra+chi_sim+eng'
        
        logger.info("OCR Engine initialized successfully")
    
    def preprocess_image(self, image: np.ndarray) -> np.ndarray:
        """
        Preprocess image for better OCR results
        
        Args:
            image: Input image as numpy array
            
        Returns:
            Preprocessed image
        """
        # Convert to grayscale if needed
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image
        
        # Apply noise reduction
        denoised = cv2.fastNlMeansDenoising(gray)
        
        # Apply adaptive thresholding
        thresh = cv2.adaptiveThreshold(
            denoised, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2
        )
        
        # Apply morphological operations to clean up text
        kernel = np.ones((1, 1), np.uint8)
        cleaned = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
        
        return cleaned
    
    def extract_text_tesseract(self, image) -> str:
        """
        Extract text using Tesseract OCR
        
        Args:
            image: Input image as numpy array or PIL Image
            
        Returns:
            Extracted text
        """
        try:
            # Convert PIL Image to numpy array if needed
            if hasattr(image, 'convert'):
                # It's a PIL Image
                image = np.array(image)
            
            # Preprocess image
            processed = self.preprocess_image(image)
            
            # Extract text
            text = pytesseract.image_to_string(
                processed, 
                config=self.tesseract_config
            )
            
            return text.strip()
        except Exception as e:
            logger.error(f"Tesseract OCR failed: {e}")
            return ""
    
    def extract_text_easyocr(self, image) -> List[Dict]:
        """
        Extract text using EasyOCR (better for Chinese and handwriting)
        
        Args:
            image: Input image as numpy array or PIL Image
        
        Returns:
            List of detected text with confidence scores
        """
        if self.easyocr_reader is None:
            logger.warning("EasyOCR not available, skipping")
            return []
            
        try:
            # Convert PIL Image to numpy array if needed
            if hasattr(image, 'convert'):
                # It's a PIL Image
                image = np.array(image)
            
            results = self.easyocr_reader.readtext(image)
            
            # Format results
            formatted_results = []
            for (bbox, text, confidence) in results:
                formatted_results.append({
                    'text': text,
                    'confidence': confidence,
                    'bbox': bbox
                })
            
            return formatted_results
        except Exception as e:
            logger.error(f"EasyOCR failed: {e}")
            return []
    
    def extract_text_hybrid(self, image: np.ndarray) -> Dict[str, any]:
        """
        Use both OCR engines and combine results for better accuracy
        
        Args:
            image: Input image as numpy array
            
        Returns:
            Combined OCR results
        """
        # Get results from both engines
        tesseract_text = self.extract_text_tesseract(image)
        easyocr_results = self.extract_text_easyocr(image)
        
        # Combine EasyOCR results into single text
        easyocr_text = " ".join([result['text'] for result in easyocr_results])
        
        # Calculate confidence scores
        avg_confidence = np.mean([result['confidence'] for result in easyocr_results]) if easyocr_results else 0
        
        return {
            'tesseract_text': tesseract_text,
            'easyocr_text': easyocr_text,
            'easyocr_detailed': easyocr_results,
            'confidence': avg_confidence,
            'combined_text': f"{tesseract_text}\n{easyocr_text}".strip()
        }
    
    def process_image_file(self, image_path: str) -> Dict[str, any]:
        """
        Process image file and extract text
        
        Args:
            image_path: Path to image file
            
        Returns:
            OCR results
        """
        try:
            # Read image
            image = cv2.imread(image_path)
            if image is None:
                raise ValueError(f"Could not read image: {image_path}")
            
            # Extract text
            results = self.extract_text_hybrid(image)
            results['image_path'] = image_path
            
            logger.info(f"Successfully processed image: {image_path}")
            return results
            
        except Exception as e:
            logger.error(f"Failed to process image {image_path}: {e}")
            return {
                'error': str(e),
                'image_path': image_path,
                'tesseract_text': '',
                'easyocr_text': '',
                'confidence': 0
            }
    
    def process_image_array(self, image_input) -> Dict[str, any]:
        """
        Process image input (PIL Image, numpy array, or file path)
        
        Args:
            image_input: PIL Image, numpy array, or file path
            
        Returns:
            OCR results
        """
        try:
            # Convert PIL Image to numpy array if needed
            if hasattr(image_input, 'convert'):  # PIL Image
                image_array = np.array(image_input)
            elif hasattr(image_input, 'shape'):  # numpy array
                image_array = image_input
            else:
                raise ValueError("Unsupported image type")
            
            results = self.extract_text_hybrid(image_array)
            results['source'] = 'array'
            
            return results
            
        except Exception as e:
            logger.error(f"Failed to process image input: {e}")
            return {
                'error': str(e),
                'source': 'array',
                'tesseract_text': '',
                'easyocr_text': '',
                'confidence': 0
            }
