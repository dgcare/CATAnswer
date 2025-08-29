#!/usr/bin/env python3
"""
OCR GUI Launcher
Simple script to launch the minimalist OCR testing interface
"""

import subprocess
import sys
import os
from pathlib import Path

def main():
    """Launch the OCR GUI"""
    print("🚀 Launching OCR Testing GUI...")
    
    # Check if tkinter is available
    try:
        import tkinter
        print("✅ Tkinter is available")
    except ImportError:
        print("❌ Tkinter is not available")
        print("Please install tkinter or use the command-line version:")
        print("  python test_ocr_file.py <filename>")
        return
    
    # Launch the GUI
    try:
        from ocr_gui import main as gui_main
        print("✅ Starting GUI...")
        gui_main()
    except Exception as e:
        print(f"❌ Error launching GUI: {e}")
        print("Falling back to command-line version...")
        
        # Show usage
        print("\n📋 Command-line usage:")
        print("  python test_ocr_file.py <filename>")
        print("\n📁 Example files to test:")
        print("  python test_ocr_file.py test_images/traditional_chinese_test.png")

if __name__ == "__main__":
    main()
