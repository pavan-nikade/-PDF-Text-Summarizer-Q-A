"""
Configuration and constants for the PDF summarizer application.
Includes error handling strategies and application settings.
"""

import logging
from typing import Dict

# ========== Logging Configuration ==========
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


# ========== Application Constants ==========
class Config:
    """Application configuration."""
    
    # File size limits
    MAX_FILE_SIZE_MB = 10
    MAX_FILE_SIZE_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024
    
    # Text processing
    MAX_CHUNK_SIZE = 512
    CHUNK_OVERLAP = 50
    MAX_INPUT_TOKENS = 1024
    
    # PDF Processing
    PDF_EXTRACTION_TIMEOUT = 30  # seconds
    MIN_WORD_COUNT = 10
    MAX_WORD_COUNT = 50000
    
    # Summarization
    MIN_SUMMARY_LENGTH = 30
    MAX_SUMMARY_LENGTH = 500
    DEFAULT_SUMMARY_MODEL = 'facebook/bart-large-cnn'
    SUMMARIZATION_TIMEOUT = 60  # seconds
    
    # Q&A
    MIN_CONFIDENCE_THRESHOLD = 0.1
    QA_TOP_K_CHUNKS = 3
    DEFAULT_QA_MODEL = 'deepset/roberta-base-squad2'
    QA_TIMEOUT = 30  # seconds
    
    # Cache
    ENABLE_CACHING = True
    CACHE_TIMEOUT = 3600  # 1 hour in seconds
    
    # UI
    MAX_PREVIEW_LENGTH = 500
    MAX_QUESTION_LENGTH = 500
    MIN_QUESTION_LENGTH = 3


# ========== Error Messages ==========
class ErrorMessages:
    """Standardized error messages."""
    
    PDF_ERRORS = {
        'empty_file': "Uploaded file is empty. Please choose a valid PDF.",
        'invalid_format': "The uploaded file is not a valid PDF format.",
        'file_too_large': f"File size exceeds {Config.MAX_FILE_SIZE_MB}MB limit.",
        'extraction_failed': "Failed to extract text from PDF. The file may be corrupted or protected.",
        'no_text_found': "No text content found in PDF. The document may be image-based.",
        'timeout': "PDF processing took too long. Please try a smaller file.",
    }
    
    SUMMARIZATION_ERRORS = {
        'empty_text': "Cannot summarize empty text.",
        'text_too_short': "Text is too short for meaningful summarization.",
        'model_loading_failed': "Failed to load summarization model.",
        'generation_failed': "Summary generation failed.",
        'timeout': "Summarization took too long. Please try again.",
        'no_gpu': "GPU not available. Processing may be slower.",
    }
    
    QA_ERRORS = {
        'document_not_prepared': "Document not prepared for Q&A. Please ensure a document is loaded.",
        'empty_question': "Please enter a question.",
        'question_too_short': "Question is too short.",
        'question_too_long': f"Question exceeds {Config.MAX_QUESTION_LENGTH} characters.",
        'model_loading_failed': "Failed to load Q&A model.",
        'answer_generation_failed': "Failed to generate answer.",
        'timeout': "Answer generation took too long.",
        'no_answer_found': "Could not find a confident answer in the document.",
    }
    
    GENERAL_ERRORS = {
        'unknown': "An unexpected error occurred. Please try again.",
        'server_error': "Server error. Please refresh and try again.",
        'session_error': "Session error. Please refresh the page.",
    }


# ========== Success Messages ==========
class SuccessMessages:
    """Standardized success messages."""
    
    PDF_LOADED = "✅ PDF loaded successfully!"
    TEXT_EXTRACTED = "✅ Text extracted from PDF"
    SUMMARY_GENERATED = "✅ Summary generated successfully!"
    ANSWER_FOUND = "✅ Answer generated successfully!"
    FILE_DOWNLOADED = "✅ File ready for download"
    CACHE_HIT = "✅ Using cached results"


