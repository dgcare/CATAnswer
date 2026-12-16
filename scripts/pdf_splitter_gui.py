#!/usr/bin/env python3
"""
GUI for PDF Splitter - Split scanned double-page PDFs into individual pages.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Lazy import to handle environments missing PyMuPDF (fitz)
try:
    from document_processor.pdf_splitter import PDFSplitter  # noqa: F401
    _pdfsplitter_import_error = None
except Exception as _e:  # ImportError or other runtime import errors
    PDFSplitter = None  # type: ignore
    _pdfsplitter_import_error = _e


class PDFSplitterGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("PDF Splitter - Double Page to Single Pages")
        self.root.geometry("800x600")
        self.root.configure(bg='#f0f8ff')  # Light blue background
        
        # Initialize splitter if available; otherwise keep None and show guidance on use
        self.splitter = PDFSplitter() if PDFSplitter is not None else None
        self.input_file = None
        self.output_dir = None
        
        self.setup_ui()

        if self.splitter is None:
            self._show_missing_dependency_help()
    
    def setup_ui(self):
        # Main frame
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="PDF Splitter", 
                               font=('Arial', 16, 'bold'))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # File selection
        ttk.Label(main_frame, text="Input PDF:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.file_var = tk.StringVar()
        file_entry = ttk.Entry(main_frame, textvariable=self.file_var, width=50)
        file_entry.grid(row=1, column=1, sticky=(tk.W, tk.E), padx=(10, 5), pady=5)
        ttk.Button(main_frame, text="Browse", command=self.browse_file).grid(row=1, column=2, pady=5)
        
        # Output directory
        ttk.Label(main_frame, text="Output Directory:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.output_var = tk.StringVar()
        output_entry = ttk.Entry(main_frame, textvariable=self.output_var, width=50)
        output_entry.grid(row=2, column=1, sticky=(tk.W, tk.E), padx=(10, 5), pady=5)
        ttk.Button(main_frame, text="Browse", command=self.browse_output_dir).grid(row=2, column=2, pady=5)
        
        # Split method
        ttk.Label(main_frame, text="Split Method:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.method_var = tk.StringVar(value="vertical")
        method_combo = ttk.Combobox(main_frame, textvariable=self.method_var, 
                                   values=["vertical", "horizontal"], state="readonly")
        method_combo.grid(row=3, column=1, sticky=(tk.W, tk.E), padx=(10, 5), pady=5)
        
        # Overlap
        ttk.Label(main_frame, text="Overlap (pixels):").grid(row=4, column=0, sticky=tk.W, pady=5)
        self.overlap_var = tk.IntVar(value=0)
        overlap_spin = ttk.Spinbox(main_frame, from_=0, to=100, textvariable=self.overlap_var, width=10)
        overlap_spin.grid(row=4, column=1, sticky=tk.W, padx=(10, 5), pady=5)
        
        # Force split option
        self.force_split_var = tk.BooleanVar(value=False)
        force_chk = ttk.Checkbutton(main_frame, text="Force split every page", variable=self.force_split_var)
        force_chk.grid(row=4, column=2, sticky=tk.W, pady=5)

        # Output format
        ttk.Label(main_frame, text="Output format:").grid(row=5, column=0, sticky=tk.W, pady=5)
        self.format_var = tk.StringVar(value="pdf")
        format_combo = ttk.Combobox(main_frame, textvariable=self.format_var, values=["pdf", "docx"], state="readonly")
        format_combo.grid(row=5, column=1, sticky=(tk.W, tk.E), padx=(10, 5), pady=5)
        
        # Buttons frame
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=6, column=0, columnspan=3, pady=20)
        
        ttk.Button(button_frame, text="Analyze PDF", command=self.analyze_pdf).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Split PDF", command=self.split_pdf).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Clear", command=self.clear_all).pack(side=tk.LEFT, padx=5)
        
        # Results area
        ttk.Label(main_frame, text="Results:").grid(row=7, column=0, sticky=tk.W, pady=(20, 5))
        
        # Create a frame for the text area
        text_frame = ttk.Frame(main_frame)
        text_frame.grid(row=8, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        text_frame.columnconfigure(0, weight=1)
        text_frame.rowconfigure(0, weight=1)
        
        self.result_text = scrolledtext.ScrolledText(text_frame, height=15, width=80)
        self.result_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure main frame row weights
        main_frame.rowconfigure(8, weight=1)
    
    def browse_file(self):
        filename = filedialog.askopenfilename(
            title="Select PDF file",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")]
        )
        if filename:
            self.file_var.set(filename)
            self.input_file = filename
            # Auto-set output directory to same location as input file
            output_dir = os.path.join(os.path.dirname(filename), "split_pages")
            self.output_var.set(output_dir)
            self.output_dir = output_dir
    
    def browse_output_dir(self):
        directory = filedialog.askdirectory(title="Select output directory")
        if directory:
            self.output_var.set(directory)
            self.output_dir = directory
    
    def analyze_pdf(self):
        if not self._ensure_splitter():
            return
        if not self.input_file:
            messagebox.showerror("Error", "Please select an input PDF file first.")
            return
        
        try:
            self.log_message("🔍 Analyzing PDF structure...")
            analysis = self.splitter.analyze_pdf_structure(self.input_file)
            
            self.log_message(f"\n📊 Analysis Results:")
            self.log_message(f"Total pages: {analysis['total_pages']}")
            self.log_message(f"Double-page spreads: {analysis['double_page_count']}")
            self.log_message(f"Recommended action: {analysis['recommended_action']}")
            
            if analysis['recommended_action'] == 'split_needed':
                self.log_message(f"Estimated output pages: {analysis['estimated_output_pages']}")
            
            self.log_message("\n📄 Page-by-page analysis:")
            for page_info in analysis['pages_analysis']:
                status = "🖼️ DOUBLE-PAGE" if page_info['is_double_page'] else "📄 SINGLE-PAGE"
                self.log_message(f"  Page {page_info['page_number']}: {status} "
                               f"({page_info['width']:.1f}x{page_info['height']:.1f})")
            
        except Exception as e:
            self.log_message(f"❌ Error during analysis: {e}")
            messagebox.showerror("Error", f"Analysis failed: {e}")
    
    def split_pdf(self):
        if not self._ensure_splitter():
            return
        if not self.input_file:
            messagebox.showerror("Error", "Please select an input PDF file first.")
            return
        
        if not self.output_dir:
            messagebox.showerror("Error", "Please select an output directory.")
            return
        
        try:
            self.log_message("✂️ Splitting PDF...")
            output_files = self.splitter.split_double_page_pdf(
                self.input_file,
                self.output_dir,
                self.method_var.get(),
                self.overlap_var.get(),
                self.force_split_var.get(),
                combine_output=True,
                save_individual_files=False
                , output_format=self.format_var.get(), append_timestamp=True
            )
            
            self.log_message(f"\n✅ Successfully split PDF into {len(output_files)} file(s):")
            for file_path in output_files:
                self.log_message(f"  📄 {file_path}")
            
            messagebox.showinfo("Success", f"PDF split successfully!\nCreated {len(output_files)} file(s).")
            
        except Exception as e:
            self.log_message(f"❌ Error during splitting: {e}")
            messagebox.showerror("Error", f"Splitting failed: {e}")
    
    def clear_all(self):
        self.file_var.set("")
        self.output_var.set("")
        self.input_file = None
        self.output_dir = None
        self.result_text.delete(1.0, tk.END)
    
    def log_message(self, message):
        self.result_text.insert(tk.END, message + "\n")
        self.result_text.see(tk.END)
        self.root.update()

    def _ensure_splitter(self) -> bool:
        """Ensure the PDF splitter is available; otherwise show guidance."""
        if self.splitter is not None:
            return True
        self._show_missing_dependency_help()
        return False

    def _show_missing_dependency_help(self):
        """Display a clear message about installing required dependencies."""
        python_exec = sys.executable
        err_msg = str(_pdfsplitter_import_error) if _pdfsplitter_import_error else "PyMuPDF (fitz) not installed."
        guidance = (
            "PyMuPDF (fitz) is missing in the current environment.\n\n"
            f"Python: {python_exec}\n\n"
            "Install the dependencies and relaunch:\n"
            "  python -m pip install PyMuPDF Pillow numpy\n\n"
            "If using conda:\n"
            "  conda activate p311\n"
            "  python -m pip install PyMuPDF Pillow numpy\n"
        )
        self.log_message(f"❗ Dependency error: {err_msg}")
        self.log_message(guidance)
        try:
            messagebox.showwarning("Missing dependency", guidance)
        except Exception:
            # In case Tk is not fully initialized yet
            pass


def main():
    root = tk.Tk()
    app = PDFSplitterGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
