#!/usr/bin/env python3
"""
Minimalist Blue & White OCR GUI
Clean interface for testing OCR with files
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import threading
from pathlib import Path
import sys
import os

# Add the project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from document_processor.ocr_engine import OCREngine
from document_processor.olmocr_engine import OLMOCREngine
from document_processor.document_parser import DocumentParser
from document_processor.hybrid_pdf_processor import HybridPDFProcessor

class OCRGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("OCR Testing Tool")
        self.root.geometry("800x600")
        self.root.configure(bg='#f0f8ff')  # Light blue background
        
        # Configure style
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        # Custom colors
        self.colors = {
            'primary': '#1e90ff',      # Dodger blue
            'secondary': '#87ceeb',    # Sky blue
            'accent': '#4169e1',       # Royal blue
            'background': '#f0f8ff',   # Light blue
            'white': '#ffffff',        # Pure white
            'text': '#2f4f4f',        # Dark slate gray
            'border': '#b0c4de'       # Light steel blue
        }
        
        # Configure ttk styles
        self.style.configure('Primary.TButton', 
                           background=self.colors['primary'],
                           foreground='white',
                           borderwidth=0,
                           focuscolor='none')
        
        self.style.configure('Secondary.TButton',
                           background=self.colors['secondary'],
                           foreground=self.colors['text'],
                           borderwidth=0,
                           focuscolor='none')
        
        self.style.configure('Title.TLabel',
                           background=self.colors['background'],
                           foreground=self.colors['accent'],
                           font=('Arial', 16, 'bold'))
        
        self.style.configure('Header.TLabel',
                           background=self.colors['background'],
                           foreground=self.colors['text'],
                           font=('Arial', 12, 'bold'))
        
        self.setup_ui()
        
    def setup_ui(self):
        """Setup the user interface"""
        # Main container
        main_frame = tk.Frame(self.root, bg=self.colors['background'])
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Title
        title_label = ttk.Label(main_frame, 
                               text="OCR Testing Tool", 
                               style='Title.TLabel')
        title_label.pack(pady=(0, 20))
        
        # File selection section
        file_frame = tk.Frame(main_frame, bg=self.colors['background'])
        file_frame.pack(fill='x', pady=(0, 20))
        
        # File path display
        self.file_path_var = tk.StringVar()
        file_label = ttk.Label(file_frame, 
                              text="Selected File:", 
                              style='Header.TLabel')
        file_label.pack(anchor='w')
        
        path_frame = tk.Frame(file_frame, bg=self.colors['background'])
        path_frame.pack(fill='x', pady=(5, 0))
        
        self.path_entry = tk.Entry(path_frame, 
                                  textvariable=self.file_path_var,
                                  font=('Arial', 10),
                                  bg=self.colors['white'],
                                  fg=self.colors['text'],
                                  relief='solid',
                                  bd=1)
        self.path_entry.pack(side='left', fill='x', expand=True, padx=(0, 10))
        
        browse_btn = ttk.Button(path_frame, 
                               text="Browse", 
                               style='Primary.TButton',
                               command=self.browse_file)
        browse_btn.pack(side='right')
        
        # OCR Engine selection
        engine_frame = tk.Frame(main_frame, bg=self.colors['background'])
        engine_frame.pack(fill='x', pady=(0, 20))
        
        engine_label = ttk.Label(engine_frame, 
                                text="OCR Engine:", 
                                style='Header.TLabel')
        engine_label.pack(anchor='w')
        
        # Engine selection radio buttons
        self.engine_var = tk.StringVar(value="standard")
        
        engine_options_frame = tk.Frame(engine_frame, bg=self.colors['background'])
        engine_options_frame.pack(fill='x', pady=(5, 0))
        
        standard_radio = tk.Radiobutton(engine_options_frame, 
                                       text="Standard OCR (Tesseract + EasyOCR)", 
                                       variable=self.engine_var, 
                                       value="standard",
                                       bg=self.colors['background'],
                                       fg=self.colors['text'],
                                       font=('Arial', 10))
        standard_radio.pack(anchor='w')
        
        olmocr_radio = tk.Radiobutton(engine_options_frame, 
                                     text="OLMOCR (AI-powered, requires local installation)", 
                                     variable=self.engine_var, 
                                     value="olmocr",
                                     bg=self.colors['background'],
                                     fg=self.colors['text'],
                                     font=('Arial', 10))
        olmocr_radio.pack(anchor='w')
        
        hybrid_radio = tk.Radiobutton(engine_options_frame, 
                                     text="Hybrid (OLMOCR + Standard OCR)", 
                                     variable=self.engine_var, 
                                     value="hybrid",
                                     bg=self.colors['background'],
                                     fg=self.colors['text'],
                                     font=('Arial', 10))
        hybrid_radio.pack(anchor='w')
        
        # Process button
        process_frame = tk.Frame(main_frame, bg=self.colors['background'])
        process_frame.pack(fill='x', pady=(0, 20))
        
        self.process_btn = ttk.Button(process_frame, 
                                     text="Process File", 
                                     style='Primary.TButton',
                                     command=self.process_file)
        self.process_btn.pack()
        
        # Progress bar
        self.progress_var = tk.StringVar(value="Ready")
        progress_label = ttk.Label(process_frame, 
                                  textvariable=self.progress_var,
                                  style='Header.TLabel')
        progress_label.pack(pady=(10, 0))
        
        # Results section
        results_frame = tk.Frame(main_frame, bg=self.colors['background'])
        results_frame.pack(fill='both', expand=True)
        
        results_label = ttk.Label(results_frame, 
                                 text="Results", 
                                 style='Header.TLabel')
        results_label.pack(anchor='w', pady=(0, 10))
        
        # Results text area
        self.results_text = scrolledtext.ScrolledText(
            results_frame,
            wrap=tk.WORD,
            font=('Consolas', 10),
            bg=self.colors['white'],
            fg=self.colors['text'],
            relief='solid',
            bd=1,
            height=15
        )
        self.results_text.pack(fill='both', expand=True)
        
        # Status bar
        status_frame = tk.Frame(main_frame, bg=self.colors['border'])
        status_frame.pack(fill='x', pady=(20, 0))
        
        self.status_var = tk.StringVar(value="Ready to process files")
        status_label = tk.Label(status_frame, 
                               textvariable=self.status_var,
                               bg=self.colors['border'],
                               fg=self.colors['text'],
                               font=('Arial', 9))
        status_label.pack(side='left', padx=10, pady=5)
        
    def browse_file(self):
        """Browse for a file to process"""
        file_types = [
            ('All Supported Files', '*.png *.jpg *.jpeg *.bmp *.tiff *.gif *.pdf *.docx'),
            ('Image Files', '*.png *.jpg *.jpeg *.bmp *.tiff *.gif'),
            ('Document Files', '*.pdf *.docx'),
            ('All Files', '*.*')
        ]
        
        filename = filedialog.askopenfilename(
            title="Select File for OCR Testing",
            filetypes=file_types
        )
        
        if filename:
            self.file_path_var.set(filename)
            self.status_var.set(f"File selected: {Path(filename).name}")
    
    def process_file(self):
        """Process the selected file"""
        file_path = self.file_path_var.get()
        
        if not file_path:
            messagebox.showwarning("No File Selected", "Please select a file first.")
            return
        
        if not Path(file_path).exists():
            messagebox.showerror("File Not Found", "The selected file does not exist.")
            return
        
        # Disable process button during processing
        self.process_btn.config(state='disabled')
        self.progress_var.set("Processing...")
        self.status_var.set("Processing file...")
        
        # Clear previous results
        self.results_text.delete(1.0, tk.END)
        
        # Process in separate thread to avoid freezing GUI
        thread = threading.Thread(target=self._process_file_thread, args=(file_path,))
        thread.daemon = True
        thread.start()
    
    def _process_file_thread(self, file_path):
        """Process file in separate thread"""
        try:
            file_path = Path(file_path)
            
            # Determine file type
            if file_path.suffix.lower() in ['.png', '.jpg', '.jpeg', '.bmp', '.tiff', '.gif']:
                self._process_image(file_path)
            elif file_path.suffix.lower() in ['.pdf', '.docx']:
                self._process_document(file_path)
            else:
                self._show_error(f"Unsupported file type: {file_path.suffix}")
                
        except Exception as e:
            self._show_error(f"Error processing file: {str(e)}")
        finally:
            # Re-enable process button
            self.root.after(0, self._enable_process_button)
    
    def _process_image(self, file_path):
        """Process image file with selected OCR engine"""
        try:
            engine_type = self.engine_var.get()
            results = None
            
            if engine_type == "standard":
                # Use standard OCR engine
                ocr_engine = OCREngine()
                results = ocr_engine.process_image_file(str(file_path))
                
            elif engine_type == "olmocr":
                # Use OLMOCR engine (requires local installation)
                olmocr_engine = OLMOCREngine(use_local=True)
                if not olmocr_engine.is_available():
                    self._show_error("OLMOCR is not available. Please install OLMOCR locally or use the web interface at https://olmocr.org")
                    return
                results = olmocr_engine.process_image_file(str(file_path))
                
            elif engine_type == "hybrid":
                # Use hybrid processor with OLMOCR
                processor = HybridPDFProcessor(use_olmocr=True, olmocr_local=True)
                # For single images, we'll use OLMOCR directly
                olmocr_engine = OLMOCREngine(use_local=True)
                if olmocr_engine.is_available():
                    results = olmocr_engine.process_image_file(str(file_path))
                else:
                    # Fallback to standard OCR
                    ocr_engine = OCREngine()
                    results = ocr_engine.process_image_file(str(file_path))
            
            if not results or 'error' in results:
                error_msg = results.get('error', 'Unknown error') if results else 'No results returned'
                self._show_error(f"OCR Error: {error_msg}")
                return
            
            # Format results for display
            output = f"🔍 OCR Results for: {file_path.name}\n"
            output += "=" * 60 + "\n\n"
            output += f"🔧 Engine Used: {engine_type.upper()}\n"
            output += f"📊 Confidence Score: {results.get('confidence', 'N/A'):.2f}\n\n"
            
            output += "📝 EXTRACTED TEXT:\n"
            output += "-" * 40 + "\n"
            
            if engine_type == "olmocr" or engine_type == "hybrid":
                # OLMOCR results
                output += results.get('text', 'No text extracted') + "\n\n"
                if results.get('method'):
                    output += f"🔧 Method: {results['method']}\n\n"
            else:
                # Standard OCR results
                output += results.get('combined_text', 'No text extracted') + "\n\n"
                
                if results.get('tesseract_text'):
                    output += "🔤 Tesseract Results:\n"
                    output += "-" * 20 + "\n"
                    output += results['tesseract_text'] + "\n\n"
                
                if results.get('easyocr_text'):
                    output += "🤖 EasyOCR Results:\n"
                    output += "-" * 20 + "\n"
                    output += results['easyocr_text'] + "\n\n"
            
            # Save results to file
            output_file = f"ocr_results_{file_path.stem}_{engine_type}.txt"
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(output)
            
            # Update GUI
            self.root.after(0, lambda: self._show_results(output, output_file))
            
        except Exception as e:
            self._show_error(f"Error processing image: {str(e)}")
    
    def _process_document(self, file_path):
        """Process document file with selected OCR engine"""
        try:
            engine_type = self.engine_var.get()
            
            if file_path.suffix.lower() == '.pdf' and engine_type in ['olmocr', 'hybrid']:
                # Use hybrid processor for PDFs with OLMOCR
                processor = HybridPDFProcessor(use_olmocr=True, olmocr_local=True)
                
                # Create output directory
                output_dir = file_path.parent / f"{file_path.stem}_olmocr_output"
                output_dir.mkdir(exist_ok=True)
                
                # Process the PDF
                results = processor.process_hybrid_pdf(str(file_path), str(output_dir))
                
                # Format results for display
                output = f"📄 PDF Analysis with OLMOCR: {file_path.name}\n"
                output += "=" * 60 + "\n\n"
                output += f"🔧 Engine Used: {engine_type.upper()}\n"
                output += f"📖 Total Pages: {results['page_count']}\n"
                output += f"📝 Text Pages: {results['text_pages']}\n"
                output += f"🖼️  Image Pages: {results['image_pages']}\n"
                output += f"📊 Average Confidence: {results['average_confidence']:.2f}\n"
                output += f"📁 Output Directory: {results['output_directory']}\n\n"
                
                output += "📝 EXTRACTED TEXT CONTENT:\n"
                output += "-" * 40 + "\n"
                output += results['total_text'] + "\n\n"
                
                # Add page-by-page details
                output += "📋 PAGE-BY-PAGE ANALYSIS:\n"
                output += "-" * 40 + "\n"
                for page in results['pages']:
                    page_type = "📝" if page['page_type'] == 'text' else "🖼️"
                    output += f"{page_type} Page {page['page_number']}: {page['page_type']} "
                    output += f"(confidence: {page['confidence']:.2f})\n"
                
            else:
                # Use standard document parser
                parser = DocumentParser()
                
                # Get document summary
                summary = parser.get_document_summary(str(file_path))
                
                # Extract text content
                text_content = parser.extract_text_only(str(file_path))
                
                # Format results for display
                output = f"📄 Document Analysis for: {file_path.name}\n"
                output += "=" * 60 + "\n\n"
                output += f"🔧 Engine Used: {engine_type.upper()}\n"
                output += f"📊 Document Type: {summary['document_type']}\n"
                output += f"🔐 Document Hash: {summary['document_hash'][:16]}...\n\n"
                
                if summary['document_type'] == 'pdf':
                    output += f"📖 Pages: {summary['page_count']}\n"
                    output += f"📝 Total Text Length: {summary['total_text_length']:,} characters\n"
                    output += f"🖼️  Total Images: {summary['total_images']}\n\n"
                else:  # docx
                    output += f"📝 Paragraphs: {summary['paragraphs_count']}\n"
                    output += f"📊 Tables: {summary['tables_count']}\n"
                    output += f"📝 Total Text Length: {summary['total_text_length']:,} characters\n\n"
                
                output += "📝 EXTRACTED TEXT CONTENT:\n"
                output += "-" * 40 + "\n"
                output += text_content + "\n"
            
            # Save results to file
            output_file = f"document_results_{file_path.stem}_{engine_type}.txt"
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(output)
            
            # Update GUI
            self.root.after(0, lambda: self._show_results(output, output_file))
            
        except Exception as e:
            self._show_error(f"Error processing document: {str(e)}")
    
    def _show_results(self, results, output_file):
        """Show results in GUI"""
        self.results_text.delete(1.0, tk.END)
        self.results_text.insert(1.0, results)
        
        self.progress_var.set("Completed!")
        self.status_var.set(f"Results saved to: {output_file}")
        
        # Scroll to top
        self.results_text.see(1.0)
    
    def _show_error(self, error_message):
        """Show error message"""
        self.root.after(0, lambda: messagebox.showerror("Error", error_message))
        self.root.after(0, lambda: self.progress_var.set("Error occurred"))
        self.root.after(0, lambda: self.status_var.set("Processing failed"))
    
    def _enable_process_button(self):
        """Re-enable the process button"""
        self.process_btn.config(state='normal')

def main():
    """Main function"""
    root = tk.Tk()
    app = OCRGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
