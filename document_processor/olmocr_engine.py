"""
OLMOCR Engine for Educational Document Processing
Integrates with AllenAI's OLMOCR for high-accuracy text extraction
"""

import os
import cv2
import numpy as np
from PIL import Image
import subprocess
import tempfile
import shutil
from pathlib import Path
from typing import List, Dict, Tuple, Optional, Union
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class OLMOCREngine:
    """OLMOCR engine with support for both local and web API usage"""
    
    def __init__(self, use_local: bool = True, local_workspace: str = "./olmocr_workspace"):
        """
        Initialize OLMOCR engine
        
        Args:
            use_local: Whether to use local OLMOCR installation (default: True)
            local_workspace: Workspace directory for local OLMOCR processing
        """
        self.use_local = use_local
        self.local_workspace = Path(local_workspace)
        
        # Create workspace directory
        self.local_workspace.mkdir(exist_ok=True)
        
        # Check if OLMOCR is available
        self._check_olmocr_installation()
        
        logger.info(f"OLMOCR Engine initialized (mode: {'local' if use_local else 'web'})")
    
    def _check_olmocr_installation(self) -> bool:
        """Check if OLMOCR is properly installed and has required GPU"""
        try:
            # Try to import olmocr module
            import olmocr
            logger.info("OLMOCR package detected")
            
            # Check if we have the required GPU
            try:
                import torch
                if torch.cuda.is_available():
                    gpu_memory = torch.cuda.get_device_properties(0).total_memory
                    gpu_memory_gb = gpu_memory / (1024**3)
                    if gpu_memory_gb >= 15:
                        logger.info(f"GPU detected with {gpu_memory_gb:.1f}GB memory - OLMOCR ready")
                        return True
                    else:
                        logger.warning(f"GPU detected but insufficient memory: {gpu_memory_gb:.1f}GB (requires 15GB+)")
                        return False
                else:
                    logger.warning("No CUDA GPU detected - OLMOCR requires GPU with 15GB+ VRAM")
                    return False
            except Exception as gpu_error:
                logger.warning(f"Could not check GPU requirements: {gpu_error}")
                return False
                
        except ImportError:
            logger.warning("OLMOCR package not found. Please install with: pip install olmocr")
            return False
        except Exception as e:
            logger.warning(f"Could not verify OLMOCR installation: {e}")
            return False
    
    def _image_to_base64(self, image: Union[np.ndarray, Image.Image]) -> str:
        """Convert image to base64 string for web API"""
        try:
            # Convert numpy array to PIL Image if needed
            if isinstance(image, np.ndarray):
                if len(image.shape) == 3:
                    image = Image.fromarray(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
                else:
                    image = Image.fromarray(image)
            
            # Convert to base64
            buffer = io.BytesIO()
            image.save(buffer, format='PNG')
            img_str = base64.b64encode(buffer.getvalue()).decode()
            return img_str
        except Exception as e:
            logger.error(f"Failed to convert image to base64: {e}")
            return ""
    
    def _process_local(self, image_path: str) -> Dict[str, any]:
        """Process image using local OLMOCR installation"""
        try:
            # Create temporary PDF from image for OLMOCR processing
            temp_pdf = self.local_workspace / "temp_input.pdf"
            
            # Convert image to PDF using PIL
            img = Image.open(image_path)
            img.save(str(temp_pdf), "PDF", resolution=300.0)
            
            # Run OLMOCR pipeline
            cmd = [
                "python", "-m", "olmocr.pipeline",
                str(self.local_workspace),
                "--pdfs", str(temp_pdf),
                "--markdown"  # Generate markdown output
            ]
            
            logger.info(f"Running OLMOCR command: {' '.join(cmd)}")
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300  # 5 minute timeout
            )
            
            if result.returncode == 0:
                # Look for output files (both .txt and .md)
                output_files = []
                for pattern in ['*.txt', '*.md']:
                    output_files.extend(self.local_workspace.glob(pattern))
                
                # Filter for files related to our input
                relevant_files = [f for f in output_files if 'temp_input' in f.name]
                
                if relevant_files:
                    # Prefer markdown files, then text files
                    output_file = None
                    for ext in ['.md', '.txt']:
                        for f in relevant_files:
                            if f.suffix == ext:
                                output_file = f
                                break
                        if output_file:
                            break
                    
                    if output_file:
                        with open(output_file, 'r', encoding='utf-8') as f:
                            extracted_text = f.read()
                        
                        # Clean up temporary files
                        temp_pdf.unlink(missing_ok=True)
                        output_file.unlink(missing_ok=True)
                        
                        return {
                            'text': extracted_text,
                            'confidence': 0.95,  # OLMOCR typically has high confidence
                            'method': 'local_olmocr',
                            'success': True
                        }
                
                logger.error("No output file generated by OLMOCR")
                return {'error': 'No output generated', 'success': False}
            else:
                logger.error(f"OLMOCR local processing failed: {result.stderr}")
                return {'error': result.stderr, 'success': False}
                
        except Exception as e:
            logger.error(f"Local OLMOCR processing failed: {e}")
            return {'error': str(e), 'success': False}
    
    def _process_web_api(self, image: Union[np.ndarray, Image.Image]) -> Dict[str, any]:
        """Process image using OLMOCR web interface (not available as API)"""
        # OLMOCR doesn't provide a public web API
        # Users need to use their web interface at https://olmocr.org
        return {
            'error': 'OLMOCR web API is not available. Please use local installation or visit https://olmocr.org for online processing.',
            'success': False,
            'method': 'web_api_unavailable'
        }
    
    def extract_text(self, image_input: Union[str, np.ndarray, Image.Image]) -> Dict[str, any]:
        """
        Extract text from image using OLMOCR
        
        Args:
            image_input: Image file path, numpy array, or PIL Image
            
        Returns:
            OCR results dictionary
        """
        try:
            # Handle different input types
            if isinstance(image_input, str):
                # File path
                if not Path(image_input).exists():
                    return {'error': f'File not found: {image_input}', 'success': False}
                
                return self._process_local(image_input)
            
            else:
                # Image array or PIL Image - save to temporary file for processing
                with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as tmp_file:
                    if isinstance(image_input, np.ndarray):
                        img = Image.fromarray(cv2.cvtColor(image_input, cv2.COLOR_BGR2RGB))
                    else:
                        img = image_input
                    img.save(tmp_file.name)
                    
                    result = self._process_local(tmp_file.name)
                    os.unlink(tmp_file.name)
                    return result
                    
        except Exception as e:
            logger.error(f"OLMOCR text extraction failed: {e}")
            return {'error': str(e), 'success': False}
    
    def process_image_file(self, image_path: str) -> Dict[str, any]:
        """
        Process image file and extract text
        
        Args:
            image_path: Path to image file
            
        Returns:
            OCR results
        """
        result = self.extract_text(image_path)
        result['image_path'] = image_path
        return result
    
    def process_image_array(self, image_input) -> Dict[str, any]:
        """
        Process image input (PIL Image, numpy array, or file path)
        
        Args:
            image_input: PIL Image, numpy array, or file path
            
        Returns:
            OCR results
        """
        result = self.extract_text(image_input)
        result['source'] = 'array'
        return result
    
    def get_supported_languages(self) -> List[str]:
        """Get list of supported languages"""
        return [
            'en', 'zh', 'zh-cn', 'zh-tw', 'ja', 'ko', 'ar', 'hi', 'th', 'vi',
            'fr', 'de', 'es', 'it', 'pt', 'ru', 'nl', 'sv', 'da', 'no', 'fi'
        ]
    
    def is_available(self) -> bool:
        """Check if OLMOCR is available for use"""
        return self._check_olmocr_installation()
