"""
PDF Image Extractor for Scanned Documents
Handles PDFs that are image-based (scanned documents) by extracting images and running OCR
"""

import fitz  # PyMuPDF
from PIL import Image
import io
import os
import logging
from pathlib import Path
from typing import List, Dict, Tuple, Optional
from .ocr_engine import OCREngine

logger = logging.getLogger(__name__)

class PDFImageExtractor:
    """Extract images from PDF and run OCR on scanned documents"""
    
    def __init__(self, ocr_engine: Optional[OCREngine] = None):
        """
        Initialize PDF image extractor
        
        Args:
            ocr_engine: OCR engine instance (optional)
        """
        self.ocr_engine = ocr_engine or OCREngine()
        logger.info("PDF Image Extractor initialized")
    
    def extract_and_ocr_pdf(self, pdf_path: str, output_dir: Optional[str] = None) -> Dict[str, any]:
        """
        Extract images from PDF and run OCR on each page
        
        Args:
            pdf_path: Path to PDF file
            output_dir: Directory to save extracted images (optional)
            
        Returns:
            Dictionary with OCR results for each page
        """
        pdf_path = Path(pdf_path)
        
        if not pdf_path.exists():
            raise FileNotFoundError(f"PDF not found: {pdf_path}")
        
        # Create output directory if specified
        if output_dir:
            output_path = Path(output_dir)
            output_path.mkdir(exist_ok=True)
        else:
            output_path = pdf_path.parent / f"{pdf_path.stem}_extracted"
            output_path.mkdir(exist_ok=True)
        
        try:
            # Open PDF
            doc = fitz.open(pdf_path)
            page_count = len(doc)
            
            logger.info(f"Processing PDF: {pdf_path.name} ({page_count} pages)")
            
            results = {
                'pdf_path': str(pdf_path),
                'page_count': page_count,
                'output_directory': str(output_path),
                'pages': [],
                'total_text': '',
                'total_confidence': 0.0
            }
            
            # Process each page
            for page_num in range(page_count):
                page = doc.load_page(page_num)
                page_result = self._process_page(page, page_num, output_path)
                results['pages'].append(page_result)
                
                # Accumulate text and confidence
                if page_result['ocr_text']:
                    results['total_text'] += f"\n\n--- Page {page_num + 1} ---\n\n"
                    results['total_text'] += page_result['ocr_text']
                
                if page_result['confidence'] > 0:
                    results['total_confidence'] += page_result['confidence']
            
            # Calculate average confidence
            if results['pages']:
                results['average_confidence'] = results['total_confidence'] / len(results['pages'])
            else:
                results['average_confidence'] = 0.0
            
            doc.close()
            
            logger.info(f"PDF processing completed. Results saved to: {output_path}")
            return results
            
        except Exception as e:
            logger.error(f"Error processing PDF {pdf_path}: {e}")
            raise
    
    def _process_page(self, page, page_num: int, output_path: Path) -> Dict[str, any]:
        """
        Process a single PDF page
        
        Args:
            page: PDF page object
            page_num: Page number (0-based)
            output_path: Directory to save extracted images
            
        Returns:
            Page processing results
        """
        try:
            # Get page dimensions
            rect = page.rect
            width, height = rect.width, rect.height
            
            # Convert page to image
            mat = fitz.Matrix(2.0, 2.0)  # 2x zoom for better quality
            pix = page.get_pixmap(matrix=mat)
            
            # Convert to PIL Image
            img_data = pix.tobytes("png")
            img = Image.open(io.BytesIO(img_data))
            
            # Save image
            image_filename = f"page_{page_num + 1:03d}.png"
            image_path = output_path / image_filename
            img.save(image_path, "PNG")
            
            # Run OCR on the image
            ocr_result = self.ocr_engine.process_image_array(img)
            
            # Format results
            page_result = {
                'page_number': page_num + 1,
                'image_path': str(image_path),
                'image_size': (width, height),
                'ocr_text': ocr_result.get('combined_text', ''),
                'tesseract_text': ocr_result.get('tesseract_text', ''),
                'easyocr_text': ocr_result.get('easyocr_text', ''),
                'confidence': ocr_result.get('confidence', 0.0),
                'success': True
            }
            
            logger.info(f"Page {page_num + 1}: OCR completed, confidence: {page_result['confidence']:.2f}")
            return page_result
            
        except Exception as e:
            logger.error(f"Error processing page {page_num + 1}: {e}")
            return {
                'page_number': page_num + 1,
                'image_path': '',
                'image_size': (0, 0),
                'ocr_text': '',
                'tesseract_text': '',
                'easyocr_text': '',
                'confidence': 0.0,
                'success': False,
                'error': str(e)
            }
    
    def extract_images_only(self, pdf_path: str, output_dir: Optional[str] = None) -> List[str]:
        """
        Extract images from PDF without OCR (faster)
        
        Args:
            pdf_path: Path to PDF file
            output_dir: Directory to save extracted images
            
        Returns:
            List of extracted image file paths
        """
        pdf_path = Path(pdf_path)
        
        if output_dir:
            output_path = Path(output_dir)
        else:
            output_path = pdf_path.parent / f"{pdf_path.stem}_images"
        
        output_path.mkdir(exist_ok=True)
        
        try:
            doc = fitz.open(pdf_path)
            page_count = len(doc)
            image_paths = []
            
            for page_num in range(page_count):
                page = doc.load_page(page_num)
                
                # Convert page to image
                mat = fitz.Matrix(2.0, 2.0)
                pix = page.get_pixmap(matrix=mat)
                
                # Save image
                image_filename = f"page_{page_num + 1:03d}.png"
                image_path = output_path / image_filename
                pix.save(str(image_path))
                image_paths.append(str(image_path))
            
            doc.close()
            logger.info(f"Extracted {len(image_paths)} images to: {output_path}")
            return image_paths
            
        except Exception as e:
            logger.error(f"Error extracting images from PDF {pdf_path}: {e}")
            raise

def process_scanned_pdf(pdf_path: str, output_dir: Optional[str] = None):
    """
    Convenience function to process a scanned PDF
    
    Args:
        pdf_path: Path to PDF file
        output_dir: Directory to save results
        
    Returns:
        Processing results
    """
    extractor = PDFImageExtractor()
    return extractor.extract_and_ocr_pdf(pdf_path, output_dir)

if __name__ == "__main__":
    # Test the extractor
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python pdf_image_extractor.py <pdf_file> [output_directory]")
        sys.exit(1)
    
    pdf_file = sys.argv[1]
    output_dir = sys.argv[2] if len(sys.argv) > 2 else None
    
    try:
        results = process_scanned_pdf(pdf_file, output_dir)
        print(f"✅ PDF processed successfully!")
        print(f"📄 Pages: {results['page_count']}")
        print(f"📁 Output: {results['output_directory']}")
        print(f"📊 Average Confidence: {results['average_confidence']:.2f}")
        print(f"📝 Total Text Length: {len(results['total_text'])} characters")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)
