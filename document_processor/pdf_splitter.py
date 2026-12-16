"""
PDF Splitter for Scanned Double-Page Documents

This module provides functionality to split scanned PDFs that contain
double-page spreads into individual left and right pages.
"""

import fitz  # PyMuPDF
from PIL import Image
import numpy as np
from typing import List, Tuple, Optional
from io import BytesIO
try:
    from docx import Document
    from docx.shared import Inches
except Exception:
    Document = None  # type: ignore
    Inches = None  # type: ignore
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
                             overlap_pixels: int = 0,
                             force_split: bool = False,
                             aspect_ratio_threshold: float = 1.5,
                             combine_output: bool = True,
                             save_individual_files: bool = False,
                             combined_suffix: str = "_splitted.pdf",
                             optimize_pdf: bool = True,
                             output_format: str = 'pdf',
                             docx_jpeg_quality: int = 85,
                             docx_dpi: int = 200,
                             append_timestamp: bool = False) -> List[str]:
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
        
        # Open PDF with context manager to guarantee closure
        output_files = []

        # Prepare combined output
        base_name = Path(input_path).stem
        if output_dir is None:
            output_dir = os.path.dirname(input_path)
        # Output format handling
        output_format = output_format.lower()
        if output_format not in ('pdf', 'docx'):
            raise ValueError("output_format must be 'pdf' or 'docx'")

        # Build combined output path (optionally timestamped) and ensure dir
        ts = ""
        if append_timestamp:
            from datetime import datetime
            ts = datetime.now().strftime("_%Y%m%d_%H%M%S")
        suffix = combined_suffix if output_format == 'pdf' else '_splitted.docx'
        combined_output_path = os.path.join(output_dir, f"{base_name}{ts}{suffix}") if combine_output else None
        combined_doc = fitz.open() if (combine_output and output_format == 'pdf') else None

        # Collect regions for DOCX export
        regions_to_export: List[Tuple[int, fitz.Rect]] = []
        pages_written = 0
        
        try:
            with fitz.open(input_path) as pdf_document:
                total_pages = len(pdf_document)
                print(f"Processing {total_pages} pages...")
                for page_num in range(total_pages):
                    page = pdf_document.load_page(page_num)
                    print(f"  Page {page_num + 1}/{total_pages}")
                    
                    # Get page dimensions
                    page_width = page.rect.width
                    page_height = page.rect.height
                    print(f"    Dimensions: {page_width:.1f} x {page_height:.1f}")
                    
                    # Determine if this is a double-page spread (or forced)
                    is_double = force_split or self._is_double_page_spread(page_width, page_height, aspect_ratio_threshold)
                    print(f"    Force split: {force_split}, Is double: {is_double}")
                    
                    if is_double:
                        # Split the page
                        left_page, right_page = self._split_page(
                            page, split_method, overlap_pixels
                        )
                        # Save split pages (optional)
                        if save_individual_files:
                            left_path = os.path.join(output_dir, f"{base_name}_page_{page_num + 1}_left.pdf")
                            right_path = os.path.join(output_dir, f"{base_name}_page_{page_num + 1}_right.pdf")
                            self._save_region_as_pdf(pdf_document, page_num, left_page, left_path)
                            self._save_region_as_pdf(pdf_document, page_num, right_page, right_path)
                            output_files.extend([left_path, right_path])

                        # Always add to combined output if requested
                                                if combine_output:
                            if output_format == 'pdf' and combined_doc is not None:
                                # Create a temporary document for this page to avoid reference issues
                                with fitz.open(input_path) as temp_doc:
                                    self._append_region_to_doc(combined_doc, temp_doc, page_num, left_page)
                                    self._append_region_to_doc(combined_doc, temp_doc, page_num, right_page)
                                pages_written += 2
                                print(f"    -> Added left and right pages (total: {pages_written})")
                            elif output_format == 'docx':
                                regions_to_export.append((page_num, left_page))
                                regions_to_export.append((page_num, right_page))
                                pages_written += 2
                                print(f"    -> Added left and right regions (total: {pages_written})")
                    else:
                        # Single page - save as is
                        full_rect = fitz.Rect(0, 0, page_width, page_height)
                        if save_individual_files:
                            output_path = os.path.join(output_dir, f"{base_name}_page_{page_num + 1}.pdf")
                            self._save_region_as_pdf(pdf_document, page_num, full_rect, output_path)
                            output_files.append(output_path)
                        if combine_output:
                            if output_format == 'pdf' and combined_doc is not None:
                                # Create a temporary document for this page to avoid reference issues
                                with fitz.open(input_path) as temp_doc:
                                    self._append_region_to_doc(combined_doc, temp_doc, page_num, full_rect)
                                pages_written += 1
                                print(f"    -> Added single page (total: {pages_written})")
                            elif output_format == 'docx':
                                regions_to_export.append((page_num, full_rect))
                                pages_written += 1
                                print(f"    -> Added single region (total: {pages_written})")
                    del page
                print(f"Finished processing. Total pages written: {pages_written}")
        
        finally:
            # Save combined output last
            if combine_output and combined_output_path is not None:
                if output_format == 'pdf' and combined_doc is not None:
                    # Remove existing file to avoid stale caches
                    if os.path.exists(combined_output_path):
                        try:
                            os.remove(combined_output_path)
                        except Exception:
                            pass
                    # Save to temp then atomically replace
                    tmp_path = combined_output_path + ".tmp"
                    if optimize_pdf:
                        combined_doc.save(tmp_path, deflate=True, garbage=4, clean=True)
                    else:
                        combined_doc.save(tmp_path)
                    combined_doc.close()
                    # Verify page count
                    try:
                        with fitz.open(tmp_path) as _v:
                            if pages_written > 0 and len(_v) != pages_written:
                                raise RuntimeError(f"Verification failed: expected {pages_written} pages, got {len(_v)}")
                    except Exception as _verr:
                        raise
                    os.replace(tmp_path, combined_output_path)
                    output_files = [combined_output_path] + output_files
                elif output_format == 'docx':
                    if os.path.exists(combined_output_path):
                        try:
                            os.remove(combined_output_path)
                        except Exception:
                            pass
                    if Document is None or Inches is None:
                        raise RuntimeError("python-docx is not installed. Install with: pip install python-docx")
                    tmp_path = combined_output_path + ".tmp"
                    self._export_regions_to_docx(
                        pdf_document, regions_to_export, tmp_path,
                        jpeg_quality=docx_jpeg_quality, dpi=docx_dpi
                    )
                    os.replace(tmp_path, combined_output_path)
                    output_files = [combined_output_path] + output_files
            # extra safety: free memory aggressively on some platforms
            try:
                import gc
                gc.collect()
            except Exception:
                pass
        
        return output_files
    
    def _is_double_page_spread(self, width: float, height: float, threshold: float = 1.5) -> bool:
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
        if width_px > height_px * threshold:
            return True
        
        # Check if height is significantly larger than width (portrait double-page)
        if height_px > width_px * threshold:
            return True
        
        return False
    
    def _split_page(self, 
                    page: fitz.Page, 
                    split_method: str = 'vertical',
                    overlap_pixels: int = 0) -> Tuple[fitz.Rect, fitz.Rect]:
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
            
            # Define rectangles for left and right halves
            left_rect = fitz.Rect(0, 0, split_point + overlap_points, page_height)
            right_rect = fitz.Rect(split_point - overlap_points, 0, page_width, page_height)
            
        elif split_method == 'horizontal':
            # Split horizontally (top/bottom)
            split_point = page_height / 2
            
            # Define rectangles for top and bottom halves
            left_rect = fitz.Rect(0, 0, page_width, split_point + overlap_points)
            right_rect = fitz.Rect(0, split_point - overlap_points, page_width, page_height)
            
        else:
            raise ValueError(f"Unsupported split_method: {split_method}")
        
        return left_rect, right_rect
    
    def _save_region_as_pdf(self, source_doc: fitz.Document, page_index: int, region: fitz.Rect | fitz.Pixmap, output_path: str):
        """
        Save a rectangular region of a source PDF page as a new single-page PDF.

        Preserves vector quality by copying the region's contents rather than rasterising.

        Args:
            source_doc: Open PyMuPDF document
            page_index: Index of the page to copy from
            region: fitz.Rect defining the region in page coordinates (or a Pixmap for fallback)
            output_path: Path to write the new PDF
        """
        if isinstance(region, fitz.Pixmap):
            # Fallback: create a simple PDF embedding the raster image
            new_doc = fitz.open()
            new_page = new_doc.new_page(width=region.width, height=region.height)
            new_page.insert_image(new_page.rect, pixmap=region)
            new_doc.save(output_path)
            new_doc.close()
            return

        # Create a new PDF and a page with region size
        region_rect: fitz.Rect = region
        width = region_rect.width
        height = region_rect.height

        new_doc = fitz.open()
        new_page = new_doc.new_page(width=width, height=height)

        # Define a matrix to shift the source content so that 'region' maps to (0,0,width,height)
        # Use show_pdf_page to copy vector content from the source page
        src_page = source_doc.load_page(page_index)
        new_page.show_pdf_page(
            fitz.Rect(0, 0, width, height),
            source_doc,
            page_index,
            clip=region_rect
        )

        new_doc.save(output_path)
        new_doc.close()

    def _append_region_to_doc(self, target_doc: fitz.Document, source_doc: fitz.Document, page_index: int, region_rect: fitz.Rect):
        """Append a clipped region from source_doc to target_doc as a new page."""
        width = region_rect.width
        height = region_rect.height
        new_page = target_doc.new_page(width=width, height=height)
        new_page.show_pdf_page(
            fitz.Rect(0, 0, width, height),
            source_doc,
            page_index,
            clip=region_rect
        )
        print(f"      Appended region from page {page_index + 1}: {width:.1f}x{height:.1f}")

    def _export_regions_to_docx(self, source_doc: fitz.Document, regions: List[Tuple[int, fitz.Rect]], output_path: str, jpeg_quality: int = 85, dpi: int = 200):
        """Export a list of (page_index, region_rect) as images into a DOCX file."""
        doc = Document()
        # Narrow margins to fit page images better
        section = doc.sections[0]
        section.left_margin, section.right_margin = Inches(0.5), Inches(0.5)
        section.top_margin, section.bottom_margin = Inches(0.5), Inches(0.5)

        scale = max(1.0, dpi / 72.0)

        for page_index, rect in regions:
            page = source_doc.load_page(page_index)
            pix = page.get_pixmap(matrix=fitz.Matrix(scale, scale), clip=rect, alpha=False)
            img_bytes = pix.tobytes("png")
            pil_img = Image.open(BytesIO(img_bytes)).convert("RGB")

            buffer = BytesIO()
            pil_img.save(buffer, format="JPEG", quality=jpeg_quality, optimize=True)
            buffer.seek(0)

            # Insert image scaled to page width
            doc.add_picture(buffer, width=section.page_width - section.left_margin - section.right_margin)
            # Page break after each
            doc.add_page_break()

        # Remove trailing page break by adding an empty paragraph at end (optional)
        doc.save(output_path)
    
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
