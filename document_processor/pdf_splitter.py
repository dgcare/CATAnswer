"""
PDF Splitter for Scanned Double-Page Documents

This module provides functionality to split scanned PDFs that contain
double-page spreads into individual left and right pages.
"""

import fitz  # PyMuPDF
from PIL import Image
import numpy as np
from typing import List, Tuple, Optional
import os
from pathlib import Path


class PDFSplitter:
    """Splits scanned PDFs into left and right pages."""
    
    def __init__(self):
        self.supported_formats = ['.pdf']
    
    def split_double_page_pdf(self, 
                             input_path: str, 
                             output_dir: str = None,
                             split_method: str = 'vertical',
                             overlap_pixels: int = 0) -> List[str]:
        """
        Split a scanned PDF with double pages into individual pages.
        
        Args:
            input_path: Path to the input PDF file
            output_dir: Directory to save split pages (default: same as input)
            split_method: 'vertical' (left/right) or 'horizontal' (top/bottom)
            overlap_pixels: Number of pixels to overlap between split pages
            
        Returns:
            List of paths to the created individual page PDFs
        """
        if not os.path.exists(input_path):
            raise FileNotFoundError(f"Input file not found: {input_path}")
        
        # Set output directory
        if output_dir is None:
            output_dir = os.path.dirname(input_path)
        
        os.makedirs(output_dir, exist_ok=True)
        
        # Open PDF
        pdf_document = fitz.open(input_path)
        output_files = []
        
        try:
            for page_num in range(len(pdf_document)):
                page = pdf_document.load_page(page_num)
                
                # Get page dimensions
                page_width = page.rect.width
                page_height = page.rect.height
                
                # Determine if this is a double-page spread
                if self._is_double_page_spread(page_width, page_height):
                    # Split the page
                    left_page, right_page = self._split_page(
                        page, split_method, overlap_pixels
                    )
                    
                    # Save split pages
                    base_name = Path(input_path).stem
                    left_path = os.path.join(output_dir, f"{base_name}_page_{page_num + 1}_left.pdf")
                    right_path = os.path.join(output_dir, f"{base_name}_page_{page_num + 1}_right.pdf")
                    
                    self._save_page_as_pdf(left_page, left_path)
                    self._save_page_as_pdf(right_page, right_path)
                    
                    output_files.extend([left_path, right_path])
                else:
                    # Single page - save as is
                    output_path = os.path.join(output_dir, f"{base_name}_page_{page_num + 1}.pdf")
                    self._save_page_as_pdf(page, output_path)
                    output_files.append(output_path)
        
        finally:
            pdf_document.close()
        
        return output_files
    
    def _is_double_page_spread(self, width: float, height: float) -> bool:
        """
        Determine if a page is likely a double-page spread.
        
        Args:
            width: Page width in points
            height: Page height in points
            
        Returns:
            True if the page appears to be a double-page spread
        """
        # Convert points to pixels (1 point = 1.333 pixels)
        width_px = width * 1.333
        height_px = height * 1.333
        
        # Check if width is significantly larger than height (landscape double-page)
        if width_px > height_px * 1.5:
            return True
        
        # Check if height is significantly larger than width (portrait double-page)
        if height_px > width_px * 1.5:
            return True
        
        return False
    
    def _split_page(self, 
                    page: fitz.Page, 
                    split_method: str = 'vertical',
                    overlap_pixels: int = 0) -> Tuple[fitz.Page, fitz.Page]:
        """
        Split a page into left and right halves.
        
        Args:
            page: PyMuPDF page object
            split_method: 'vertical' (left/right) or 'horizontal' (top/bottom)
            overlap_pixels: Number of pixels to overlap between split pages
            
        Returns:
            Tuple of (left_page, right_page) as PyMuPDF page objects
        """
        # Get page dimensions
        page_width = page.rect.width
        page_height = page.rect.height
        
        # Convert overlap from pixels to points
        overlap_points = overlap_pixels / 1.333
        
        if split_method == 'vertical':
            # Split vertically (left/right)
            split_point = page_width / 2
            
            # Create left page
            left_rect = fitz.Rect(0, 0, split_point + overlap_points, page_height)
            left_page = page.get_pixmap(clip=left_rect)
            
            # Create right page
            right_rect = fitz.Rect(split_point - overlap_points, 0, page_width, page_height)
            right_page = page.get_pixmap(clip=right_rect)
            
        elif split_method == 'horizontal':
            # Split horizontally (top/bottom)
            split_point = page_height / 2
            
            # Create top page
            top_rect = fitz.Rect(0, 0, page_width, split_point + overlap_points)
            left_page = page.get_pixmap(clip=top_rect)
            
            # Create bottom page
            bottom_rect = fitz.Rect(0, split_point - overlap_points, page_width, page_height)
            right_page = page.get_pixmap(clip=bottom_rect)
            
        else:
            raise ValueError(f"Unsupported split_method: {split_method}")
        
        return left_page, right_page
    
    def _save_page_as_pdf(self, pixmap: fitz.Pixmap, output_path: str):
        """
        Save a pixmap as a PDF file.
        
        Args:
            pixmap: PyMuPDF pixmap object
            output_path: Path where to save the PDF
        """
        # Create a new PDF document
        new_doc = fitz.open()
        
        # Create a new page with the same dimensions as the pixmap
        new_page = new_doc.new_page(width=pixmap.width, height=pixmap.height)
        
        # Insert the pixmap image into the page
        new_page.insert_image(new_page.rect, pixmap=pixmap)
        
        # Save the document
        new_doc.save(output_path)
        new_doc.close()
    
    def analyze_pdf_structure(self, input_path: str) -> dict:
        """
        Analyze the structure of a PDF to determine if it needs splitting.
        
        Args:
            input_path: Path to the PDF file
            
        Returns:
            Dictionary with analysis results
        """
        if not os.path.exists(input_path):
            raise FileNotFoundError(f"Input file not found: {input_path}")
        
        pdf_document = fitz.open(input_path)
        analysis = {
            'total_pages': len(pdf_document),
            'pages_analysis': [],
            'recommended_action': 'no_splitting_needed',
            'double_page_count': 0
        }
        
        try:
            for page_num in range(len(pdf_document)):
                page = pdf_document.load_page(page_num)
                page_width = page.rect.width
                page_height = page.rect.height
                
                is_double = self._is_double_page_spread(page_width, page_height)
                
                page_info = {
                    'page_number': page_num + 1,
                    'width': page_width,
                    'height': page_height,
                    'aspect_ratio': page_width / page_height,
                    'is_double_page': is_double,
                    'recommended_split': 'vertical' if page_width > page_height else 'horizontal'
                }
                
                analysis['pages_analysis'].append(page_info)
                
                if is_double:
                    analysis['double_page_count'] += 1
            
            # Determine recommended action
            if analysis['double_page_count'] > 0:
                analysis['recommended_action'] = 'split_needed'
                analysis['estimated_output_pages'] = (
                    analysis['total_pages'] - analysis['double_page_count'] + 
                    analysis['double_page_count'] * 2
                )
        
        finally:
            pdf_document.close()
        
        return analysis


