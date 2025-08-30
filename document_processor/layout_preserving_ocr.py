import fitz  # PyMuPDF
import cv2
import numpy as np
from PIL import Image
import io
import json
from typing import Dict, List, Tuple, Union, Optional
from dataclasses import dataclass
from pathlib import Path
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class TextBlock:
    """Represents a text block with positioning and formatting"""
    text: str
    x0: float
    y0: float
    x1: float
    y1: float
    font_name: str
    font_size: float
    is_bold: bool
    is_italic: bool
    is_underlined: bool
    page_number: int

@dataclass
class ImageBlock:
    """Represents an image with positioning"""
    image_data: bytes
    x0: float
    y0: float
    x1: float
    y1: float
    width: float
    height: float
    page_number: int
    ocr_text: str = ""
    confidence: float = 0.0

@dataclass
class TableBlock:
    """Represents a table with positioning"""
    cells: List[List[str]]
    x0: float
    y0: float
    x1: float
    y1: float
    page_number: int
    rows: int
    cols: int

@dataclass
class PageLayout:
    """Complete layout information for a page"""
    page_number: int
    width: float
    height: float
    text_blocks: List[TextBlock]
    image_blocks: List[ImageBlock]
    table_blocks: List[TableBlock]
    content_type: str  # 'text', 'image', 'mixed'

