"""
Comprehensive PDF Processor
Handles PDFs with mixed content (text + images) on the same page
"""

import fitz  # PyMuPDF
from PIL import Image
import io
import logging
from pathlib import Path
from typing import Dict, List, Tuple, Optional
from .ocr_engine import OCREngine

logger = logging.getLogger(__name__)

class ComprehensivePDFProcessor:
    """Process PDFs with mixed content (text + images) on the same page"""
    
    def __init__(self, ocr_engine: Optional[OCREngine] = None):
        """
        Initialize comprehensive PDF processor
        
        Args:
            ocr_engine: OCR engine instance (optional)
        """
        self.ocr_engine = ocr_engine or OCREngine()
        logger.info("Comprehensive PDF Processor initialized")
    
    def process_mixed_content_pdf(self, pdf_path: str, output_dir: Optional[str] = None) -> Dict[str, any]:
        """
        Process PDF with mixed content (text + images) on each page
        
        Args:
            pdf_path: Path to PDF file
            output_dir: Directory to save extracted images (optional)
            
        Returns:
            Dictionary with comprehensive processing results
        """
        pdf_path = Path(pdf_path)
        
        if not pdf_path.exists():
            raise FileNotFoundError(f"PDF not found: {pdf_path}")
        
        # Create output directory if specified
        if output_dir:
            output_path = Path(output_dir)
            output_path.mkdir(exist_ok=True)
        else:
            output_path = pdf_path.parent / f"{pdf_path.stem}_comprehensive_processed"
            output_path.mkdir(exist_ok=True)
        
        try:
            # Open PDF
            doc = fitz.open(pdf_path)
            page_count = len(doc)
            
            logger.info(f"Processing mixed-content PDF: {pdf_path.name} ({page_count} pages)")
            
            results = {
                'pdf_path': str(pdf_path),
                'page_count': page_count,
                'output_directory': str(output_path),
                'pages': [],
                'total_text_length': 0,
                'total_image_count': 0,
                'total_confidence': 0.0,
                'processing_summary': {}
            }
            
            # Process each page
            for page_num in range(page_count):
                page = doc.load_page(page_num)
                page_result = self._process_mixed_content_page(page, page_num, output_path)
                results['pages'].append(page_result)
                
                # Accumulate statistics
                results['total_text_length'] += page_result['total_text_length']
                results['total_image_count'] += page_result['image_count']
                results['total_confidence'] += page_result['average_confidence']
            
            # Calculate overall statistics
            if results['pages']:
                results['average_confidence'] = results['total_confidence'] / len(results['pages'])
                results['average_text_per_page'] = results['total_text_length'] / page_count
                results['average_images_per_page'] = results['total_image_count'] / page_count
            
            # Create processing summary
            results['processing_summary'] = {
                'total_pages': page_count,
                'total_text_length': results['total_text_length'],
                'total_image_count': results['total_image_count'],
                'average_text_per_page': f"{results['average_text_per_page']:.0f} characters",
                'average_images_per_page': f"{results['average_images_per_page']:.1f} images",
                'average_confidence': f"{results['average_confidence']:.2f}"
            }
            
            doc.close()
            
            logger.info(f"Comprehensive PDF processing completed. Results saved to: {output_path}")
            return results
            
        except Exception as e:
            logger.error(f"Error processing comprehensive PDF {pdf_path}: {e}")
            raise
    
    def _process_mixed_content_page(self, page, page_num: int, output_path: Path) -> Dict[str, any]:
        """
        Process a single page with mixed content (text + images)
        
        Args:
            page: PDF page object
            page_num: Page number (0-based)
            output_path: Directory to save extracted images
            
        Returns:
            Page processing results with both text and image content
        """
        try:
            # Extract text content from the page
            text_content = page.get_text().strip()
            
            # Extract images from the page
            image_list = page.get_images()
            page_images = []
            
            # Process each image on the page
            for img_index, img in enumerate(image_list):
                try:
                    xref = img[0]
                    pix = fitz.Pixmap(page.parent, xref)
                    
                    if pix.n - pix.alpha < 4:  # GRAY or RGB
                        # Convert to PIL Image
                        img_data = pix.tobytes("png")
                        img_pil = Image.open(io.BytesIO(img_data))
                        
                        # Save image
                        image_filename = f"page_{page_num + 1:03d}_image_{img_index + 1:03d}.png"
                        image_path = output_path / image_filename
                        img_pil.save(image_path, "PNG")
                        
                        # Run OCR on the image
                        ocr_result = self.ocr_engine.process_image_array(img_pil)
                        
                        page_images.append({
                            'image_index': img_index,
                            'image_path': str(image_path),
                            'size': img_pil.size,
                            'mode': img_pil.mode,
                            'ocr_text': ocr_result.get('combined_text', ''),
                            'tesseract_text': ocr_result.get('tesseract_text', ''),
                            'easyocr_text': ocr_result.get('easyocr_text', ''),
                            'confidence': ocr_result.get('confidence', 0.0)
                        })
                        
                        logger.info(f"Page {page_num + 1}, Image {img_index + 1}: OCR completed, confidence: {ocr_result.get('confidence', 0.0):.2f}")
                    
                    pix = None  # Free memory
                    
                except Exception as e:
                    logger.warning(f"Failed to process image {img_index} from page {page_num + 1}: {e}")
                    page_images.append({
                        'image_index': img_index,
                        'error': str(e),
                        'ocr_text': '',
                        'confidence': 0.0
                    })
            
            # Combine all text content (page text + OCR from images)
            combined_text = text_content
            ocr_texts = []
            
            for img in page_images:
                if img.get('ocr_text'):
                    ocr_texts.append(f"[Image {img['image_index'] + 1}]: {img['ocr_text']}")
            
            if ocr_texts:
                combined_text += "\n\n--- IMAGE CONTENT ---\n\n" + "\n\n".join(ocr_texts)
            
            # Calculate average confidence for the page
            confidences = [img.get('confidence', 0.0) for img in page_images if img.get('confidence', 0.0) > 0]
            average_confidence = sum(confidences) / len(confidences) if confidences else 0.0
            
            return {
                'page_number': page_num + 1,
                'page_text': text_content,
                'page_text_length': len(text_content),
                'images': page_images,
                'image_count': len(page_images),
                'combined_text': combined_text,
                'total_text_length': len(combined_text),
                'average_confidence': average_confidence,
                'success': True,
                'processing_method': 'mixed_content_processing'
            }
                
        except Exception as e:
            logger.error(f"Error processing page {page_num + 1}: {e}")
            return {
                'page_number': page_num + 1,
                'page_text': '',
                'page_text_length': 0,
                'images': [],
                'image_count': 0,
                'combined_text': '',
                'total_text_length': 0,
                'average_confidence': 0.0,
                'success': False,
                'error': str(e),
                'processing_method': 'failed'
            }
    
    def get_detailed_page_analysis(self, pdf_path: str) -> Dict[str, any]:
        """
        Get detailed analysis of PDF content without full processing
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            Detailed content analysis
        """
        pdf_path = Path(pdf_path)
        
        try:
            doc = fitz.open(pdf_path)
            page_count = len(doc)
            
            analysis = {
                'pdf_path': str(pdf_path),
                'page_count': page_count,
                'page_details': [],
                'total_text_length': 0,
                'total_image_count': 0
            }
            
            for page_num in range(page_count):
                page = doc.load_page(page_num)
                
                # Get text content
                text_content = page.get_text().strip()
                text_length = len(text_content)
                
                # Get image count
                image_list = page.get_images()
                image_count = len(image_list)
                
                # Determine content type
                if text_length > 100 and image_count > 0:
                    content_type = 'mixed'
                elif text_length > 100:
                    content_type = 'text_only'
                elif image_count > 0:
                    content_type = 'image_only'
                else:
                    content_type = 'empty'
                
                analysis['page_details'].append({
                    'page_number': page_num + 1,
                    'content_type': content_type,
                    'text_length': text_length,
                    'image_count': image_count,
                    'has_significant_text': text_length > 100,
                    'has_images': image_count > 0
                })
                
                analysis['total_text_length'] += text_length
                analysis['total_image_count'] += image_count
            
            doc.close()
            
            # Calculate percentages
            mixed_pages = sum(1 for p in analysis['page_details'] if p['content_type'] == 'mixed')
            text_only_pages = sum(1 for p in analysis['page_details'] if p['content_type'] == 'text_only')
            image_only_pages = sum(1 for p in analysis['page_details'] if p['content_type'] == 'image_only')
            
            analysis['content_distribution'] = {
                'mixed_content_pages': mixed_pages,
                'text_only_pages': text_only_pages,
                'image_only_pages': image_only_pages,
                'mixed_percentage': f"{mixed_pages/page_count*100:.1f}%",
                'text_only_percentage': f"{text_only_pages/page_count*100:.1f}%",
                'image_only_percentage': f"{image_only_pages/page_count*100:.1f}%"
            }
            
            return analysis
            
        except Exception as e:
            logger.error(f"Error analyzing PDF {pdf_path}: {e}")
            raise

