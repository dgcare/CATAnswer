"""
Scanned PDF Processor
Handles PDFs where all content (including text) is embedded as images
"""

import fitz  # PyMuPDF
from PIL import Image
import io
import logging
from pathlib import Path
from typing import Dict, List, Tuple, Optional
from .ocr_engine import OCREngine

logger = logging.getLogger(__name__)

class ScannedPDFProcessor:
    """Process scanned PDFs where all content is image-based"""
    
    def __init__(self, ocr_engine: Optional[OCREngine] = None):
        """
        Initialize scanned PDF processor
        
        Args:
            ocr_engine: OCR engine instance (optional)
        """
        self.ocr_engine = ocr_engine or OCREngine()
        logger.info("Scanned PDF Processor initialized")
    
    def process_scanned_pdf(self, pdf_path: str, output_dir: Optional[str] = None) -> Dict[str, any]:
        """
        Process scanned PDF by treating each page as an image
        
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
            output_path = pdf_path.parent / f"{pdf_path.stem}_scanned_processed"
            output_path.mkdir(exist_ok=True)
        
        try:
            # Open PDF
            doc = fitz.open(pdf_path)
            page_count = len(doc)
            
            logger.info(f"Processing scanned PDF: {pdf_path.name} ({page_count} pages)")
            
            results = {
                'pdf_path': str(pdf_path),
                'page_count': page_count,
                'output_directory': str(output_path),
                'pages': [],
                'total_text_length': 0,
                'total_confidence': 0.0,
                'processing_summary': {}
            }
            
            # Process each page as an image
            for page_num in range(page_count):
                page = doc.load_page(page_num)
                page_result = self._process_page_as_image(page, page_num, output_path)
                results['pages'].append(page_result)
                
                # Accumulate statistics
                results['total_text_length'] += page_result['text_length']
                results['total_confidence'] += page_result['confidence']
            
            # Calculate overall statistics
            if results['pages']:
                results['average_confidence'] = results['total_confidence'] / len(results['pages'])
                results['average_text_per_page'] = results['total_text_length'] / page_count
            
            # Create processing summary
            results['processing_summary'] = {
                'total_pages': page_count,
                'total_text_length': results['total_text_length'],
                'average_text_per_page': f"{results['average_text_per_page']:.0f} characters",
                'average_confidence': f"{results['average_confidence']:.2f}",
                'processing_type': 'full_page_ocr'
            }
            
            doc.close()
            
            logger.info(f"Scanned PDF processing completed. Results saved to: {output_path}")
            return results
            
        except Exception as e:
            logger.error(f"Error processing scanned PDF {pdf_path}: {e}")
            raise
    
    def _process_page_as_image(self, page, page_num: int, output_path: Path) -> Dict[str, any]:
        """
        Process a single page as an image and run OCR
        
        Args:
            page: PDF page object
            page_num: Page number (0-based)
            output_path: Directory to save extracted images
            
        Returns:
            Page OCR results
        """
        try:
            # Convert entire page to image
            mat = fitz.Matrix(2.0, 2.0)  # 2x zoom for better quality
            pix = page.get_pixmap(matrix=mat)
            
            # Convert to PIL Image
            img_data = pix.tobytes("png")
            img = Image.open(io.BytesIO(img_data))
            
            # Save page image
            image_filename = f"page_{page_num + 1:03d}.png"
            image_path = output_path / image_filename
            img.save(image_path, "PNG")
            
            # Run OCR on the entire page image
            ocr_result = self.ocr_engine.process_image_array(img)
            
            # Get OCR text
            ocr_text = ocr_result.get('combined_text', '')
            tesseract_text = ocr_result.get('tesseract_text', '')
            easyocr_text = ocr_result.get('easyocr_text', '')
            confidence = ocr_result.get('confidence', 0.0)
            
            logger.info(f"Page {page_num + 1}: OCR completed, text length: {len(ocr_text)}, confidence: {confidence:.2f}")
            
            return {
                'page_number': page_num + 1,
                'image_path': str(image_path),
                'image_size': img.size,
                'text_length': len(ocr_text),
                'extracted_text': ocr_text,
                'tesseract_text': tesseract_text,
                'easyocr_text': easyocr_text,
                'confidence': confidence,
                'success': True,
                'processing_method': 'full_page_ocr'
            }
                
        except Exception as e:
            logger.error(f"Error processing page {page_num + 1}: {e}")
            return {
                'page_number': page_num + 1,
                'image_path': '',
                'image_size': (0, 0),
                'text_length': 0,
                'extracted_text': '',
                'tesseract_text': '',
                'easyocr_text': '',
                'confidence': 0.0,
                'success': False,
                'error': str(e),
                'processing_method': 'failed'
            }
    
    def get_scanned_pdf_analysis(self, pdf_path: str) -> Dict[str, any]:
        """
        Analyze scanned PDF structure
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            Scanned PDF analysis
        """
        pdf_path = Path(pdf_path)
        
        try:
            doc = fitz.open(pdf_path)
            page_count = len(doc)
            
            analysis = {
                'pdf_path': str(pdf_path),
                'page_count': page_count,
                'pdf_type': 'scanned',
                'text_extraction_possible': False,
                'ocr_required': True,
                'estimated_processing_time': f"{page_count * 5} seconds"  # Rough estimate
            }
            
            # Check if any text can be extracted
            total_text_length = 0
            for page_num in range(page_count):
                page = doc.load_page(page_num)
                text_content = page.get_text().strip()
                total_text_length += len(text_content)
            
            analysis['total_extractable_text'] = total_text_length
            analysis['text_extraction_possible'] = total_text_length > 100
            
            if analysis['text_extraction_possible']:
                analysis['pdf_type'] = 'hybrid'
                analysis['ocr_required'] = False
                analysis['recommendation'] = 'Use hybrid processor for mixed content'
            else:
                analysis['pdf_type'] = 'scanned'
                analysis['ocr_required'] = True
                analysis['recommendation'] = 'Use scanned PDF processor for full OCR'
            
            doc.close()
            return analysis
            
        except Exception as e:
            logger.error(f"Error analyzing scanned PDF {pdf_path}: {e}")
            raise

def process_scanned_pdf_full(pdf_path: str, output_dir: Optional[str] = None):
    """
    Convenience function to process a scanned PDF with full OCR
    
    Args:
        pdf_path: Path to PDF file
        output_dir: Directory to save results
        
    Returns:
        Processing results
    """
    processor = ScannedPDFProcessor()
    return processor.process_scanned_pdf(pdf_path, output_dir)

def analyze_scanned_pdf(pdf_path: str):
    """
    Analyze PDF to determine if it's scanned
    
    Args:
        pdf_path: Path to PDF file
        
    Returns:
        Scanned PDF analysis
    """
    processor = ScannedPDFProcessor()
    return processor.get_scanned_pdf_analysis(pdf_path)

if __name__ == "__main__":
    # Test the scanned PDF processor
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python scanned_pdf_processor.py <pdf_file> [output_directory]")
        print("       python scanned_pdf_processor.py --analyze <pdf_file>")
        sys.exit(1)
    
    if sys.argv[1] == '--analyze':
        if len(sys.argv) < 3:
            print("Usage: python scanned_pdf_processor.py --analyze <pdf_file>")
            sys.exit(1)
        
        pdf_file = sys.argv[2]
        try:
            analysis = analyze_scanned_pdf(pdf_file)
            print(f"📊 Scanned PDF Analysis: {pdf_file}")
            print("=" * 50)
            print(f"📄 Total Pages: {analysis['page_count']}")
            print(f"🔍 PDF Type: {analysis['pdf_type']}")
            print(f"📝 Text Extraction Possible: {analysis['text_extraction_possible']}")
            print(f"🤖 OCR Required: {analysis['ocr_required']}")
            print(f"⏱️  Estimated Time: {analysis['estimated_processing_time']}")
            print(f"💡 Recommendation: {analysis['recommendation']}")
            
        except Exception as e:
            print(f"❌ Error: {e}")
            sys.exit(1)
    
    else:
        pdf_file = sys.argv[1]
        output_dir = sys.argv[2] if len(sys.argv) > 2 else None
        
        try:
            results = process_scanned_pdf_full(pdf_file, output_dir)
            print(f"✅ Scanned PDF processed successfully!")
            print(f"📄 Pages: {results['page_count']}")
            print(f"📝 Total Text Length: {results['total_text_length']:,} characters")
            print(f"📁 Output: {results['output_directory']}")
            print(f"📊 Average Confidence: {results['average_confidence']:.2f}")
            print(f"📝 Average Text per Page: {results['average_text_per_page']:.0f} characters")
            
        except Exception as e:
            print(f"❌ Error: {e}")
            sys.exit(1)
