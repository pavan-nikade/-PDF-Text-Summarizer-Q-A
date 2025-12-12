"""
Helper utilities for the PDF summarizer application.
Includes text formatting, caching, and validation functions.
"""

import io
import hashlib
from typing import Optional, Dict, Any
from datetime import datetime
import streamlit as st


class TextFormatter:
    """Text formatting utilities."""
    
    @staticmethod
    def format_word_count(word_count: int) -> str:
        """Format word count with commas."""
        return f"{word_count:,} words"
    
    @staticmethod
    def format_reading_time(word_count: int, wpm: int = 200) -> str:
        """Calculate and format estimated reading time."""
        minutes = word_count // wpm
        if minutes < 1:
            return "Less than 1 minute"
        return f"~{minutes} minute{'s' if minutes > 1 else ''}"
    
    @staticmethod
    def truncate_text(text: str, max_length: int = 100, suffix: str = "...") -> str:
        """Truncate text to maximum length."""
        if len(text) <= max_length:
            return text
        return text[:max_length - len(suffix)] + suffix
    
    @staticmethod
    def highlight_answer(context: str, answer: str) -> str:
        """Highlight answer within context (basic implementation)."""
        if answer.lower() in context.lower():
            # Simple highlighting by wrapping answer
            return context.replace(
                answer,
                f"**{answer}**"
            ).replace(
                answer.lower(),
                f"**{answer.lower()}**"
            )
        return context


class FileHandler:
    """File handling utilities."""
    
    @staticmethod
    def save_text_to_file(text: str, filename: str = "summary.txt") -> bytes:
        """
        Convert text to downloadable file.
        
        Args:
            text: Text content to save
            filename: Output filename
            
        Returns:
            File bytes for download
        """
        return text.encode('utf-8')
    
    @staticmethod
    def get_file_hash(file_obj) -> str:
        """Get MD5 hash of file for caching."""
        file_obj.seek(0)
        file_hash = hashlib.md5()
        for chunk in iter(lambda: file_obj.read(4096), b''):
            file_hash.update(chunk)
        file_obj.seek(0)
        return file_hash.hexdigest()


class SessionManager:
    """Manage Streamlit session state."""
    
    @staticmethod
    def initialize_session():
        """Initialize session state variables."""
        if 'pdf_text' not in st.session_state:
            st.session_state.pdf_text = None
        if 'summary' not in st.session_state:
            st.session_state.summary = None
        if 'qa_history' not in st.session_state:
            st.session_state.qa_history = []
        if 'document_stats' not in st.session_state:
            st.session_state.document_stats = None
        if 'pdf_hash' not in st.session_state:
            st.session_state.pdf_hash = None
        if 'file_hash' not in st.session_state:
            st.session_state.file_hash = None
        if 'page_count' not in st.session_state:
            st.session_state.page_count = 0
        if 'pdf_chunks' not in st.session_state:
            st.session_state.pdf_chunks = []
        if 'pdf_filename' not in st.session_state:
            st.session_state.pdf_filename = None
        if 'pdf_stats' not in st.session_state:
            st.session_state.pdf_stats = {}
        if 'pdf_pages' not in st.session_state:
            st.session_state.pdf_pages = 0
        if 'summarization_model' not in st.session_state:
            st.session_state.summarization_model = "facebook/bart-large-cnn"
        if 'use_gpu' not in st.session_state:
            st.session_state.use_gpu = False
        if 'generate_summary' not in st.session_state:
            st.session_state.generate_summary = False
        # Simple timestamp tracking for upload time only
        if 'upload_timestamp' not in st.session_state:
            st.session_state.upload_timestamp = None
    
    @staticmethod
    def clear_document_data():
        """Clear loaded document data."""
        st.session_state.pdf_text = None
        st.session_state.summary = None
        st.session_state.qa_history = []
        st.session_state.document_stats = None
        st.session_state.file_hash = None
        st.session_state.page_count = 0
    
    @staticmethod
    def add_qa_to_history(question: str, answer: str, confidence: float):
        """Add Q&A pair to session history."""
        st.session_state.qa_history.append({
            'question': question,
            'answer': answer,
            'confidence': confidence,
            'timestamp': datetime.now().strftime("%H:%M:%S")
        })
    
    @staticmethod
    def get_qa_history() -> list:
        """Get Q&A history."""
        return st.session_state.qa_history


