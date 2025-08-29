"""
Document Parser for Educational Materials
Handles PDF and DOCX files, extracts text and images for OCR processing
"""

import os
import fitz  # PyMuPDF
from docx import Document
from PIL import Image
import io
import logging
from typing import Dict, List, Tuple, Optional, Union
from pathlib import Path
import hashlib

logger = logging.getLogger(__name__)

class DocumentParser:
    """Parser for PDF and DOCX educational documents"""
    
    def __init__(self):
        """Initialize document parser"""
        self.supported_extensions = {'.pdf', '.docx'}
        logger.info("Document Parser initialized")
    
    def parse_document(self, file_path: str) -> Dict[str, any]:
        """
        Parse document and extract content
        
        Args:
            file_path: Path to document file
            
        Returns:
            Parsed document content
        """
        file_path = Path(file_path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"Document not found: {file_path}")
        
        if file_path.suffix.lower() not in self.supported_extensions:
            raise ValueError(f"Unsupported file type: {file_path.suffix}")
        
        # Generate document hash for identification
        doc_hash = self._generate_document_hash(file_path)
        
        if file_path.suffix.lower() == '.pdf':
            return self._parse_pdf(file_path, doc_hash)
        elif file_path.suffix.lower() == '.docx':
            return self._parse_docx(file_path, doc_hash)
    
    def _generate_document_hash(self, file_path: Path) -> str:
        """Generate SHA256 hash for document identification"""
        hash_sha256 = hashlib.sha256()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_sha256.update(chunk)
        return hash_sha256.hexdigest()
    
    def _parse_pdf(self, file_path: Path, doc_hash: str) -> Dict[str, any]:
        """
        Parse PDF document
        
        Args:
            file_path: Path to PDF file
            doc_hash: Document hash
            
        Returns:
            Parsed PDF content
        """
        try:
            doc = fitz.open(file_path)
            
            # Extract metadata
            metadata = doc.metadata
            page_count = len(doc)
            
            # Extract text from each page
            pages_text = []
            pages_images = []
            
            for page_num in range(page_count):
                page = doc.load_page(page_num)
                
                # Extract text
                text = page.get_text()
                pages_text.append({
                    'page_number': page_num + 1,
                    'text': text,
                    'text_length': len(text)
                })
                
                # Extract images
                image_list = page.get_images()
                page_images = []
                
                for img_index, img in enumerate(image_list):
                    try:
                        xref = img[0]
                        pix = fitz.Pixmap(doc, xref)
                        
                        if pix.n - pix.alpha < 4:  # GRAY or RGB
                            img_data = pix.tobytes("png")
                            img_pil = Image.open(io.BytesIO(img_data))
                            
                            page_images.append({
                                'image_index': img_index,
                                'image_data': img_data,
                                'format': 'png',
                                'size': img_pil.size,
                                'mode': img_pil.mode
                            })
                        
                        pix = None  # Free memory
                        
                    except Exception as e:
                        logger.warning(f"Failed to extract image {img_index} from page {page_num + 1}: {e}")
                
                pages_images.append({
                    'page_number': page_num + 1,
                    'images': page_images
                })
            
            doc.close()
            
            return {
                'document_type': 'pdf',
                'file_path': str(file_path),
                'document_hash': doc_hash,
                'metadata': metadata,
                'page_count': page_count,
                'pages_text': pages_text,
                'pages_images': pages_images,
                'total_text_length': sum(page['text_length'] for page in pages_text),
                'total_images': sum(len(page['images']) for page in pages_images)
            }
            
        except Exception as e:
            logger.error(f"Failed to parse PDF {file_path}: {e}")
            raise
    
    def _parse_docx(self, file_path: Path, doc_hash: str) -> Dict[str, any]:
        """
        Parse DOCX document
        
        Args:
            file_path: Path to DOCX file
            doc_hash: Document hash
            
        Returns:
            Parsed DOCX content
        """
        try:
            doc = Document(file_path)
            
            # Extract metadata
            metadata = {
                'title': doc.core_properties.title,
                'author': doc.core_properties.author,
                'subject': doc.core_properties.subject,
                'created': str(doc.core_properties.created),
                'modified': str(doc.core_properties.modified)
            }
            
            # Extract text from paragraphs
            paragraphs_text = []
            total_text_length = 0
            
            for para in doc.paragraphs:
                text = para.text.strip()
                if text:  # Only include non-empty paragraphs
                    paragraphs_text.append({
                        'text': text,
                        'text_length': len(text),
                        'style': para.style.name if para.style else 'Normal'
                    })
                    total_text_length += len(text)
            
            # Extract text from tables
            tables_text = []
            for table_index, table in enumerate(doc.tables):
                table_data = []
                for row_index, row in enumerate(table.rows):
                    row_data = []
                    for cell_index, cell in enumerate(row.cells):
                        cell_text = cell.text.strip()
                        if cell_text:
                            row_data.append({
                                'cell_text': cell_text,
                                'cell_index': cell_index
                            })
                    if row_data:
                        table_data.append({
                            'row_index': row_index,
                            'cells': row_data
                        })
                
                if table_data:
                    tables_text.append({
                        'table_index': table_index,
                        'table_data': table_data
                    })
            
            return {
                'document_type': 'docx',
                'file_path': str(file_path),
                'document_hash': doc_hash,
                'metadata': metadata,
                'paragraphs_count': len(paragraphs_text),
                'tables_count': len(tables_text),
                'paragraphs_text': paragraphs_text,
                'tables_text': tables_text,
                'total_text_length': total_text_length
            }
            
        except Exception as e:
            logger.error(f"Failed to parse DOCX {file_path}: {e}")
            raise
    
    def extract_text_only(self, file_path: str) -> str:
        """
        Extract only text content from document
        
        Args:
            file_path: Path to document file
            
        Returns:
            Extracted text content
        """
        parsed = self.parse_document(file_path)
        
        if parsed['document_type'] == 'pdf':
            # Combine all page text
            text_content = '\n\n'.join([
                f"Page {page['page_number']}:\n{page['text']}"
                for page in parsed['pages_text']
            ])
        else:  # docx
            # Combine paragraphs and table text
            text_parts = []
            
            # Add paragraphs
            for para in parsed['paragraphs_text']:
                text_parts.append(para['text'])
            
            # Add table text
            for table in parsed['tables_text']:
                table_text = []
                for row in table['table_data']:
                    row_text = ' | '.join([cell['cell_text'] for cell in row['cells']])
                    table_text.append(row_text)
                text_parts.append('\n'.join(table_text))
            
            text_content = '\n\n'.join(text_parts)
        
        return text_content
    
    def get_document_summary(self, file_path: str) -> Dict[str, any]:
        """
        Get document summary without full content
        
        Args:
            file_path: Path to document file
            
        Returns:
            Document summary
        """
        parsed = self.parse_document(file_path)
        
        summary = {
            'document_type': parsed['document_type'],
            'file_path': parsed['file_path'],
            'document_hash': parsed['document_hash'],
            'metadata': parsed['metadata']
        }
        
        if parsed['document_type'] == 'pdf':
            summary.update({
                'page_count': parsed['page_count'],
                'total_text_length': parsed['total_text_length'],
                'total_images': parsed['total_images']
            })
        else:  # docx
            summary.update({
                'paragraphs_count': parsed['paragraphs_count'],
                'tables_count': parsed['tables_count'],
                'total_text_length': parsed['total_text_length']
            })
        
        return summary
