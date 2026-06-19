# PT-LT100 Multimodal RAG System

## Overview

This project implements a Multimodal Retrieval-Augmented Generation (RAG) system for the Pharma Test PT-LT100 Leak Testing Instrument operating manual.

Unlike traditional text-only RAG systems, this solution processes image-heavy technical documentation containing screenshots, diagrams, equipment photographs, and specification tables. The system retrieves relevant procedural information and returns step-by-step answers grounded in the source manual.

## Problem Statement

Users frequently ask procedural questions such as:

* How do I calibrate the vacuum setting?
* How do I configure timer parameters?
* How do I start a leak testing procedure?

Standard text-based retrieval systems often fail because critical information exists inside screenshots and diagrams rather than extracted text.

This project addresses that challenge by combining:

* PDF page extraction
* Vision-based page understanding
* Semantic retrieval
* Grounded procedural answer generation

## System Architecture

```text
PT-LT100 Manual PDF
        │
        ▼
Page Extraction
        │
        ▼
Page Images (PNG)
        │
        ▼
Gemini Vision Analysis
        │
        ▼
Structured Metadata
(title, description, steps,
figures, keywords)
        │
        ▼
Vector Index
        │
        ▼
User Question
        │
        ▼
Semantic Retrieval
        │
        ▼
Illustrated Step-by-Step Answer
```

## Project Structure

```text
pt_lt100_rag/
├── README.md
├── requirements.txt
├── .env
├── ingest.py
├── extract.py
├── index.py
├── query.py
├── evaluate.py
├── main.py
└── data/
    ├── manual.pdf
    ├── pages/
    └── index.json
```

## Approach

### 1. PDF Processing

The PT-LT100 operating manual is downloaded and converted into page images.

### 2. Vision-Based Extraction

Each page image is analyzed using Google Gemini Vision.

The system extracts:

* Section title
* Page description
* Procedure steps
* Figure descriptions
* Keywords

### 3. Index Construction

The extracted metadata is stored in a structured format and indexed for retrieval.

### 4. Retrieval

When a user asks a question, the system:

1. Searches the indexed manual content
2. Retrieves relevant pages
3. Identifies procedural steps
4. Returns a grounded response

### 5. Answer Generation

The final answer includes:

* Ordered procedural steps
* Associated screenshots/figures
* Source page references

## Installation

### Create Virtual Environment

```bash
python -m venv env
```

### Activate Environment

Windows:

```bash
env\Scripts\activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

## Configuration

Create a `.env` file:

```env
GOOGLE_API_KEY=your_google_api_key
```

## Usage

### Extract Manual Pages

```bash
python ingest.py
```

### Analyze Pages

```bash
python extract.py
```

### Build Retrieval Index

```bash
python index.py
```

### Ask Questions

```bash
python main.py --ask "How do I calibrate the vacuum setting?"
```

## Example Query

Input:

```text
How do I calibrate the vacuum setting?
```

Output:

```text
Step 1:
Open the calibration menu.

Step 2:
Select vacuum calibration.

Step 3:
Adjust the vacuum parameter.

Step 4:
Save the configuration.

Source:
Page references and associated screenshots.
```

## Key Features

* Multimodal document understanding
* Vision-based extraction
* Procedural question answering
* Figure-aware retrieval
* Grounded responses with citations
* Technical manual support

## Limitations

* Dependent on image quality
* Large manuals may require longer processing time
* Retrieval quality depends on extracted metadata

## Future Improvements

* Figure-level indexing
* OCR enhancement pipeline
* Hybrid text + vision retrieval
* Interactive web interface
* Automatic screenshot-to-step alignment

## Technologies Used

* Python
* Google Gemini Vision
* FAISS
* NumPy
* Pillow
* Python Dotenv

## Dataset

Pharma Test PT-LT100 Leak Testing Instrument Operating Manual

Used exclusively for educational and evaluation purposes.