class ValidationHelper:
    """Input validation utilities."""
    
    @staticmethod
    def validate_question(question: str) -> tuple[bool, str]:
        """
        Validate user question.
        
        Args:
            question: User's question
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not question or not question.strip():
            return False, "Please enter a question"
        
        if len(question) < 3:
            return False, "Question is too short (minimum 3 characters)"
        
        if len(question) > 500:
            return False, "Question is too long (maximum 500 characters)"
        
        return True, ""
    
    @staticmethod
    def validate_summary_length(length: str) -> bool:
        """Validate summary length parameter."""
        return length in ['short', 'medium', 'long']


class CacheManager:
    """Manage model and data caching."""
    
    @staticmethod
    def cache_key_exists(key: str) -> bool:
        """Check if cache key exists in session."""
        return key in st.session_state
    
    @staticmethod
    def get_cached_value(key: str, default: Any = None) -> Any:
        """Get cached value."""
        return st.session_state.get(key, default)
    
    @staticmethod
    def set_cached_value(key: str, value: Any):
        """Set cached value."""
        st.session_state[key] = value


class UIHelper:
    """UI/UX helper functions."""
    
    @staticmethod
    def create_info_box(title: str, content: str):
        """Create an info box."""
        with st.info():
            st.markdown(f"**{title}**\n\n{content}")
    
    @staticmethod
    def create_success_box(title: str, content: str):
        """Create a success box."""
        with st.success():
            st.markdown(f"**{title}**\n\n{content}")
    
    @staticmethod
    def create_error_box(title: str, content: str):
        """Create an error box."""
        with st.error():
            st.markdown(f"**{title}**\n\n{content}")
    
    @staticmethod
    def create_warning_box(title: str, content: str):
        """Create a warning box."""
        with st.warning():
            st.markdown(f"**{title}**\n\n{content}")
    
    @staticmethod
    def show_loading_spinner(message: str = "Processing..."):
        """Show loading spinner context."""
        return st.spinner(message)
    
    @staticmethod
    def format_percentage(value: float) -> str:
        """Format value as percentage."""
        return f"{value * 100:.1f}%"


class GPUHelper:
    """GPU detection and status utilities."""
    
    @staticmethod
    def check_gpu_availability() -> Dict[str, Any]:
        """
        Check GPU availability and return status information.
        
        Returns:
            Dictionary with GPU status information
        """
        try:
            import torch
            
            # Check if PyTorch was compiled with CUDA support
            if not hasattr(torch, 'cuda') or not hasattr(torch.cuda, 'is_available'):
                return {
                    'available': False,
                    'error': 'PyTorch not compiled with CUDA support',
                    'device_name': None,
                    'device_count': 0,
                    'memory_gb': 0,
                    'cuda_version': None
                }
                
            # Check if CUDA is available
            if not torch.cuda.is_available():
                return {
                    'available': False,
                    'error': 'CUDA not available (torch.cuda.is_available() returned False)',
                    'device_name': None,
                    'device_count': 0,
                    'memory_gb': 0,
                    'cuda_version': None
                }
                
            # If we get here, CUDA is available
            try:
                device = torch.device('cuda:0')
                gpu_name = torch.cuda.get_device_name(device)
                gpu_count = torch.cuda.device_count()
                gpu_memory = torch.cuda.get_device_properties(device).total_memory / (1024**3)  # GB
                
                return {
                    'available': True,
                    'device_name': gpu_name,
                    'device_count': gpu_count,
                    'memory_gb': round(gpu_memory, 2),
                    'cuda_version': torch.version.cuda if hasattr(torch.version, 'cuda') else 'Unknown',
                    'error': None
                }
                
            except Exception as e:
                return {
                    'available': False,
                    'error': f'Error accessing GPU: {str(e)}',
                    'device_name': None,
                    'device_count': 0,
                    'memory_gb': 0,
                    'cuda_version': None
                }
                
        except ImportError as e:
            return {
                'available': False,
                'error': f'PyTorch not installed: {str(e)}',
                'device_name': None,
                'device_count': 0,
                'memory_gb': 0,
                'cuda_version': None
            }
    
    @staticmethod
    def get_gpu_status_string() -> str:
        """Get a human-readable GPU status string."""
        status = GPUHelper.check_gpu_availability()
        
        if status['available']:
            return f"✓ GPU Available: {status['device_name']} ({status['memory_gb']} GB)"
        else:
            error_msg = status.get('error', 'No GPU detected')
            return f"✗ GPU Not Available: {error_msg}"