def main():
    """Command-line interface for PDF splitting."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Split scanned PDFs into individual pages')
    parser.add_argument('input_pdf', help='Path to input PDF file')
    parser.add_argument('-o', '--output-dir', help='Output directory (default: same as input)')
    parser.add_argument('-m', '--method', choices=['vertical', 'horizontal'], 
                       default='vertical', help='Split method (default: vertical)')
    parser.add_argument('--overlap', type=int, default=0, 
                       help='Overlap pixels between split pages (default: 0)')
    parser.add_argument('--analyze', action='store_true', 
                       help='Analyze PDF structure without splitting')
    
    args = parser.parse_args()
    
    splitter = PDFSplitter()
    
    if args.analyze:
        # Analyze only
        analysis = splitter.analyze_pdf_structure(args.input_pdf)
        print(f"PDF Analysis Results:")
        print(f"Total pages: {analysis['total_pages']}")
        print(f"Double-page spreads: {analysis['double_page_count']}")
        print(f"Recommended action: {analysis['recommended_action']}")
        
        if analysis['recommended_action'] == 'split_needed':
            print(f"Estimated output pages: {analysis['estimated_output_pages']}")
        
        print("\nPage-by-page analysis:")
        for page_info in analysis['pages_analysis']:
            status = "DOUBLE-PAGE" if page_info['is_double_page'] else "SINGLE-PAGE"
            print(f"  Page {page_info['page_number']}: {status} "
                  f"({page_info['width']:.1f}x{page_info['height']:.1f})")
    
    else:
        # Split the PDF
        try:
            output_files = splitter.split_double_page_pdf(
                args.input_pdf, 
                args.output_dir, 
                args.method, 
                args.overlap
            )
            
            print(f"Successfully split PDF into {len(output_files)} files:")
            for file_path in output_files:
                print(f"  {file_path}")
                
        except Exception as e:
            print(f"Error: {e}")


if __name__ == "__main__":
    main()
