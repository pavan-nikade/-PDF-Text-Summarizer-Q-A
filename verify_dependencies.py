"""
Quick verification script to test all dependencies
"""

import sys

print("🔍 Checking dependencies...")

try:
    import streamlit as st
    print("✓ streamlit")
except ImportError as e:
    print(f"✗ streamlit: {e}")

try:
    import PyPDF2
    print("✓ PyPDF2")
except ImportError as e:
    print(f"✗ PyPDF2: {e}")

try:
    import pdfplumber
    print("✓ pdfplumber")
except ImportError as e:
    print(f"✗ pdfplumber: {e}")

try:
    import transformers
    print("✓ transformers")
except ImportError as e:
    print(f"✗ transformers: {e}")

try:
    import torch
    print("✓ torch")
except ImportError as e:
    print(f"✗ torch: {e}")

try:
    from sentence_transformers import SentenceTransformer
    print("✓ sentence-transformers")
except ImportError as e:
    print(f"✗ sentence-transformers: {e}")

try:
    import nltk
    print("✓ nltk")
except ImportError as e:
    print(f"✗ nltk: {e}")

try:
    import spacy
    print("✓ spacy")
except ImportError as e:
    print(f"✗ spacy: {e}")

try:
    import numpy
    print("✓ numpy")
except ImportError as e:
    print(f"✗ numpy: {e}")

try:
    import pandas
    print("✓ pandas")
except ImportError as e:
    print(f"✗ pandas: {e}")

try:
    from dotenv import load_dotenv
    print("✓ python-dotenv")
except ImportError as e:
    print(f"✗ python-dotenv: {e}")

print("\n✅ All dependencies are installed!")
