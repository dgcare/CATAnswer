#!/usr/bin/env python3
"""
Launcher for PDF Splitter GUI
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts.pdf_splitter_gui import main

if __name__ == "__main__":
    main()