class LayoutPreservingOCREngine:
    """
    OCR engine that preserves original PDF layout while extracting text
    """
    
    def __init__(self, ocr_engine=None):
        """
        Initialize the layout-preserving OCR engine
        
        Args:
            ocr_engine: OCR engine instance (EasyOCR, Tesseract, etc.)
        """
        self.ocr_engine = ocr_engine
        self.layout_data = {}
        
    def analyze_pdf_layout(self, pdf_path: str) -> Dict[int, PageLayout]:
        """
        Analyze PDF and extract complete layout information
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            Dictionary mapping page numbers to PageLayout objects
        """
        logger.info(f"Analyzing PDF layout: {pdf_path}")
        
        try:
            doc = fitz.open(pdf_path)
            layout_data = {}
            
            for page_num in range(len(doc)):
                page = doc[page_num]
                logger.info(f"Processing page {page_num + 1}")
                
                # Extract page dimensions
                page_width = page.rect.width
                page_height = page.rect.height
                
                # Analyze content type
                content_type = self._determine_content_type(page)
                
                # Extract text blocks with positioning
                text_blocks = self._extract_text_blocks(page, page_num)
                
                # Extract images with positioning
                image_blocks = self._extract_image_blocks(page, page_num)
                
                # Extract tables (if any)
                table_blocks = self._extract_table_blocks(page, page_num)
                
                # Create page layout
                page_layout = PageLayout(
                    page_number=page_num + 1,
                    width=page_width,
                    height=page_height,
                    text_blocks=text_blocks,
                    image_blocks=image_blocks,
                    table_blocks=table_blocks,
                    content_type=content_type
                )
                
                layout_data[page_num + 1] = page_layout
                
            doc.close()
            self.layout_data = layout_data
            logger.info(f"Layout analysis complete for {len(layout_data)} pages")
            return layout_data
            
        except Exception as e:
            logger.error(f"Error analyzing PDF layout: {e}")
            raise
    
    def _determine_content_type(self, page) -> str:
        """
        Determine if page is text, image, or mixed content
        
        Args:
            page: PyMuPDF page object
            
        Returns:
            Content type string: 'text', 'image', or 'mixed'
        """
        # Get text blocks
        text_blocks = page.get_text("dict")["blocks"]
        
        # Count text vs image blocks
        text_count = 0
        image_count = 0
        
        for block in text_blocks:
            if block["type"] == 0:  # Text block
                text_count += 1
            elif block["type"] == 1:  # Image block
                image_count += 1
        
        # Determine content type
        if text_count > 0 and image_count == 0:
            return "text"
        elif text_count == 0 and image_count == 0:
            return "image"  # No text blocks means it's an image
        else:
            return "mixed"
    
    def _extract_text_blocks(self, page, page_num: int) -> List[TextBlock]:
        """
        Extract text blocks with positioning and formatting
        
        Args:
            page: PyMuPDF page object
            page_num: Page number (0-indexed)
            
        Returns:
            List of TextBlock objects
        """
        text_blocks = []
        
        try:
            # Get text with detailed information
            text_dict = page.get_text("dict")
            
            for block in text_dict["blocks"]:
                if block["type"] == 0:  # Text block
                    for line in block["lines"]:
                        for span in line["spans"]:
                            # Extract font information
                            font_name = span["font"]
                            font_size = span["size"]
                            
                            # Check for formatting (basic detection)
                            is_bold = "bold" in font_name.lower() or span.get("flags", 0) & 2**4
                            is_italic = "italic" in font_name.lower() or span.get("flags", 0) & 2**1
                            is_underlined = span.get("flags", 0) & 2**2
                            
                            text_block = TextBlock(
                                text=span["text"],
                                x0=span["bbox"][0],
                                y0=span["bbox"][1],
                                x1=span["bbox"][2],
                                y1=span["bbox"][3],
                                font_name=font_name,
                                font_size=font_size,
                                is_bold=is_bold,
                                is_italic=is_italic,
                                is_underlined=is_underlined,
                                page_number=page_num + 1
                            )
                            text_blocks.append(text_block)
                            
        except Exception as e:
            logger.error(f"Error extracting text blocks from page {page_num + 1}: {e}")
        
        return text_blocks
    
    def _extract_image_blocks(self, page, page_num: int) -> List[ImageBlock]:
        """
        Extract images with positioning
        
        Args:
            page: PyMuPDF page object
            page_num: Page number (0-indexed)
            
        Returns:
            List of ImageBlock objects
        """
        image_blocks = []
        
        try:
            # First try to get individual images
            image_list = page.get_images()
            
            for img_index, img in enumerate(image_list):
                try:
                    # Get image data
                    xref = img[0]
                    pix = fitz.Pixmap(page.parent, xref)
                    
                    # Convert to PIL Image for OCR
                    img_data = pix.tobytes("png")
                    
                    # Get image rectangle (position on page)
                    img_rect = page.get_image_bbox(img)
                    
                    image_block = ImageBlock(
                        image_data=img_data,
                        x0=img_rect.x0,
                        y0=img_rect.y0,
                        x1=img_rect.x1,
                        y1=img_rect.y1,
                        width=img_rect.width,
                        height=img_rect.height,
                        page_number=page_num + 1
                    )
                    
                    image_blocks.append(image_block)
                    pix = None  # Free memory
                    
                except Exception as e:
                    logger.warning(f"Error processing image {img_index} on page {page_num + 1}: {e}")
                    continue
            
            # If no individual images found, treat the entire page as an image
            if not image_blocks:
                try:
                    logger.info(f"Treating page {page_num + 1} as full-page image")
                    
                    # Render the entire page as an image
                    mat = fitz.Matrix(2.0, 2.0)  # 2x zoom for better quality
                    pix = page.get_pixmap(matrix=mat)
                    
                    # Convert to PIL Image for OCR
                    img_data = pix.tobytes("png")
                    
                    # Get page dimensions
                    page_rect = page.rect
                    
                    image_block = ImageBlock(
                        image_data=img_data,
                        x0=page_rect.x0,
                        y0=page_rect.y0,
                        x1=page_rect.x1,
                        y1=page_rect.y1,
                        width=page_rect.width,
                        height=page_rect.height,
                        page_number=page_num + 1
                    )
                    
                    image_blocks.append(image_block)
                    pix = None  # Free memory
                    
                except Exception as e:
                    logger.error(f"Error treating page {page_num + 1} as full-page image: {e}")
                    
        except Exception as e:
            logger.error(f"Error extracting images from page {page_num + 1}: {e}")
        
        return image_blocks
    
    def _extract_table_blocks(self, page, page_num: int) -> List[TableBlock]:
        """
        Extract tables with positioning (basic implementation)
        
        Args:
            page: PyMuPDF page object
            page_num: Page number (0-indexed)
            
        Returns:
            List of TableBlock objects
        """
        # TODO: Implement table detection and extraction
        # For now, return empty list
        return []
    
    def run_ocr_on_images(self) -> None:
        """
        Run OCR on all extracted images and store results
        """
        if not self.ocr_engine:
            logger.warning("No OCR engine provided, skipping OCR processing")
            return
        
        logger.info("Running OCR on extracted images...")
        
        for page_num, page_layout in self.layout_data.items():
            for image_block in page_layout.image_blocks:
                try:
                    # Convert image data to PIL Image
                    pil_image = Image.open(io.BytesIO(image_block.image_data))
                    
                    # Run OCR
                    ocr_result = self.ocr_engine.extract_text_hybrid(pil_image)
                    
                    # Store OCR results
                    if ocr_result and len(ocr_result) > 0:
                        # Combine all detected text
                        combined_text = " ".join([item[1] for item in ocr_result])
                        image_block.ocr_text = combined_text
                        image_block.confidence = 0.8  # Default confidence
                        
                        logger.info(f"OCR completed for image on page {page_num}")
                    else:
                        image_block.ocr_text = ""
                        image_block.confidence = 0.0
                        
                except Exception as e:
                    logger.error(f"Error running OCR on image on page {page_num}: {e}")
                    image_block.ocr_text = ""
                    image_block.confidence = 0.0
    
    def export_layout_preserved_pdf(self, output_path: str) -> str:
        """
        Export PDF with original layout preserved and OCR text integrated
        
        Args:
            output_path: Path for the output PDF
            
        Returns:
            Path to the created PDF
        """
        logger.info(f"Exporting layout-preserved PDF: {output_path}")
        
        try:
            # Create a new PDF document
            doc = fitz.open()
            
            for page_num in sorted(self.layout_data.keys()):
                page_layout = self.layout_data[page_num]
                
                # Create new page with same dimensions
                page = doc.new_page(width=page_layout.width, height=page_layout.height)
                
                # Add text blocks
                for text_block in page_layout.text_blocks:
                    # Calculate text position (PDF coordinates)
                    text_rect = fitz.Rect(
                        text_block.x0,
                        text_block.y0,
                        text_block.x1,
                        text_block.y1
                    )
                    
                    # Insert text with original formatting
                    page.insert_text(
                        point=(text_block.x0, text_block.y1),  # Bottom-left point
                        text=text_block.text,
                        fontsize=text_block.font_size,
                        fontname=text_block.font_name
                    )
                
                # Add image blocks with OCR text integrated as invisible layers
                for image_block in page_layout.image_blocks:
                    # Insert image
                    img_rect = fitz.Rect(
                        image_block.x0,
                        image_block.y0,
                        image_block.x1,
                        image_block.y1
                    )
                    
                    # Convert image data to PIL and then to fitz image
                    pil_image = Image.open(io.BytesIO(image_block.image_data))
                    
                    # Convert to bytes using save method
                    img_buffer = io.BytesIO()
                    pil_image.save(img_buffer, format="JPEG")
                    img_bytes = img_buffer.getvalue()
                    
                    page.insert_image(img_rect, stream=img_bytes)
                    
                    # Add OCR text as selectable text layer if available
                    if image_block.ocr_text:
                        try:
                            # Split OCR text into lines for better positioning
                            lines = image_block.ocr_text.split('\n')
                            
                            # Calculate text positioning to overlay the image content
                            # Use a more intelligent positioning strategy
                            if len(lines) > 1:
                                # Multiple lines - distribute evenly across image height
                                line_height = (image_block.height) / len(lines)
                                
                                for i, line in enumerate(lines):
                                    if line.strip():  # Skip empty lines
                                        # Position text to overlay the image content
                                        text_y = image_block.y0 + (i * line_height) + (line_height * 0.3)
                                        
                                        # Insert text as a subtle, readable layer
                                        # Use very light gray text that's visible but not intrusive
                                        page.insert_text(
                                            point=(image_block.x0 + 20, text_y),  # Offset from left edge
                                            text=line.strip(),
                                            fontsize=12,
                                            color=(0.8, 0.8, 0.8),  # Light gray text (readable but subtle)
                                            render_mode=0  # Normal rendering mode for text selection
                                        )
                            else:
                                # Single line - position in the middle of the image
                                text_y = image_block.y0 + (image_block.height * 0.5)
                                
                                # Insert the single line of text
                                page.insert_text(
                                    point=(image_block.x0 + 20, text_y),
                                    text=image_block.ocr_text.strip(),
                                    fontsize=14,
                                    color=(0.7, 0.7, 0.7),  # Medium gray text for better readability
                                    render_mode=0
                                )
                            
                            logger.info(f"OCR text layer added to page {page_num} with {len(lines)} lines")
                            
                        except Exception as e:
                            logger.error(f"Error adding OCR text layer to page {page_num}: {e}")
                            # Fallback: add visible text overlay for debugging
                            page.insert_text(
                                point=(image_block.x0, image_block.y1 + 10),
                                text=f"[OCR: {image_block.ocr_text[:100]}...]",
                                fontsize=10,
                                color=(0, 0, 1)  # Blue color for debugging
                            )
                
                # Add table blocks (if any)
                for table_block in page_layout.table_blocks:
                    # TODO: Implement table reconstruction
                    pass
            
            # Save the PDF
            doc.save(output_path)
            doc.close()
            
            logger.info(f"Layout-preserved PDF exported successfully: {output_path}")
            return output_path
            
        except Exception as e:
            logger.error(f"Error exporting layout-preserved PDF: {e}")
            raise
    
    def get_layout_summary(self) -> Dict:
        """
        Get a summary of the analyzed layout
        
        Returns:
            Dictionary with layout summary information
        """
        summary = {
            "total_pages": len(self.layout_data),
            "content_types": {},
            "text_blocks_count": 0,
            "image_blocks_count": 0,
            "table_blocks_count": 0,
            "pages_with_ocr": 0
        }
        
        for page_num, page_layout in self.layout_data.items():
            # Count content types
            content_type = page_layout.content_type
            summary["content_types"][content_type] = summary["content_types"].get(content_type, 0) + 1
            
            # Count blocks
            summary["text_blocks_count"] += len(page_layout.text_blocks)
            summary["image_blocks_count"] += len(page_layout.image_blocks)
            summary["table_blocks_count"] += len(page_layout.table_blocks)
            
            # Count pages with OCR
            if any(img.ocr_text for img in page_layout.image_blocks):
                summary["pages_with_ocr"] += 1
        
        return summary
