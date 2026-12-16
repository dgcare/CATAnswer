"""
Hybrid PDF Processor
Intelligently handles PDFs with mixed content (text + scanned images)
"""

import fitz  # PyMuPDF
from PIL import Image
import io
import logging
from pathlib import Path
from typing import Dict, List, Tuple, Optional
from .ocr_engine import OCREngine
from .olmocr_engine import OLMOCREngine

logger = logging.getLogger(__name__)

class HybridPDFProcessor:
    """Process PDFs with mixed content (text + scanned images)"""
    
    def __init__(self, ocr_engine: Optional[OCREngine] = None, use_olmocr: bool = False, olmocr_local: bool = False):
        """
        Initialize hybrid PDF processor
        
        Args:
            ocr_engine: OCR engine instance (optional)
            use_olmocr: Whether to use OLMOCR for OCR processing
            olmocr_local: Whether to use local OLMOCR installation (requires GPU)
        """
        self.ocr_engine = ocr_engine or OCREngine()
        self.use_olmocr = use_olmocr
        self.olmocr_engine = None
        
        if use_olmocr:
            try:
                self.olmocr_engine = OLMOCREngine(use_local=olmocr_local)
                if self.olmocr_engine.is_available():
                    logger.info("OLMOCR engine initialized successfully")
                else:
                    logger.warning("OLMOCR not available, falling back to standard OCR")
                    self.use_olmocr = False
            except Exception as e:
                logger.warning(f"Failed to initialize OLMOCR: {e}, falling back to standard OCR")
                self.use_olmocr = False
        
        logger.info(f"Hybrid PDF Processor initialized (OLMOCR: {'enabled' if use_olmocr else 'disabled'})")
    
    def process_hybrid_pdf(self, pdf_path: str, output_dir: Optional[str] = None) -> Dict[str, any]:
        """
        Process PDF with mixed content intelligently
        
        Args:
            pdf_path: Path to PDF file
            output_dir: Directory to save extracted images (optional)
            
        Returns:
            Dictionary with processing results for each page
        """
        pdf_path = Path(pdf_path)
        
        if not pdf_path.exists():
            raise FileNotFoundError(f"PDF not found: {pdf_path}")
        
        # Create output directory if specified
        if output_dir:
            output_path = Path(output_dir)
            output_path.mkdir(exist_ok=True)
        else:
            output_path = pdf_path.parent / f"{pdf_path.stem}_hybrid_processed"
            output_path.mkdir(exist_ok=True)
        
        try:
            # Open PDF
            doc = fitz.open(pdf_path)
            page_count = len(doc)
            
            logger.info(f"Processing hybrid PDF: {pdf_path.name} ({page_count} pages)")
            
            results = {
                'pdf_path': str(pdf_path),
                'page_count': page_count,
                'output_directory': str(output_path),
                'pages': [],
                'text_pages': 0,
                'image_pages': 0,
                'total_text': '',
                'total_confidence': 0.0,
                'processing_summary': {}
            }
            
            # Process each page
            for page_num in range(page_count):
                page = doc.load_page(page_num)
                page_result = self._process_page_intelligently(page, page_num, output_path)
                results['pages'].append(page_result)
                
                # Count page types
                if page_result['page_type'] == 'text':
                    results['text_pages'] += 1
                elif page_result['page_type'] == 'image':
                    results['image_pages'] += 1
                
                # Accumulate text and confidence
                if page_result['extracted_text']:
                    results['total_text'] += f"\n\n--- Page {page_num + 1} ({page_result['page_type'].upper()}) ---\n\n"
                    results['total_text'] += page_result['extracted_text']
                
                if page_result['confidence'] > 0:
                    results['total_confidence'] += page_result['confidence']
            
            # Calculate statistics
            if results['pages']:
                results['average_confidence'] = results['total_confidence'] / len(results['pages'])
                results['text_extraction_rate'] = results['text_pages'] / page_count
                results['ocr_usage_rate'] = results['image_pages'] / page_count
            
            # Create processing summary
            results['processing_summary'] = {
                'total_pages': page_count,
                'text_pages': results['text_pages'],
                'image_pages': results['image_pages'],
                'text_extraction_rate': f"{results['text_pages']/page_count*100:.1f}%",
                'ocr_usage_rate': f"{results['image_pages']/page_count*100:.1f}%",
                'average_confidence': f"{results['average_confidence']:.2f}",
                'total_text_length': len(results['total_text'])
            }
            
            doc.close()
            
            logger.info(f"Hybrid PDF processing completed. Results saved to: {output_path}")
            return results
            
        except Exception as e:
            logger.error(f"Error processing hybrid PDF {pdf_path}: {e}")
            raise
    
    def _process_page_intelligently(self, page, page_num: int, output_path: Path) -> Dict[str, any]:
        """
        Intelligently process a PDF page (text vs image)
        
        Args:
            page: PDF page object
            page_num: Page number (0-based)
            output_path: Directory to save extracted images
            
        Returns:
            Page processing results
        """
        try:
            # First, try to extract text directly
            text_content = page.get_text().strip()
            
            if text_content and len(text_content) > 50:  # Significant text content
                # This is a text-based page
                logger.info(f"Page {page_num + 1}: Text-based page detected ({len(text_content)} characters)")
                
                return {
                    'page_number': page_num + 1,
                    'page_type': 'text',
                    'extracted_text': text_content,
                    'text_length': len(text_content),
                    'confidence': 1.0,  # Perfect confidence for text extraction
                    'ocr_text': '',
                    'tesseract_text': '',
                    'easyocr_text': '',
                    'image_path': '',
                    'success': True,
                    'processing_method': 'direct_text_extraction'
                }
            
            else:
                # This is an image-based page, need OCR
                logger.info(f"Page {page_num + 1}: Image-based page detected, running OCR...")
                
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
                if self.use_olmocr and self.olmocr_engine:
                    # Use OLMOCR for better accuracy
                    ocr_result = self.olmocr_engine.process_image_array(img)
                    if ocr_result.get('success', False):
                        # Format OLMOCR result to match expected structure
                        ocr_result = {
                            'combined_text': ocr_result.get('text', ''),
                            'tesseract_text': '',
                            'easyocr_text': '',
                            'confidence': ocr_result.get('confidence', 0.9),
                            'method': 'olmocr'
                        }
                    else:
                        # Fallback to standard OCR if OLMOCR fails
                        logger.warning("OLMOCR failed, falling back to standard OCR")
                        ocr_result = self.ocr_engine.process_image_array(img)
                else:
                    # Use standard OCR
                    ocr_result = self.ocr_engine.process_image_array(img)
                
                return {
                    'page_number': page_num + 1,
                    'page_type': 'image',
                    'extracted_text': ocr_result.get('combined_text', ''),
                    'text_length': len(ocr_result.get('combined_text', '')),
                    'confidence': ocr_result.get('confidence', 0.0),
                    'ocr_text': ocr_result.get('combined_text', ''),
                    'tesseract_text': ocr_result.get('tesseract_text', ''),
                    'easyocr_text': ocr_result.get('easyocr_text', ''),
                    'image_path': str(image_path),
                    'success': True,
                    'processing_method': 'ocr_processing'
                }
                
        except Exception as e:
            logger.error(f"Error processing page {page_num + 1}: {e}")
            return {
                'page_number': page_num + 1,
                'page_type': 'unknown',
                'extracted_text': '',
                'text_length': 0,
                'confidence': 0.0,
                'ocr_text': '',
                'tesseract_text': '',
                'easyocr_text': '',
                'image_path': '',
                'success': False,
                'error': str(e),
                'processing_method': 'failed'
            }
    
    def get_page_analysis(self, pdf_path: str) -> Dict[str, any]:
        """
        Analyze PDF to determine page types without full processing
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            Analysis of page types
        """
        pdf_path = Path(pdf_path)
        
        try:
            doc = fitz.open(pdf_path)
            page_count = len(doc)
            
            analysis = {
                'pdf_path': str(pdf_path),
                'page_count': page_count,
                'page_types': [],
                'text_pages': 0,
                'image_pages': 0,
                'unknown_pages': 0
            }
            
            for page_num in range(page_count):
                page = doc.load_page(page_num)
                text_content = page.get_text().strip()
                
                if text_content and len(text_content) > 50:
                    page_type = 'text'
                    analysis['text_pages'] += 1
                else:
                    page_type = 'image'
                    analysis['image_pages'] += 1
                
                analysis['page_types'].append({
                    'page_number': page_num + 1,
                    'type': page_type,
                    'text_length': len(text_content),
                    'has_significant_text': len(text_content) > 50
                })
            
            doc.close()
            
            analysis['text_percentage'] = f"{analysis['text_pages']/page_count*100:.1f}%"
            analysis['image_percentage'] = f"{analysis['image_pages']/page_count*100:.1f}%"
            
            return analysis
            
        except Exception as e:
            logger.error(f"Error analyzing PDF {pdf_path}: {e}")
            raise

