"""
Quick start guide and examples for PDF Summarizer & Q&A Generator.
"""

# ============================================================================
# QUICK START GUIDE
# ============================================================================

# 1. INSTALLATION
# ===============
# 
# Step 1: Install Python 3.8+
# Step 2: Create virtual environment
#   Windows: python -m venv venv && venv\Scripts\activate
#   Mac/Linux: python3 -m venv venv && source venv/bin/activate
# 
# Step 3: Install dependencies
#   pip install -r requirements.txt
# 
# Step 4: Run application
#   streamlit run app.py
#
# Step 5: Open http://localhost:8501 in your browser


# ============================================================================
# EXAMPLE USAGE SCENARIOS
# ============================================================================

# SCENARIO 1: Analyzing a Research Paper
# =======================================
# 
# 1. Upload: research_paper.pdf
# 2. Set: Summary Length = Medium
# 3. Click: Generate Summary
# 4. Result: Concise overview of the paper
# 5. Questions to ask:
#    - "What is the main contribution of this research?"
#    - "What methodology was used?"
#    - "What are the key results?"
#    - "What are the limitations mentioned?"
#    - "How does this relate to previous work?"


# SCENARIO 2: Contract Review
# ============================
# 
# 1. Upload: contract.pdf
# 2. Set: Summary Length = Long
# 3. Click: Generate Summary
# 4. Questions to ask:
#    - "What are the key obligations?"
#    - "What is the contract duration?"
#    - "What are the termination clauses?"
#    - "Who are the involved parties?"
#    - "What are the payment terms?"


# SCENARIO 3: Technical Documentation
# ====================================
# 
# 1. Upload: technical_spec.pdf
# 2. Set: Summary Length = Medium
# 3. Questions to ask:
#    - "What are the system requirements?"
#    - "How does the API authentication work?"
#    - "What are the error codes?"
#    - "How do I install this software?"
#    - "What are the main features?"


# SCENARIO 4: News Article Analysis
# ==================================
# 
# 1. Upload: article.pdf
# 2. Set: Summary Length = Short
# 3. Questions to ask:
#    - "What is the main news?"
#    - "Who was involved?"
#    - "What are the key details?"
#    - "What is the impact?"


# ============================================================================
# PROGRAMMATIC USAGE
# ============================================================================

# If you want to use the components programmatically:

from utils import PDFProcessor, Summarizer, QAEngine

# Example 1: Extract text from PDF
# =================================
with open('document.pdf', 'rb') as f:
    text, page_count = PDFProcessor.extract_text(f)
    print(f"Extracted {page_count} pages")
    print(f"Text preview: {text[:200]}...")


# Example 2: Summarize text
# ==========================
summarizer = Summarizer(model_name='facebook/bart-large-cnn')
summary = summarizer.summarize(text, length='medium')
print("Summary:", summary)


# Example 3: Setup Q&A and ask questions
# =======================================
qa_engine = QAEngine(qa_model='deepset/roberta-base-squad2')
qa_engine.prepare_document(text)

question = "What is the main topic?"
answer = qa_engine.answer_question(question)
print(f"Q: {question}")
print(f"A: {answer['answer']}")
print(f"Confidence: {answer['confidence']:.2%}")


# ============================================================================
# TIPS AND TRICKS
# ============================================================================

TIPS = """
1. SUMMARY OPTIMIZATION
   - Use 'short' for quick overviews
   - Use 'medium' for balanced summaries
   - Use 'long' for detailed summaries

2. QUESTION EFFECTIVENESS
   - Ask specific, clear questions
   - Ask one question at a time
   - Refer to content in the document
   - Use document context in your question

3. PERFORMANCE
   - GPU processing is much faster
   - Smaller models (T5-small) are faster
   - Large documents take longer
   - Clear cache periodically

4. QUALITY
   - BART usually gives best summaries
   - RoBERTa is best for Q&A
   - Try different models for your use case
   - Check confidence scores

5. TROUBLESHOOTING
   - Large PDF? Try splitting it
   - Out of memory? Use smaller models
   - Wrong answer? Rephrase question
   - Low confidence? Answer may not be in document
"""

print(TIPS)


# ============================================================================
# CONFIGURATION CUSTOMIZATION
# ============================================================================

# To customize settings, edit config.py:

CONFIG_CHANGES = {
    'Increase file size limit': 'MAX_FILE_SIZE_MB = 20',
    'Change default summarization model': "DEFAULT_SUMMARY_MODEL = 't5-base'",
    'Change default Q&A model': "DEFAULT_QA_MODEL = 'distilbert-base-cased-distilled-squad'",
    'Adjust chunk size': 'MAX_CHUNK_SIZE = 256',
    'Change timeout': 'SUMMARIZATION_TIMEOUT = 120',
}

for change, code in CONFIG_CHANGES.items():
    print(f"• {change}: {code}")


# ============================================================================
# KEYBOARD SHORTCUTS (in Streamlit)
# ============================================================================

SHORTCUTS = """
- R: Rerun app
- Ctrl+Enter: Submit question
- Click expander: View more details
- Select text: Copy to clipboard
"""

print(SHORTCUTS)


# ============================================================================
# COMMON QUESTIONS
# ============================================================================

FAQ = """
Q: How large can PDFs be?
A: Up to 10MB (configurable in config.py)

Q: What PDF types are supported?
A: Standard text-based PDFs. Image-based PDFs may not work well.

Q: Can I use it offline?
A: Yes, after first run. Models are cached locally.

Q: How accurate are the summaries?
A: BART model provides high-quality abstractive summaries.

Q: Can Q&A fail?
A: Yes, if the answer isn't clearly in the document.

Q: Which model is fastest?
A: DistilBERT and T5-small are fastest.

Q: Which model is most accurate?
A: BART for summaries, RoBERTa for Q&A.

Q: Can I use this with GPU?
A: Yes, NVIDIA CUDA is automatically detected.

Q: How do I speed up processing?
A: Use smaller models or enable GPU.

Q: Where are files stored?
A: Nowhere - everything runs locally in memory.
"""

print(FAQ)


# ============================================================================
# NEXT STEPS
# ============================================================================

NEXT_STEPS = """
1. Run: python setup.py
2. Run: streamlit run app.py
3. Upload your first PDF
4. Generate a summary
5. Ask some questions
6. Download results

Join the community and share your feedback!
Report issues on GitHub
"""

print(NEXT_STEPS)
