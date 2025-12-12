"""
Text summarization using HuggingFace transformers.
Supports multiple summarization models and strategies.
"""

from transformers import pipeline
from typing import List, Dict, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed

# Lazy import torch to avoid DLL issues on Windows
try:
    import torch
    TORCH_AVAILABLE = True
except (ImportError, OSError) as e:
    TORCH_AVAILABLE = False
    print(f"Warning: PyTorch not available: {e}")
    print("The application will use CPU mode. Please reinstall PyTorch if needed.")


class Summarizer:
    """Handles text summarization using transformer models."""
    
    SUMMARIZATION_MODELS = {
        'facebook/bart-large-cnn': {
            'name': 'BART (Large CNN)',
            'description': 'Excellent for abstractive summarization',
            'max_length': 512
        },
        't5-base': {
            'name': 'T5 (Base)',
            'description': 'Good balance of speed and quality',
            'max_length': 512
        },
        't5-small': {
            'name': 'T5 (Small)',
            'description': 'Fast, suitable for quick summaries',
            'max_length': 512
        },
        'google/flan-t5-base': {
            'name': 'FLAN-T5 (Base)',
            'description': 'Versatile, instruction-following model',
            'max_length': 512
        }
    }
    
    def __init__(self, model_name: str = 'facebook/bart-large-cnn', use_gpu: bool = None):
        """
        Initialize summarizer with specified model.
        
        Args:
            model_name: HuggingFace model identifier
            use_gpu: Whether to use GPU (None = auto-detect)
        """
        self.model_name = model_name
        if not TORCH_AVAILABLE:
            self.device = -1  # Force CPU if torch not available
        elif use_gpu is None:
            self.device = 0 if torch.cuda.is_available() else -1
        else:
            self.device = 0 if use_gpu and torch.cuda.is_available() else -1
        self.summarizer = None
        self._load_model()
    
    def _load_model(self):
        """Load the summarization model."""
        try:
            # Build pipeline arguments
            pipeline_kwargs = {
                "task": "summarization",
                "model": self.model_name,
                "device": self.device
            }
            
            # Set torch_dtype only if torch is available
            if TORCH_AVAILABLE and self.device >= 0:
                # Use float32 on GPU for stability (avoid fp16-related CUDA asserts)
                pipeline_kwargs["torch_dtype"] = torch.float32
                # Clear GPU cache before loading
                torch.cuda.empty_cache()
            elif TORCH_AVAILABLE:
                pipeline_kwargs["torch_dtype"] = torch.float32
            
            self.summarizer = pipeline(**pipeline_kwargs)
            
            # Clear GPU cache after loading model
            if TORCH_AVAILABLE and self.device >= 0:
                torch.cuda.empty_cache()
        except Exception as e:
            raise Exception(f"Error loading model {self.model_name}: {str(e)}")
    
    def summarize(self, text: str, length: str = 'medium', max_length: Optional[int] = None, 
                  length_ratio: Optional[float] = None) -> str:
        """
        Generate summary of the text.
        
        Args:
            text: Text to summarize
            length: Summary length ('short', 'medium', 'long')
            max_length: Override max length for summary
            length_ratio: Ratio of summary to original (0.0-1.0), overrides length
            
        Returns:
            Generated summary
        """
        # Validate input
        if not text or not text.strip():
            raise ValueError("Empty text provided for summarization")
        
        # Determine summary length
        if length_ratio is not None:
            # Calculate based on ratio
            word_count = len(text.split())
            target_words = max(30, int(word_count * length_ratio))
            params = {
                'max_length': min(target_words + 50, 512),
                'min_length': max(30, int(target_words * 0.5))
            }
        else:
            length_params = {
                'short': {'max_length': 100, 'min_length': 30},
                'medium': {'max_length': 200, 'min_length': 60},
                'long': {'max_length': 300, 'min_length': 100}
            }
            params = length_params.get(length, length_params['medium'])
        
        if max_length:
            params['max_length'] = max_length
        
        # Optimize: Use larger input length for better context
        # Most models support up to 1024 tokens, some support more
        max_input_tokens = 1024
        words = text.split()

        # Cap max_length so it does not exceed the input length (in words)
        if params['max_length'] > len(words):
            params['max_length'] = len(words)

        # Ensure valid length constraints: min_length must be < max_length
        if params['min_length'] >= params['max_length']:
            params['min_length'] = max(10, params['max_length'] - 10)

        # If text is too long, use chunking strategy
        if len(words) > max_input_tokens:
            # Use chunk summarization for long texts
            return self._summarize_long_text(text, params)
        
        try:
            summary = self.summarizer(text, **params, do_sample=False)
            return summary[0]['summary_text']
        except Exception as e:
            raise Exception(f"Error during summarization: {str(e)}")
    
    def _summarize_long_text(self, text: str, params: dict) -> str:
        """Summarize long text by processing in chunks and combining."""
        # Split into manageable chunks
        words = text.split()
        chunk_size = 800  # Leave room for overlap
        overlap = 100
        
        chunks = []
        start = 0
        while start < len(words):
            end = min(start + chunk_size, len(words))
            chunk_words = words[start:end]
            chunks.append(' '.join(chunk_words))
            start = end - overlap if end < len(words) else end
        
        # Summarize chunks in parallel if possible
        chunk_summaries = []
        last_error = None
        for chunk in chunks:
            if chunk.strip():
                try:
                    # Use shorter summaries for chunks
                    chunk_max_length = min(params.get('max_length', 200) // 2, 150)
                    chunk_min_length = max(params.get('min_length', 30) // 2, 20)
                    # Ensure valid length constraints for chunk summaries
                    if chunk_min_length >= chunk_max_length:
                        chunk_min_length = max(10, chunk_max_length - 10)
                    chunk_params = {
                        'max_length': chunk_max_length,
                        'min_length': chunk_min_length
                    }
                    summary = self.summarizer(chunk, **chunk_params, do_sample=False)
                    chunk_summaries.append(summary[0]['summary_text'])
                except Exception as e:
                    last_error = e
                    # If chunk fails, skip it
                    continue
        
        if not chunk_summaries:
            if last_error is not None:
                raise Exception(f"Could not summarize any chunks. Last error: {last_error}")
            raise Exception("Could not summarize any chunks")
        
        # Combine and summarize the combined summaries
        combined = ' '.join(chunk_summaries)
        if len(combined.split()) <= 1024:
            return self.summarizer(combined, **params, do_sample=False)[0]['summary_text']
        else:
            # If still too long, return combined summaries
            return combined
    
    def summarize_chunks(self, chunks: List[str], length: str = 'medium', 
                        max_workers: int = 4) -> str:
        """
        Summarize multiple text chunks and combine summaries.
        Uses parallel processing for faster execution.
        
        Args:
            chunks: List of text chunks
            length: Summary length ('short', 'medium', 'long')
            max_workers: Maximum number of parallel workers
            
        Returns:
            Combined summary
        """
        if not chunks:
            raise ValueError("No chunks provided for summarization")
        
        # Filter empty chunks
        valid_chunks = [chunk for chunk in chunks if chunk.strip()]
        if not valid_chunks:
            raise ValueError("No valid chunks to summarize")
        
        # Summarize chunks in parallel for better performance
        chunk_summaries = []
        last_error = None
        
        def summarize_single_chunk(chunk):
            """Helper function to summarize a single chunk."""
            try:
                return self.summarize(chunk, length='short')
            except Exception as e:
                nonlocal last_error
                last_error = e
                return None
        
        # Use parallel processing for multiple chunks
        if len(valid_chunks) > 1 and max_workers > 1:
            with ThreadPoolExecutor(max_workers=min(max_workers, len(valid_chunks))) as executor:
                future_to_chunk = {executor.submit(summarize_single_chunk, chunk): chunk 
                                  for chunk in valid_chunks}
                
                for future in as_completed(future_to_chunk):
                    result = future.result()
                    if result:
                        chunk_summaries.append(result)
        else:
            # Sequential processing for single chunk or when parallel not beneficial
            for chunk in valid_chunks:
                result = summarize_single_chunk(chunk)
                if result:
                    chunk_summaries.append(result)
        
        if not chunk_summaries:
            if last_error is not None:
                raise Exception(f"Could not summarize any chunks. Last error: {last_error}")
            raise Exception("Could not summarize any chunks")
        
        # Combine chunk summaries
        combined_text = ' '.join(chunk_summaries)
        
        # Summarize the combined summaries
        try:
            final_summary = self.summarize(combined_text, length=length)
            return final_summary
        except Exception as e:
            # If final summarization fails, return combined text
            return combined_text
    
    def get_model_info(self) -> Dict:
        """Get information about current model."""
        model_info = self.SUMMARIZATION_MODELS.get(
            self.model_name,
            {'name': self.model_name, 'description': 'Custom model'}
        )
        return {
            'model_name': self.model_name,
            'device': 'GPU' if self.device >= 0 else 'CPU',
            **model_info
        }
    
    @staticmethod
    def get_available_models() -> Dict:
        """Get all available summarization models."""
        return Summarizer.SUMMARIZATION_MODELS