def process_hybrid_pdf(pdf_path: str, output_dir: Optional[str] = None, use_olmocr: bool = False, olmocr_local: bool = False):
    """
    Convenience function to process a hybrid PDF
    
    Args:
        pdf_path: Path to PDF file
        output_dir: Directory to save results
        use_olmocr: Whether to use OLMOCR for OCR processing
        olmocr_local: Whether to use local OLMOCR installation (requires GPU)
        
    Returns:
        Processing results
    """
    processor = HybridPDFProcessor(use_olmocr=use_olmocr, olmocr_local=olmocr_local)
    return processor.process_hybrid_pdf(pdf_path, output_dir)

def analyze_pdf_structure(pdf_path: str):
    """
    Analyze PDF structure to understand page types
    
    Args:
        pdf_path: Path to PDF file
        
    Returns:
        PDF structure analysis
    """
    processor = HybridPDFProcessor()
    return processor.get_page_analysis(pdf_path)

if __name__ == "__main__":
    # Test the hybrid processor
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python hybrid_pdf_processor.py <pdf_file> [output_directory]")
        print("       python hybrid_pdf_processor.py --analyze <pdf_file>")
        sys.exit(1)
    
    if sys.argv[1] == '--analyze':
        if len(sys.argv) < 3:
            print("Usage: python hybrid_pdf_processor.py --analyze <pdf_file>")
            sys.exit(1)
        
        pdf_file = sys.argv[2]
        try:
            analysis = analyze_pdf_structure(pdf_file)
            print(f"📊 PDF Structure Analysis: {pdf_file}")
            print("=" * 50)
            print(f"📄 Total Pages: {analysis['page_count']}")
            print(f"📝 Text Pages: {analysis['text_pages']} ({analysis['text_percentage']})")
            print(f"🖼️  Image Pages: {analysis['image_pages']} ({analysis['image_percentage']})")
            print()
            print("📋 Page-by-Page Analysis:")
            for page_info in analysis['page_types']:
                status = "✅" if page_info['has_significant_text'] else "🖼️"
                print(f"  {status} Page {page_info['page_number']}: {page_info['type']} ({page_info['text_length']} chars)")
            
        except Exception as e:
            print(f"❌ Error: {e}")
            sys.exit(1)
    
    else:
        pdf_file = sys.argv[1]
        output_dir = sys.argv[2] if len(sys.argv) > 2 else None
        
        try:
            results = process_hybrid_pdf(pdf_file, output_dir)
            print(f"✅ Hybrid PDF processed successfully!")
            print(f"📄 Pages: {results['page_count']}")
            print(f"📝 Text Pages: {results['text_pages']}")
            print(f"🖼️  Image Pages: {results['image_pages']}")
            print(f"📁 Output: {results['output_directory']}")
            print(f"📊 Average Confidence: {results['average_confidence']:.2f}")
            print(f"📝 Total Text Length: {len(results['total_text'])} characters")
            
        except Exception as e:
            print(f"❌ Error: {e}")
            sys.exit(1)
