# Educational Document Analysis System

A comprehensive AI-powered system for processing educational materials and generating syllabus-aligned answers.

## Overview

This system processes 1TB+ of educational documents (textbooks, workbooks, test papers, study materials) from Hong Kong publishers to create an AI teacher that generates answers aligned with specific syllabi and publisher styles.

## Features

- **Batch Document Processing**: Handles 1TB+ of PDF/DOCX documents
- **Multi-language OCR**: Supports Traditional Chinese, Simplified Chinese, and handwriting recognition
- **PDF Splitting**: Splits scanned double-page PDFs into individual left/right pages
- **Layout Preservation**: Maintains original document layout with OCR text overlay
- **AI Learning**: Learns publisher-specific answer patterns and teaching styles
- **Web Interface**: Modern web application with mobile photo upload capability
- **Local LLM Integration**: Uses Ollama/DeepSeek for cost-effective AI processing
- **Multi-publisher Support**: Handles multiple Hong Kong publishers and editions

## Architecture

```
├── document_processor/     # OCR and document processing pipeline
├── ai_training/           # AI model training and fine-tuning
├── web_app/              # Web interface and API
├── mobile_api/           # Mobile photo upload and processing
├── database/             # Document and answer database
└── deployment/           # Deployment configurations
```

## Technology Stack

- **Backend**: Python (FastAPI)
- **Frontend**: React/Next.js
- **OCR**: Tesseract (free, supports Chinese + handwriting)
- **AI**: Ollama/DeepSeek/GLM4.5 (local LLM)
- **Database**: PostgreSQL + Vector database
- **Deployment**: Docker + Kubernetes

## Getting Started

1. Install dependencies: `pip install -r requirements.txt`
2. Set up OCR: `brew install tesseract tesseract-lang` (macOS)
3. Start local LLM: `ollama run deepseek-coder`
4. Run the application: `python main.py`

## PDF Splitting

### Command Line Usage
```bash
# Analyze PDF structure
python document_processor/pdf_splitter.py --analyze input.pdf

# Split double-page PDFs
python document_processor/pdf_splitter.py input.pdf -o output_dir -m vertical

# With overlap
python document_processor/pdf_splitter.py input.pdf -o output_dir -m vertical --overlap 10
```

### GUI Usage
```bash
# Launch the PDF splitter GUI
python scripts/launch_pdf_splitter.py
```

### Features
- **Automatic Detection**: Automatically detects double-page spreads
- **Flexible Splitting**: Vertical (left/right) or horizontal (top/bottom) splitting
- **Overlap Control**: Configurable overlap between split pages
- **Batch Processing**: Process entire PDFs with one command
- **Analysis Mode**: Preview what will be split before processing

## License

MIT License