def process_mixed_content_pdf(pdf_path: str, output_dir: Optional[str] = None):
    """
    Convenience function to process a PDF with mixed content
    
    Args:
        pdf_path: Path to PDF file
        output_dir: Directory to save results
        
    Returns:
        Processing results
    """
    processor = ComprehensivePDFProcessor()
    return processor.process_mixed_content_pdf(pdf_path, output_dir)

def analyze_mixed_content_pdf(pdf_path: str):
    """
    Analyze PDF to understand mixed content structure
    
    Args:
        pdf_path: Path to PDF file
        
    Returns:
        Mixed content analysis
    """
    processor = ComprehensivePDFProcessor()
    return processor.get_detailed_page_analysis(pdf_path)

if __name__ == "__main__":
    # Test the comprehensive processor
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python comprehensive_pdf_processor.py <pdf_file> [output_directory]")
        print("       python comprehensive_pdf_processor.py --analyze <pdf_file>")
        sys.exit(1)
    
    if sys.argv[1] == '--analyze':
        if len(sys.argv) < 3:
            print("Usage: python comprehensive_pdf_processor.py --analyze <pdf_file>")
            sys.exit(1)
        
        pdf_file = sys.argv[2]
        try:
            analysis = analyze_mixed_content_pdf(pdf_file)
            print(f"📊 Mixed Content PDF Analysis: {pdf_file}")
            print("=" * 60)
            print(f"📄 Total Pages: {analysis['page_count']}")
            print(f"📝 Total Text Length: {analysis['total_text_length']:,} characters")
            print(f"🖼️  Total Images: {analysis['total_image_count']}")
            print()
            
            dist = analysis['content_distribution']
            print("📋 Content Distribution:")
            print(f"  🔄 Mixed Content: {dist['mixed_content_pages']} pages ({dist['mixed_percentage']})")
            print(f"  📝 Text Only: {dist['text_only_pages']} pages ({dist['text_only_percentage']})")
            print(f"  🖼️  Image Only: {dist['image_only_pages']} pages ({dist['image_only_percentage']})")
            print()
            
            print("📋 Page-by-Page Details:")
            for page_info in analysis['page_details']:
                if page_info['content_type'] == 'mixed':
                    icon = "🔄"
                elif page_info['content_type'] == 'text_only':
                    icon = "📝"
                elif page_info['content_type'] == 'image_only':
                    icon = "🖼️"
                else:
                    icon = "⚪"
                
                print(f"  {icon} Page {page_info['page_number']}: {page_info['content_type']} "
                      f"({page_info['text_length']} chars, {page_info['image_count']} images)")
            
        except Exception as e:
            print(f"❌ Error: {e}")
            sys.exit(1)
    
    else:
        pdf_file = sys.argv[1]
        output_dir = sys.argv[2] if len(sys.argv) > 2 else None
        
        try:
            results = process_mixed_content_pdf(pdf_file, output_dir)
            print(f"✅ Mixed Content PDF processed successfully!")
            print(f"📄 Pages: {results['page_count']}")
            print(f"📝 Total Text Length: {results['total_text_length']:,} characters")
            print(f"🖼️  Total Images: {results['total_image_count']}")
            print(f"📁 Output: {results['output_directory']}")
            print(f"📊 Average Confidence: {results['average_confidence']:.2f}")
            print(f"📝 Average Text per Page: {results['average_text_per_page']:.0f} characters")
            print(f"🖼️  Average Images per Page: {results['average_images_per_page']:.1f} images")
            
        except Exception as e:
            print(f"❌ Error: {e}")
            sys.exit(1)
