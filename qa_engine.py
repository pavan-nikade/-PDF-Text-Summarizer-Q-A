"""
Question-Answering system using transformers and semantic search.
Retrieves relevant context and generates answers based on document content.
"""

from transformers import pipeline
from sentence_transformers import SentenceTransformer
import numpy as np
from typing import List, Dict, Tuple, Optional, Union

# Lazy import torch to avoid DLL issues on Windows
try:
    import torch
    TORCH_AVAILABLE = True
except (ImportError, OSError) as e:
    TORCH_AVAILABLE = False
    print(f"Warning: PyTorch not available: {e}")
    print("The application will use CPU mode. Please reinstall PyTorch if needed.")


class QAEngine:
    """Handles question-answering based on document content."""
    
    QA_MODELS = {
        'deepset/roberta-base-squad2': {
            'name': 'RoBERTa (Base SQuAD2)',
            'description': 'Higher accuracy, suitable for complex questions',
            'speed': 'Medium'
        },
        'distilbert-base-cased-distilled-squad': {
            'name': 'DistilBERT (SQuAD)',
            'description': 'Fast and efficient',
            'speed': 'Fast'
        },
        'google/flan-t5-base': {
            'name': 'FLAN-T5 (Base)',
            'description': 'Versatile, instruction-following model',
            'speed': 'Medium'
        }
    }
    
    EMBEDDING_MODEL = 'sentence-transformers/all-MiniLM-L6-v2'
    
    def __init__(self, qa_model: str = 'deepset/roberta-base-squad2', use_gpu: bool = None):
        """
        Initialize QA engine.
        
        Args:
            qa_model: HuggingFace QA model identifier
            use_gpu: Whether to use GPU (None = auto-detect)
        """
        self.qa_model = qa_model
        if not TORCH_AVAILABLE:
            self.device = -1  # Force CPU if torch not available
        elif use_gpu is None:
            # Auto-detect GPU
            self.device = 0 if torch.cuda.is_available() else -1
        else:
            # Use user preference if available
            self.device = 0 if use_gpu and torch.cuda.is_available() else -1
        self.qa_pipeline = None
        self.embedder = None
        self.document_chunks = []
        self.embeddings = None
        self._load_models()
    
    def _load_models(self):
        """Load QA and embedding models."""
        try:
            # Build QA pipeline arguments
            qa_kwargs = {
                "task": "question-answering",
                "model": self.qa_model,
                "device": self.device
            }
            
            # Set torch_dtype only if torch is available
            if TORCH_AVAILABLE and self.device >= 0:
                # Use float32 on GPU for stability (avoid fp16-related CUDA asserts)
                qa_kwargs["torch_dtype"] = torch.float32
                # Clear GPU cache before loading
                torch.cuda.empty_cache()
            elif TORCH_AVAILABLE:
                qa_kwargs["torch_dtype"] = torch.float32
            
            # Load QA model
            self.qa_pipeline = pipeline(**qa_kwargs)
            
            # Load embedding model for semantic search
            device_str = 'cuda' if self.device >= 0 else 'cpu'
            self.embedder = SentenceTransformer(
                self.EMBEDDING_MODEL,
                device=device_str
            )
            
            # Clear GPU cache after loading models
            if TORCH_AVAILABLE and self.device >= 0:
                torch.cuda.empty_cache()
        except Exception as e:
            raise Exception(f"Error loading QA models: {str(e)}")
    
    def prepare_document(self, text: str, chunk_size: int = 256):
        """
        Prepare document by splitting into chunks and computing embeddings.
        
        Args:
            text: Document text
            chunk_size: Size of text chunks for embeddings
        """
        if not text or not text.strip():
            raise ValueError("Empty text provided")
        
        # Split into sentences first
        sentences = self._split_into_sentences(text)
        
        # Group sentences into chunks
        self.document_chunks = []
        current_chunk = ""
        
        for sentence in sentences:
            if len(current_chunk) + len(sentence) < chunk_size:
                current_chunk += " " + sentence
            else:
                if current_chunk.strip():
                    self.document_chunks.append(current_chunk.strip())
                current_chunk = sentence
        
        if current_chunk.strip():
            self.document_chunks.append(current_chunk.strip())
        
        # Compute embeddings (batch encoding is faster)
        if self.document_chunks:
            # Use batch encoding for better performance
            self.embeddings = self.embedder.encode(
                self.document_chunks,
                convert_to_numpy=True,
                batch_size=32,  # Process in batches for efficiency
                show_progress_bar=False  # Disable progress bar for cleaner output
            )
        else:
            raise ValueError("Could not create document chunks")
    
    def answer_question(self, question: str, top_k: int = 3, confidence_threshold: float = 0.1, 
                       return_dict: bool = False) -> Tuple[str, float]:
        """
        Answer a question based on the document.
        
        Args:
            question: Question to answer
            top_k: Number of top chunks to consider
            confidence_threshold: Minimum confidence score for answers
            return_dict: If True, returns dict; if False, returns tuple (answer, confidence)
            
        Returns:
            Tuple of (answer, confidence) or Dict with answer, confidence, and source context
        """
        if not self.document_chunks or self.embeddings is None:
            raise ValueError("Document not prepared. Call prepare_document first.")
        
        if not question or not question.strip():
            raise ValueError("Empty question provided")
        
        try:
            # Find most relevant chunks using semantic search
            question_embedding = self.embedder.encode(question, convert_to_numpy=True)
            
            # Compute similarity scores
            similarities = self._compute_similarities(question_embedding, self.embeddings)
            top_indices = np.argsort(similarities)[-top_k:][::-1]
            
            # Retrieve top chunks
            relevant_chunks = [self.document_chunks[i] for i in top_indices]
            
            # Try to answer using the top chunks
            answers = []
            for chunk in relevant_chunks:
                try:
                    result = self.qa_pipeline(
                        question=question,
                        context=chunk,
                        top_answer=1
                    )
                    
                    if result['score'] >= confidence_threshold:
                        answers.append({
                            'answer': result['answer'],
                            'confidence': float(result['score']),
                            'context': chunk
                        })
                except Exception as e:
                    continue
            
            if answers:
                # Return the highest confidence answer
                best_answer = max(answers, key=lambda x: x['confidence'])
                result_dict = {
                    'answer': best_answer['answer'],
                    'confidence': best_answer['confidence'],
                    'context': best_answer['context'],
                    'found': True
                }
            else:
                result_dict = {
                    'answer': "I could not find a confident answer to your question in the document.",
                    'confidence': 0.0,
                    'context': relevant_chunks[0] if relevant_chunks else "",
                    'found': False
                }
            
            # Return format based on return_dict flag
            if return_dict:
                return result_dict
            else:
                return result_dict['answer'], result_dict['confidence']
        
        except Exception as e:
            error_dict = {
                'answer': f"Error processing question: {str(e)}",
                'confidence': 0.0,
                'context': "",
                'found': False
            }
            if return_dict:
                return error_dict
            else:
                return error_dict['answer'], error_dict['confidence']
    
    def ask_multiple_questions(self, questions: List[str]) -> List[Dict]:
        """
        Answer multiple questions.
        
        Args:
            questions: List of questions
            
        Returns:
            List of answers
        """
        results = []
        for question in questions:
            result = self.answer_question(question)
            results.append({
                'question': question,
                **result
            })
        return results
    
    @staticmethod
    def _split_into_sentences(text: str) -> List[str]:
        """Split text into sentences."""
        # Simple sentence splitting on common delimiters
        sentences = []
        current_sentence = ""
        
        for char in text:
            current_sentence += char
            if char in '.!?':
                if current_sentence.strip():
                    sentences.append(current_sentence.strip())
                current_sentence = ""
        
        if current_sentence.strip():
            sentences.append(current_sentence.strip())
        
        return sentences
    
    @staticmethod
    def _compute_similarities(query_embedding: np.ndarray, doc_embeddings: np.ndarray) -> np.ndarray:
        """Compute cosine similarity between query and document embeddings."""
        # Normalize embeddings
        query_norm = query_embedding / (np.linalg.norm(query_embedding) + 1e-8)
        doc_norms = doc_embeddings / (np.linalg.norm(doc_embeddings, axis=1, keepdims=True) + 1e-8)
        
        # Compute cosine similarity
        similarities = np.dot(doc_norms, query_norm)
        return similarities
    
    def get_model_info(self) -> Dict:
        """Get information about current QA model."""
        model_info = self.QA_MODELS.get(
            self.qa_model,
            {'name': self.qa_model, 'description': 'Custom model', 'speed': 'Unknown'}
        )
        return {
            'model_name': self.qa_model,
            'device': 'GPU' if self.device >= 0 else 'CPU',
            'embedding_model': self.EMBEDDING_MODEL,
            **model_info
        }
    
    @staticmethod
    def get_available_models() -> Dict:
        """Get all available QA models."""
        return QAEngine.QA_MODELS