# ========== Warning Messages ==========
class WarningMessages:
    """Standardized warning messages."""
    
    LARGE_FILE = "⚠️ Large file detected. Processing may take longer."
    SLOW_PERFORMANCE = "⚠️ System performance may be slow on large documents."
    LOW_CONFIDENCE = "⚠️ Answer confidence is low. Result may not be accurate."
    PARTIAL_PROCESSING = "⚠️ Some content could not be processed."
    GPU_NOT_AVAILABLE = "⚠️ GPU not available. Using CPU (slower)."


# ========== Info Messages ==========
class InfoMessages:
    """Informational messages."""
    
    FEATURES = """
    **Features:**
    - Upload and analyze PDF documents
    - Generate AI-powered summaries
    - Ask questions about document content
    - Download summaries and Q&A history
    """
    
    INSTRUCTIONS = """
    **How to use:**
    1. Upload a PDF file (up to 10MB)
    2. View extracted text and statistics
    3. Generate summaries in different lengths
    4. Ask questions about your document
    5. Download results
    """
    
    TIPS = """
    **Tips for best results:**
    - Use clear, specific questions
    - Start with medium-length summaries
    - Check document statistics before processing
    - Large documents may take longer
    - Try different models if results are unsatisfactory
    """


# ========== Model Registry ==========
class ModelRegistry:
    """Registry of available models and their configurations."""
    
    SUMMARIZATION_MODELS = {
        'facebook/bart-large-cnn': {
            'name': 'BART (Large CNN)',
            'description': 'Excellent for abstractive summarization',
            'speed': 'Medium',
            'quality': 'High',
            'memory_mb': 1600,
            'recommended': True
        },
        't5-base': {
            'name': 'T5 (Base)',
            'description': 'Good balance of speed and quality',
            'speed': 'Medium',
            'quality': 'High',
            'memory_mb': 900,
            'recommended': True
        },
        't5-small': {
            'name': 'T5 (Small)',
            'description': 'Fast, suitable for quick summaries',
            'speed': 'Fast',
            'quality': 'Medium',
            'memory_mb': 500,
            'recommended': False
        },
        'google/flan-t5-base': {
            'name': 'FLAN-T5 (Base)',
            'description': 'Versatile, instruction-following model',
            'speed': 'Medium',
            'quality': 'High',
            'memory_mb': 1000,
            'recommended': False
        }
    }
    
    QA_MODELS = {
        'deepset/roberta-base-squad2': {
            'name': 'RoBERTa (Base SQuAD2)',
            'description': 'Higher accuracy, suitable for complex questions',
            'speed': 'Medium',
            'accuracy': 'High',
            'memory_mb': 600,
            'recommended': True
        },
        'distilbert-base-cased-distilled-squad': {
            'name': 'DistilBERT (SQuAD)',
            'description': 'Fast and efficient',
            'speed': 'Fast',
            'accuracy': 'Medium',
            'memory_mb': 300,
            'recommended': True
        },
        'google/flan-t5-base': {
            'name': 'FLAN-T5 (Base)',
            'description': 'Versatile, instruction-following model',
            'speed': 'Medium',
            'accuracy': 'High',
            'memory_mb': 1000,
            'recommended': False
        }
    }


# ========== Retry Configuration ==========
class RetryConfig:
    """Retry configuration for API calls and model loading."""
    
    MAX_RETRIES = 3
    RETRY_DELAY = 1  # seconds
    BACKOFF_FACTOR = 2
    TIMEOUT = 30  # seconds
    
    RETRYABLE_ERRORS = [
        TimeoutError,
        ConnectionError,
        RuntimeError,  # For CUDA out of memory
    ]


# ========== Performance Thresholds ==========
class PerformanceThresholds:
    """Thresholds for performance monitoring."""
    
    SLOW_PDF_PROCESSING = 10  # seconds
    SLOW_SUMMARIZATION = 30  # seconds
    SLOW_QA = 20  # seconds
    
    ACCEPTABLE_CONFIDENCE = 0.5
    HIGH_CONFIDENCE = 0.8
    LOW_CONFIDENCE = 0.3
