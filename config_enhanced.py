"""
Enhanced configuration module with environment variable support.
Loads settings from .env file or environment variables.
"""

import os
import logging
from pathlib import Path
from typing import Dict, Optional
from dotenv import load_dotenv


# Load environment variables from .env file
ENV_FILE = Path(__file__).parent / '.env'
if ENV_FILE.exists():
    load_dotenv(ENV_FILE)
else:
    # Try to load from example
    ENV_EXAMPLE = Path(__file__).parent / '.env.example'
    if ENV_EXAMPLE.exists():
        load_dotenv(ENV_EXAMPLE)


# ========== Logging Configuration ==========
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
LOG_FILE = os.getenv('LOG_FILE', '')

# Create logs directory if it doesn't exist and LOG_FILE is specified
if LOG_FILE:
    log_dir = os.path.dirname(LOG_FILE)
    if log_dir:
        os.makedirs(log_dir, exist_ok=True)

# Configure logging handlers
handlers = [logging.StreamHandler()]
if LOG_FILE:
    handlers.append(logging.FileHandler(LOG_FILE))

logging.basicConfig(
    level=getattr(logging, LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=handlers
)

logger = logging.getLogger(__name__)


# ========== Configuration Class with Environment Support ==========
class EnvConfig:
    """Configuration with environment variable support."""
    
    # ===== File Settings =====
    MAX_FILE_SIZE_MB: int = int(os.getenv('MAX_FILE_SIZE_MB', '10'))
    MAX_FILE_SIZE_BYTES: int = MAX_FILE_SIZE_MB * 1024 * 1024
    SUPPORTED_EXTENSIONS: list = os.getenv('SUPPORTED_EXTENSIONS', 'pdf').split(',')
    
    # ===== Text Processing =====
    MAX_CHUNK_SIZE: int = int(os.getenv('MAX_CHUNK_SIZE', '512'))
    CHUNK_OVERLAP: int = int(os.getenv('CHUNK_OVERLAP', '50'))
    MAX_INPUT_TOKENS: int = int(os.getenv('MAX_INPUT_TOKENS', '1024'))
    
    # ===== PDF Processing =====
    PDF_EXTRACTION_TIMEOUT: int = int(os.getenv('PDF_EXTRACTION_TIMEOUT', '30'))
    MIN_WORD_COUNT: int = int(os.getenv('MIN_WORD_COUNT', '10'))
    MAX_WORD_COUNT: int = int(os.getenv('MAX_WORD_COUNT', '50000'))
    
    # ===== Model Settings =====
    SUMMARIZATION_MODEL: str = os.getenv('SUMMARIZATION_MODEL', 'facebook/bart-large-cnn')
    QA_MODEL: str = os.getenv('QA_MODEL', 'deepset/roberta-base-squad2')
    EMBEDDING_MODEL: str = os.getenv('EMBEDDING_MODEL', 'sentence-transformers/all-MiniLM-L6-v2')
    
    # ===== Summarization Settings =====
    MIN_SUMMARY_LENGTH: int = int(os.getenv('MIN_SUMMARY_LENGTH', '30'))
    MAX_SUMMARY_LENGTH: int = int(os.getenv('MAX_SUMMARY_LENGTH', '500'))
    SUMMARIZATION_TIMEOUT: int = int(os.getenv('SUMMARIZATION_TIMEOUT', '60'))
    
    # ===== Q&A Settings =====
    MIN_CONFIDENCE_THRESHOLD: float = float(os.getenv('MIN_CONFIDENCE_THRESHOLD', '0.1'))
    QA_TOP_K_CHUNKS: int = int(os.getenv('QA_TOP_K_CHUNKS', '3'))
    QA_TIMEOUT: int = int(os.getenv('QA_TIMEOUT', '30'))
    
    # ===== Caching Settings =====
    ENABLE_CACHING: bool = os.getenv('ENABLE_CACHING', 'true').lower() == 'true'
    CACHE_TIMEOUT: int = int(os.getenv('CACHE_TIMEOUT', '3600'))
    
    # ===== Performance Settings =====
    USE_GPU: bool = os.getenv('USE_GPU', 'true').lower() == 'true'
    BATCH_SIZE: int = int(os.getenv('BATCH_SIZE', '1'))
    
    # ===== Feature Flags =====
    ENABLE_QA: bool = os.getenv('ENABLE_QA', 'true').lower() == 'true'
    ENABLE_DOWNLOAD: bool = os.getenv('ENABLE_DOWNLOAD', 'true').lower() == 'true'
    ENABLE_HISTORY: bool = os.getenv('ENABLE_HISTORY', 'true').lower() == 'true'
    SHOW_MODEL_INFO: bool = os.getenv('SHOW_MODEL_INFO', 'false').lower() == 'true'
    
    # ===== Advanced Settings =====
    ALLOW_MULTIPLE_PDFS: bool = os.getenv('ALLOW_MULTIPLE_PDFS', 'false').lower() == 'true'
    EXTERNAL_API_ENDPOINT: Optional[str] = os.getenv('EXTERNAL_API_ENDPOINT')
    EXTERNAL_API_KEY: Optional[str] = os.getenv('EXTERNAL_API_KEY')
    
    @classmethod
    def validate(cls) -> bool:
        """Validate configuration."""
        try:
            assert cls.MAX_FILE_SIZE_MB > 0, "MAX_FILE_SIZE_MB must be positive"
            assert cls.MIN_CONFIDENCE_THRESHOLD >= 0 and cls.MIN_CONFIDENCE_THRESHOLD <= 1, \
                "MIN_CONFIDENCE_THRESHOLD must be between 0 and 1"
            assert cls.MIN_WORD_COUNT <= cls.MAX_WORD_COUNT, \
                "MIN_WORD_COUNT must be <= MAX_WORD_COUNT"
            logger.info("Configuration validation passed")
            return True
        except AssertionError as e:
            logger.error(f"Configuration validation failed: {e}")
            return False
    
    @classmethod
    def get_model_info(cls) -> Dict:
        """Get current model configuration."""
        return {
            'summarization_model': cls.SUMMARIZATION_MODEL,
            'qa_model': cls.QA_MODEL,
            'embedding_model': cls.EMBEDDING_MODEL,
            'use_gpu': cls.USE_GPU,
        }
    
    @classmethod
    def log_config(cls, show_secrets: bool = False) -> None:
        """Log current configuration."""
        logger.info("=" * 60)
        logger.info("APPLICATION CONFIGURATION")
        logger.info("=" * 60)
        logger.info(f"Max File Size: {cls.MAX_FILE_SIZE_MB}MB")
        logger.info(f"Summarization Model: {cls.SUMMARIZATION_MODEL}")
        logger.info(f"Q&A Model: {cls.QA_MODEL}")
        logger.info(f"Use GPU: {cls.USE_GPU}")
        logger.info(f"Caching Enabled: {cls.ENABLE_CACHING}")
        logger.info(f"Q&A Enabled: {cls.ENABLE_QA}")
        logger.info(f"Download Enabled: {cls.ENABLE_DOWNLOAD}")
        logger.info(f"History Enabled: {cls.ENABLE_HISTORY}")
        logger.info("=" * 60)


# Validate configuration on import
if not EnvConfig.validate():
    logger.warning("Configuration validation failed, using defaults")


# ========== Keep Original Config for Backward Compatibility ==========
class Config:
    """Original configuration class (for backward compatibility)."""
    
    # File size limits
    MAX_FILE_SIZE_MB = EnvConfig.MAX_FILE_SIZE_MB
    MAX_FILE_SIZE_BYTES = EnvConfig.MAX_FILE_SIZE_BYTES
    
    # Text processing
    MAX_CHUNK_SIZE = EnvConfig.MAX_CHUNK_SIZE
    CHUNK_OVERLAP = EnvConfig.CHUNK_OVERLAP
    MAX_INPUT_TOKENS = EnvConfig.MAX_INPUT_TOKENS
    
    # PDF Processing
    PDF_EXTRACTION_TIMEOUT = EnvConfig.PDF_EXTRACTION_TIMEOUT
    MIN_WORD_COUNT = EnvConfig.MIN_WORD_COUNT
    MAX_WORD_COUNT = EnvConfig.MAX_WORD_COUNT
    
    # Summarization
    MIN_SUMMARY_LENGTH = EnvConfig.MIN_SUMMARY_LENGTH
    MAX_SUMMARY_LENGTH = EnvConfig.MAX_SUMMARY_LENGTH
    DEFAULT_SUMMARY_MODEL = EnvConfig.SUMMARIZATION_MODEL
    SUMMARIZATION_TIMEOUT = EnvConfig.SUMMARIZATION_TIMEOUT
    
    # Q&A
    MIN_CONFIDENCE_THRESHOLD = EnvConfig.MIN_CONFIDENCE_THRESHOLD
    QA_TOP_K_CHUNKS = EnvConfig.QA_TOP_K_CHUNKS
    DEFAULT_QA_MODEL = EnvConfig.QA_MODEL
    QA_TIMEOUT = EnvConfig.QA_TIMEOUT
    
    # Cache
    ENABLE_CACHING = EnvConfig.ENABLE_CACHING
    CACHE_TIMEOUT = EnvConfig.CACHE_TIMEOUT


# ========== Error Messages (Original) ==========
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
        'question_too_long': f"Question exceeds {Config.MAX_INPUT_TOKENS} characters.",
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


# Log configuration on startup
EnvConfig.log_config()
