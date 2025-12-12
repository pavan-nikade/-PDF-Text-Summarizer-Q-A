"""
API Documentation for PDF Summarizer & Q&A Generator
Provides comprehensive documentation of all public APIs and usage examples.
"""

COMPREHENSIVE_API_DOCS = """
╔════════════════════════════════════════════════════════════════════════════╗
║                     API DOCUMENTATION & REFERENCE                          ║
║             PDF Text Summarizer & Q&A Generator v1.0.0                     ║
╚════════════════════════════════════════════════════════════════════════════╝

═══════════════════════════════════════════════════════════════════════════════
1. PDF PROCESSOR API
═══════════════════════════════════════════════════════════════════════════════

Module: utils.pdf_processor
Description: Handles PDF file processing, text extraction, and preprocessing.

CLASS: PDFProcessor
───────────────────

validate_pdf(file_obj) -> Tuple[bool, str]
  Description: Validates if uploaded file is a valid PDF
  Parameters:
    - file_obj: File object from Streamlit upload
  Returns:
    - Tuple of (is_valid, error_message)
  Example:
    from utils.pdf_processor import PDFProcessor
    is_valid, error = PDFProcessor.validate_pdf(uploaded_file)
    if is_valid:
        print("PDF is valid!")

extract_text(file_obj, use_pdfplumber=True) -> Tuple[str, int]
  Description: Extracts text from PDF file
  Parameters:
    - file_obj: File object from Streamlit upload
    - use_pdfplumber: Use pdfplumber (more accurate) or PyPDF2
  Returns:
    - Tuple of (extracted_text, page_count)
  Example:
    text, pages = PDFProcessor.extract_text(uploaded_file)
    print(f"Extracted {pages} pages with {len(text)} characters")

clean_text(text) -> str
  Description: Cleans extracted text by removing extra whitespace
  Parameters:
    - text: Raw extracted text
  Returns:
    - Cleaned text
  Example:
    cleaned = PDFProcessor.clean_text(raw_text)

chunk_text(text, chunk_size=512, overlap=50) -> List[str]
  Description: Splits text into overlapping chunks
  Parameters:
    - text: Full text to split
    - chunk_size: Size of each chunk in characters
    - overlap: Overlapping characters between chunks
  Returns:
    - List of text chunks
  Example:
    chunks = PDFProcessor.chunk_text(text, chunk_size=256, overlap=25)

get_text_stats(text) -> dict
  Description: Gets statistics about text
  Parameters:
    - text: Text to analyze
  Returns:
    - Dictionary with: character_count, word_count, sentence_count, 
                       average_word_length, estimated_reading_time_minutes
  Example:
    stats = PDFProcessor.get_text_stats(text)
    print(f"Word count: {stats['word_count']}")


═══════════════════════════════════════════════════════════════════════════════
2. SUMMARIZER API
═══════════════════════════════════════════════════════════════════════════════

Module: utils.summarizer
Description: Provides text summarization using HuggingFace models.

CLASS: Summarizer
──────────────────

__init__(model_name='facebook/bart-large-cnn')
  Description: Initialize summarizer with specified model
  Parameters:
    - model_name: HuggingFace model identifier
  Example:
    from utils.summarizer import Summarizer
    summarizer = Summarizer('facebook/bart-large-cnn')

summarize(text, length='medium', max_length=None) -> str
  Description: Generate summary of the text
  Parameters:
    - text: Text to summarize
    - length: 'short', 'medium', or 'long'
    - max_length: Override max length
  Returns:
    - Generated summary string
  Example:
    summary = summarizer.summarize(text, length='medium')
    print(summary)

summarize_chunks(chunks, length='medium') -> str
  Description: Summarize multiple text chunks and combine summaries
  Parameters:
    - chunks: List of text chunks
    - length: Summary length
  Returns:
    - Combined summary
  Example:
    chunks = PDFProcessor.chunk_text(text)
    summary = summarizer.summarize_chunks(chunks, length='medium')

get_model_info() -> Dict
  Description: Get information about current model
  Returns:
    - Dictionary with model details
  Example:
    info = summarizer.get_model_info()
    print(info['device'])  # 'GPU' or 'CPU'

@staticmethod
get_available_models() -> Dict
  Description: Get all available summarization models
  Returns:
    - Dictionary of available models and their info
  Example:
    models = Summarizer.get_available_models()
    for model_id, info in models.items():
        print(f"{info['name']}: {info['description']}")


═══════════════════════════════════════════════════════════════════════════════
3. Q&A ENGINE API
═══════════════════════════════════════════════════════════════════════════════

Module: utils.qa_engine
Description: Provides question-answering capabilities with semantic search.

CLASS: QAEngine
────────────────

__init__(qa_model='deepset/roberta-base-squad2')
  Description: Initialize Q&A engine with specified model
  Parameters:
    - qa_model: HuggingFace Q&A model identifier
  Example:
    from utils.qa_engine import QAEngine
    qa = QAEngine('deepset/roberta-base-squad2')

prepare_document(text, chunk_size=256)
  Description: Prepare document by chunking and computing embeddings
  Parameters:
    - text: Document text
    - chunk_size: Size of text chunks
  Returns:
    - None (modifies engine state)
  Example:
    qa.prepare_document(document_text)

answer_question(question, top_k=3, confidence_threshold=0.1) -> Dict
  Description: Answer a question based on prepared document
  Parameters:
    - question: Question to answer
    - top_k: Number of top chunks to consider
    - confidence_threshold: Minimum confidence for answers
  Returns:
    - Dictionary with: answer, confidence, context, found (bool)
  Example:
    result = qa.answer_question("What is the main topic?")
    print(f"Answer: {result['answer']}")
    print(f"Confidence: {result['confidence']:.2%}")

ask_multiple_questions(questions) -> List[Dict]
  Description: Answer multiple questions
  Parameters:
    - questions: List of question strings
  Returns:
    - List of answer dictionaries
  Example:
    questions = ["What is...?", "How does...?"]
    results = qa.ask_multiple_questions(questions)

get_model_info() -> Dict
  Description: Get Q&A model information
  Returns:
    - Model details including device and embedding model
  Example:
    info = qa.get_model_info()

@staticmethod
get_available_models() -> Dict
  Description: Get all available Q&A models
  Returns:
    - Dictionary of available models
  Example:
    models = QAEngine.get_available_models()


═══════════════════════════════════════════════════════════════════════════════
4. HELPERS API
═══════════════════════════════════════════════════════════════════════════════

Module: utils.helpers
Description: Utility functions for text formatting, validation, and session management.

CLASS: TextFormatter
──────────────────────

@staticmethod format_word_count(word_count: int) -> str
  Example: "1,000 words"

@staticmethod format_reading_time(word_count: int, wpm: int = 200) -> str
  Example: "~5 minutes"

@staticmethod truncate_text(text: str, max_length: int = 100, suffix: str = "...") -> str
  Example: "This is a long text..." (truncated)

@staticmethod highlight_answer(context: str, answer: str) -> str
  Example: Context with **answer** bolded


CLASS: FileHandler
────────────────

@staticmethod save_text_to_file(text: str, filename: str) -> bytes
  Description: Convert text to downloadable bytes

@staticmethod get_file_hash(file_obj) -> str
  Description: Get MD5 hash of file for caching


CLASS: SessionManager
──────────────────────

@staticmethod initialize_session()
  Description: Initialize all session state variables

@staticmethod clear_document_data()
  Description: Clear loaded document data

@staticmethod add_qa_to_history(question: str, answer: str, confidence: float)
  Description: Add Q&A pair to session history

@staticmethod get_qa_history() -> list
  Description: Get Q&A history


CLASS: ValidationHelper
────────────────────────

@staticmethod validate_question(question: str) -> tuple[bool, str]
  Description: Validate user question
  Returns: (is_valid, error_message)

@staticmethod validate_summary_length(length: str) -> bool
  Description: Validate summary length parameter


CLASS: UIHelper
────────────────

@staticmethod create_info_box(title: str, content: str)
  Description: Create info message box

@staticmethod create_error_box(title: str, content: str)
  Description: Create error message box

@staticmethod create_success_box(title: str, content: str)
  Description: Create success message box

@staticmethod format_percentage(value: float) -> str
  Description: Format value as percentage


═══════════════════════════════════════════════════════════════════════════════
5. EXPORT API
═══════════════════════════════════════════════════════════════════════════════

Module: utils.export
Description: Export summaries and Q&A results in multiple formats.

CLASS: ExportManager
──────────────────────

STATIC METHODS:

export_summary(summary: str, original_text: str = "", format: str = 'txt',
               metadata: Optional[Dict] = None) -> str
  Description: Export summary in specified format
  Formats: 'txt', 'md', 'json'
  Example:
    from utils.export import ExportManager
    export = ExportManager.export_summary(summary, format='md')

export_qa_history(qa_history: List[Dict], format: str = 'txt',
                  metadata: Optional[Dict] = None) -> str
  Description: Export Q&A history in specified format
  Formats: 'txt', 'md', 'json', 'csv'
  Example:
    export = ExportManager.export_qa_history(qa_list, format='csv')

create_combined_report(summary: str, qa_history: List[Dict],
                      original_text: str = "", format: str = 'md',
                      metadata: Optional[Dict] = None) -> str
  Description: Create combined summary and Q&A report
  Example:
    report = ExportManager.create_combined_report(
        summary, qa_history, format='md'
    )


CONVENIENCE FUNCTIONS:

export_summary_txt(summary, original_text="", metadata=None) -> str
export_summary_md(summary, original_text="", metadata=None) -> str
export_qa_json(qa_history, metadata=None) -> str
export_qa_csv(qa_history, metadata=None) -> str


═══════════════════════════════════════════════════════════════════════════════
6. PERFORMANCE MONITORING API
═══════════════════════════════════════════════════════════════════════════════

Module: utils.performance
Description: Performance monitoring and metrics tracking.

CLASS: PerformanceMonitor
─────────────────────────

start_timer(name: str) -> None
  Description: Start a named timer
  Example:
    from utils.performance import get_performance_monitor
    monitor = get_performance_monitor()
    monitor.start_timer('pdf_extraction')

end_timer(name: str, success: bool = True, error_msg: Optional[str] = None) -> float
  Description: End timer and record metric
  Returns: Duration in seconds

record_metric(name: str, duration: float, success: bool = True,
              error_msg: Optional[str] = None)
  Description: Manually record a metric

get_metrics(name: Optional[str] = None) -> List[PerformanceMetric]
  Description: Get recorded metrics

get_average_duration(name: str) -> float
  Description: Get average duration for a metric

get_success_rate(name: Optional[str] = None) -> float
  Description: Get success rate (0.0 to 1.0)

get_stats_summary() -> Dict[str, Dict]
  Description: Get summary statistics for all metrics

print_summary()
  Description: Print performance summary


DECORATOR:

@measure_time(name: Optional[str] = None)
  Description: Decorator to measure function execution time
  Example:
    from utils.performance import measure_time
    
    @measure_time("my_function")
    def my_function():
        # function code
        pass


GLOBAL FUNCTIONS:

get_performance_monitor() -> PerformanceMonitor
  Description: Get global performance monitor instance

reset_performance_monitor()
  Description: Reset global performance monitor


═══════════════════════════════════════════════════════════════════════════════
7. CONFIGURATION API
═══════════════════════════════════════════════════════════════════════════════

Module: config or config_enhanced
Description: Configuration and constants management.

CLASS: EnvConfig (in config_enhanced.py)
──────────────────

Environment Variables:
  - MAX_FILE_SIZE_MB
  - SUMMARIZATION_MODEL
  - QA_MODEL
  - EMBEDDING_MODEL
  - MAX_CHUNK_SIZE
  - SUMMARIZATION_TIMEOUT
  - QA_TIMEOUT
  - ENABLE_QA
  - ENABLE_DOWNLOAD
  - ENABLE_HISTORY
  - USE_GPU
  - LOG_LEVEL
  - LOG_FILE

METHODS:

@classmethod validate() -> bool
  Description: Validate configuration

@classmethod get_model_info() -> Dict
  Description: Get current model configuration

@classmethod log_config(show_secrets: bool = False)
  Description: Log current configuration


═══════════════════════════════════════════════════════════════════════════════
8. USAGE EXAMPLES
═══════════════════════════════════════════════════════════════════════════════

EXAMPLE 1: Basic PDF Summarization
───────────────────────────────────

from utils import PDFProcessor, Summarizer

# Load and process PDF
with open('document.pdf', 'rb') as f:
    text, page_count = PDFProcessor.extract_text(f)
    text = PDFProcessor.clean_text(text)

# Summarize
summarizer = Summarizer()
summary = summarizer.summarize(text, length='medium')
print(summary)


EXAMPLE 2: Question-Answering
──────────────────────────────

from utils import PDFProcessor, QAEngine

# Load document
with open('document.pdf', 'rb') as f:
    text, _ = PDFProcessor.extract_text(f)

# Setup Q&A
qa = QAEngine()
qa.prepare_document(text)

# Ask questions
result = qa.answer_question("What is the main topic?")
print(f"Answer: {result['answer']}")
print(f"Confidence: {result['confidence']:.2%}")


EXAMPLE 3: Export Results
──────────────────────────

from utils import PDFProcessor, Summarizer
from utils.export import ExportManager

# Generate summary
text, _ = PDFProcessor.extract_text(file_obj)
summarizer = Summarizer()
summary = summarizer.summarize(text)

# Export in different formats
txt_export = ExportManager.export_summary(summary, format='txt')
md_export = ExportManager.export_summary(summary, format='md')
json_export = ExportManager.export_summary(summary, format='json')


EXAMPLE 4: Performance Monitoring
──────────────────────────────────

from utils.performance import get_performance_monitor, measure_time

# Manual timing
monitor = get_performance_monitor()
monitor.start_timer('processing')
# ... do something ...
duration = monitor.end_timer('processing')

# Using decorator
@measure_time('my_operation')
def my_operation():
    # ... code ...
    pass

# Get statistics
stats = monitor.get_stats_summary()
monitor.print_summary()


═══════════════════════════════════════════════════════════════════════════════
9. ERROR HANDLING
═══════════════════════════════════════════════════════════════════════════════

All APIs use consistent error handling:

Example: Handling PDF errors
─────────────────────────────

try:
    is_valid, error = PDFProcessor.validate_pdf(file)
    if not is_valid:
        print(f"Error: {error}")
    else:
        text, pages = PDFProcessor.extract_text(file)
except Exception as e:
    print(f"Unexpected error: {e}")


Example: Handling Summarization errors
───────────────────────────────────────

try:
    summarizer = Summarizer('facebook/bart-large-cnn')
    summary = summarizer.summarize(text, length='medium')
except ValueError as e:
    print(f"Invalid input: {e}")
except Exception as e:
    print(f"Summarization failed: {e}")


═══════════════════════════════════════════════════════════════════════════════
10. CONFIGURATION
═══════════════════════════════════════════════════════════════════════════════

Using .env file:
─────────────────

1. Copy .env.example to .env
2. Customize settings as needed
3. Settings will be loaded automatically

Common settings:
  MAX_FILE_SIZE_MB=10
  SUMMARIZATION_MODEL=facebook/bart-large-cnn
  QA_MODEL=deepset/roberta-base-squad2
  USE_GPU=true
  LOG_LEVEL=INFO


═══════════════════════════════════════════════════════════════════════════════
11. TROUBLESHOOTING
═══════════════════════════════════════════════════════════════════════════════

Issue: Import errors
Solution: Ensure all requirements are installed
  pip install -r requirements.txt

Issue: Model download fails
Solution: Check internet connection, increase timeout
  SUMMARIZATION_TIMEOUT=120

Issue: Out of memory
Solution: Use smaller model or CPU
  QA_MODEL=distilbert-base-cased-distilled-squad
  USE_GPU=false

Issue: Slow processing
Solution: Enable GPU or use faster models
  USE_GPU=true
  SUMMARIZATION_MODEL=t5-small


═══════════════════════════════════════════════════════════════════════════════

For more information, see README.md, QUICKSTART.md, or INSTALLATION_GUIDE.md
"""


def print_api_docs():
    """Print comprehensive API documentation."""
    print(COMPREHENSIVE_API_DOCS)


if __name__ == "__main__":
    print_api_docs()
