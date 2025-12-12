"""
PDF Text Summarizer & Q&A Generator - Enhanced UI Version
A production-ready web application for PDF document analysis.

Features:
- Intelligent PDF upload and processing
- Multi-model AI-powered summarization
- Advanced Q&A with semantic search
- Performance monitoring and analytics
- Multi-format export (TXT, MD, JSON, CSV)
- Environment-based configuration
- Comprehensive logging

Run with: streamlit run app_enhanced.py
"""

import streamlit as st
import sys
from io import StringIO
from datetime import datetime
from typing import Optional, Tuple

from utils import (
    PDFProcessor,
    Summarizer,
    QAEngine,
    TextFormatter,
    FileHandler,
    SessionManager,
    ValidationHelper,
    UIHelper,
    GPUHelper
)
from utils.performance import get_performance_monitor, measure_time
from utils.export import ExportManager
from config_enhanced import EnvConfig, logger
import ui_components


def render_key_value_pairs(data: dict):
    """Render key-value pairs in a clean, formatted way.
    
    Args:
        data: Dictionary of key-value pairs to display
    """
    st.markdown("""
    <style>
        .info-table {
            width: 100%;
            border-collapse: collapse;
            margin: 1rem 0;
        }
        .info-table td {
            padding: 0.75rem;
            border-bottom: 1px solid rgba(255, 255, 255, 0.1);
        }
        .info-table tr:last-child td {
            border-bottom: none;
        }
        .info-table .key {
            font-weight: 600;
            color: #94a3b8;
            width: 30%;
        }
        .info-table .value {
            color: #e2e8f0;
        }
    </style>
    """, unsafe_allow_html=True)
    
    # Create the HTML table
    table_html = '<table class="info-table">'
    for key, value in data.items():
        table_html += f"""
        <tr>
            <td class="key">{key}</td>
            <td class="value">{value}</td>
        </tr>
        """
    table_html += '</table>'
    
    st.markdown(table_html, unsafe_allow_html=True)


def render_divider():
    """Render a styled divider."""
    st.markdown(
        "<hr style='margin: 1.5rem 0; border: none; height: 1px; background: linear-gradient(90deg, transparent, rgba(255,255,255,0.1), transparent);' />",
        unsafe_allow_html=True
    )


def render_stat_card(value: str, label: str, icon: str = ""):
    """Render a modern stat card with value and label.
    
    Args:
        value: The main value to display (e.g., "42")
        label: The label for the value (e.g., "Pages")
        icon: Optional emoji icon to display before the value
    """
    st.markdown(f"""
    <div style="
        background: rgba(255, 255, 255, 0.05);
        border-radius: 12px;
        padding: 1.25rem;
        margin-bottom: 1rem;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
        border: 1px solid rgba(255, 255, 255, 0.1);
        transition: all 0.3s ease;
    ">
        <div style="
            font-size: 1.75rem;
            font-weight: 700;
            color: #3b82f6;
            margin-bottom: 0.5rem;
            display: flex;
            align-items: center;
            gap: 0.5rem;
        ">
            {icon} {value}
        </div>
        <div style="
            font-size: 0.9rem;
            color: #9ca3af;
            font-weight: 500;
        ">
            {label}
        </div>
    </div>
    """, unsafe_allow_html=True)


# ========== Initialize Application ==========
# Set page config must be the first Streamlit command
st.set_page_config(
    page_title="PDF Summarizer & Q&A",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Apply modern styles
ui_components.apply_modern_styles()

# Initialize session state
ui_components.initialize_session()
monitor = get_performance_monitor()

# Check GPU availability and log status
gpu_status = GPUHelper.check_gpu_availability()
if gpu_status['available']:
    logger.info(f"GPU detected: {gpu_status['device_name']} ({gpu_status['memory_gb']} GB)")
else:
    logger.warning(f"GPU not available: {gpu_status.get('error', 'Unknown error')}")


# ========== Model Caching ==========
@st.cache_resource
def get_cached_summarizer(model_name: str, use_gpu: bool):
    """
    Get cached summarizer instance.
    Uses Streamlit's cache_resource to avoid reloading models.
    """
    return Summarizer(model_name=model_name, use_gpu=use_gpu)


@st.cache_resource
def get_cached_qa_engine(qa_model: str, use_gpu: bool = None):
    """
    Get cached QA engine instance.
    Uses Streamlit's cache_resource to avoid reloading models.
    
    Args:
        qa_model: QA model identifier
        use_gpu: Whether to use GPU (None = auto-detect)
    """
    return QAEngine(qa_model=qa_model, use_gpu=use_gpu)


# ========== Main Application ==========
def render_main_header():
    """Render application main header.

    The primary header is now handled by ui_components.render_navigation(),
    so this function is intentionally left minimal to avoid duplicate headers.
    """
    # No additional header content here to prevent repeated headers
    return


def render_sidebar_controls():
    """Render all sidebar controls."""
    # Document Upload
    uploaded_file = SidebarComponents.render_upload_section()
    
    # Divider
    st.sidebar.markdown("---")
    
    # Model Selection
    summarization_model, qa_model = SidebarComponents.render_model_selection()
    
    # Models are automatically stored in session state via widget keys
    # No need to manually assign them
    
    # Divider
    st.sidebar.markdown("---")
    
    # Settings
    summary_length, max_questions, use_gpu = SidebarComponents.render_settings()
    # Settings are automatically stored in session state via widget keys
    
    # Document Status
    st.sidebar.markdown("---")
    if st.session_state.pdf_text:
        StatusIndicators.render_document_status(True, st.session_state.get("pdf_filename", "document.pdf"))
    else:
        StatusIndicators.render_document_status(False)
    
    # GPU Status
    st.sidebar.markdown("---")
    gpu_status = GPUHelper.check_gpu_availability()
    if gpu_status['available']:
        st.sidebar.markdown(f"""
        <div style="
            background: linear-gradient(135deg, rgba(16, 185, 129, 0.1) 0%, rgba(16, 185, 129, 0.05) 100%);
            padding: 16px;
            border-radius: 12px;
            border-left: 4px solid #10b981;
            margin-bottom: 16px;
        ">
            <div style="color: #065f46; font-weight: 700; margin-bottom: 8px;">🎮 GPU Detected</div>
            <div style="color: #047857; font-size: 13px; margin-bottom: 4px;">
                <strong>{gpu_status['device_name']}</strong>
            </div>
            <div style="color: #059669; font-size: 12px;">
                {gpu_status['memory_gb']} GB VRAM<br>
                CUDA: {gpu_status.get('cuda_version', 'N/A')}
            </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.sidebar.markdown(f"""
        <div style="
            background: linear-gradient(135deg, rgba(245, 158, 11, 0.1) 0%, rgba(245, 158, 11, 0.05) 100%);
            padding: 16px;
            border-radius: 12px;
            border-left: 4px solid #f59e0b;
            margin-bottom: 16px;
        ">
            <div style="color: #92400e; font-weight: 700; margin-bottom: 8px;">⚠️ GPU Not Available</div>
            <div style="color: #78350f; font-size: 12px;">
                {gpu_status.get('error', 'Using CPU mode')}
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    # Feature Status
    st.sidebar.markdown("---")
    features = {
        "Summarization": True,
        "Q&A Engine": True,
        "Export": True,
        "Analytics": True
    }
    StatusIndicators.render_feature_status(features)
    
    # Footer
    SidebarComponents.render_sidebar_footer()
    
    return uploaded_file, summarization_model, qa_model, summary_length, max_questions, use_gpu


@measure_time("pdf_upload_processing")
def handle_pdf_upload(uploaded_file, summarization_model: str, use_gpu: bool):
    """
    Handle PDF upload and processing.
    
    Args:
        uploaded_file: Uploaded PDF file
        summarization_model: Selected summarization model
        use_gpu: Whether to use GPU for processing
    """
    try:
        # Extract text and metadata from PDF
        text, metadata = PDFProcessor.extract_text(uploaded_file)
        pages = metadata.get('pages', 1)
    
        # Clean text (optimized)
        cleaned_text = PDFProcessor.clean_text(text)

        # Limit text size before chunking/stats to avoid MemoryError on huge PDFs
        max_chars_for_processing = 50000
        processing_text = (
            cleaned_text[:max_chars_for_processing]
            if cleaned_text and len(cleaned_text) > max_chars_for_processing
            else cleaned_text
        )
        
        # Compute stats on the limited text.
        # Note: We deliberately skip fine-grained chunking here to avoid MemoryError
        # on very large documents. Downstream logic does not rely on pdf_chunks.
        chunks = []
        stats = PDFProcessor.get_text_stats(processing_text)
        
        # Get file hash
        file_hash = FileHandler.get_file_hash(uploaded_file)
        
        # Update session state
        # Store the (possibly limited) text used for downstream processing
        st.session_state.pdf_text = processing_text
        st.session_state.pdf_chunks = chunks
        st.session_state.pdf_hash = file_hash
        st.session_state.pdf_filename = uploaded_file.name
        st.session_state.pdf_stats = stats
        st.session_state.pdf_pages = pages
        # Store upload timestamp for timing calculations
        st.session_state.upload_timestamp = datetime.now()
        # Note: summarization_model, qa_model, and use_gpu are automatically 
        # stored in session state via widget keys, no need to set them manually
        
        # Log success
        logger.info(f"PDF uploaded successfully: {uploaded_file.name}")
        
        # Get processing time from performance monitor
        pdf_processing_time = monitor.get_average_duration('pdf_upload_processing')
        
        # Show success message
        st.success(
            f"**Document Loaded Successfully**\n\n"
            f"**File:** {uploaded_file.name}\n"
            f"**Pages:** {pages}\n"
            f"**Words:** {stats.get('word_count', 0)}\n"
            f"**Characters:** {stats.get('char_count', 0)}"
            + (f"\n**Processing Time:** {pdf_processing_time:.2f}s" if pdf_processing_time else "")
        )
        
        return True
        
    except Exception as e:
        # Log full traceback for debugging
        logger.error("PDF processing error", exc_info=True)
        # Show detailed error type and repr in the UI to understand the root cause
        st.error(
            "**Processing Error**\n\n"
            f"Failed to process PDF: {type(e).__name__}: {repr(e)}"
        )
        return False


def render_document_analysis_tab():
    """Render document analysis tab."""
    st.subheader("📊 Document Analysis")
    
    if not st.session_state.pdf_text:
        st.info("ℹ️ **No Document Loaded**\n\nUpload a PDF document from the sidebar to begin analysis.")
        return
    
    # Document Statistics
    st.write("### 📈 Document Statistics")
    
    stats = st.session_state.pdf_stats
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        render_stat_card(
            str(st.session_state.pdf_pages),
            "Pages",
            "📄"
        )
    with col2:
        render_stat_card(
            str(stats.get('word_count', 0)),
            "Words",
            "📝"
        )
    with col3:
        render_stat_card(
            str(stats.get('sentence_count', 0)),
            "Sentences",
            "💬"
        )
    with col4:
        render_stat_card(
            f"{stats.get('avg_word_length', 0):.1f}",
            "Avg Word Length",
            "📏"
        )
    
    render_divider()
    
    # Document Content Preview
    st.write("### 📄 Document Preview")
    
    with st.expander("View Full Document", expanded=False):
        st.markdown(f"""
        <div class="text-content" style="max-height: 400px; overflow-y: auto;">
        {st.session_state.pdf_text[:2000]}...
        </div>
        """, unsafe_allow_html=True)
    
    # Key Information
    st.write("### 🔑 Key Information")
    
    key_info = {
        "File Name": st.session_state.pdf_filename,
        "Upload Time": st.session_state.upload_timestamp.strftime("%Y-%m-%d %H:%M:%S") if st.session_state.upload_timestamp else "N/A",
        # Use a safe default if summarization_model is not yet initialized
        "Model Used": st.session_state.get("summarization_model", "facebook/bart-large-cnn"),
        # Safe access to use_gpu with default False
        "GPU Enabled": "Yes" if st.session_state.get("use_gpu", False) else "No"
    }
    
    # Add timing information by analyzing performance monitor
    if st.session_state.upload_timestamp:
        current_time = datetime.now()
        time_since_upload = (current_time - st.session_state.upload_timestamp).total_seconds()
        
        if st.session_state.get("summary"):
            summary_time = monitor.get_average_duration('summarization')
            if summary_time:
                key_info["Summary Generation Time"] = f"{summary_time:.2f}s"
        
        if st.session_state.get("last_answer"):
            qa_time = monitor.get_average_duration('qa_processing')
            if qa_time:
                key_info["Q&A Processing Time"] = f"{qa_time:.2f}s"
        
        key_info["Total Time Since Upload"] = f"{time_since_upload:.2f}s"
    
    # Use the local helper to render key-value pairs instead of a ui_components attribute
    render_key_value_pairs(key_info)


@measure_time("summarization")
def render_summarization_tab():
    """Render summarization tab."""
    st.subheader("✨ Summarization")
    
    if not st.session_state.pdf_text:
        st.info("ℹ️ **No Document Loaded**\n\nUpload a PDF document from the sidebar to generate summaries.")
        return
    
    # Summary Length Selection
    col1, col2 = st.columns([3, 1])
    
    with col1:
        summary_length = st.selectbox(
            "Summary Length",
            ["Short (25-30% of original)", "Medium (35-40% of original)", "Long (45-50% of original)"],
            key="summary_length_select"
        )
    
    with col2:
        if st.button("🚀 Generate Summary", use_container_width=True):
            st.session_state.generate_summary = True
    
    # Generate Summary
    if st.session_state.get("generate_summary", False):
        try:
            with st.spinner("🤖 Generating summary with AI..."):
                # Get cached summarizer (avoids reloading model)
                summarizer = get_cached_summarizer(
                    model_name=st.session_state.summarization_model,
                    use_gpu=st.session_state.use_gpu
                )
                
                # Map length to ratio
                length_map = {
                    "Short (25-30% of original)": 0.3,
                    "Medium (35-40% of original)": 0.4,
                    "Long (45-50% of original)": 0.5
                }
                length_ratio = length_map.get(summary_length, 0.4)
                
                # Limit text size for performance on very large PDFs
                full_text = st.session_state.pdf_text
                max_chars = 20000
                text_to_summarize = full_text[:max_chars] if full_text and len(full_text) > max_chars else full_text

                # Generate summary on limited text
                summary = summarizer.summarize(
                    text_to_summarize,
                    length_ratio=length_ratio
                )
                
                # Store summary
                st.session_state.summary = summary
                st.session_state.generate_summary = False
            
            # Calculate timing from performance monitor and upload timestamp
            summary_time = monitor.get_average_duration('summarization')
            time_since_upload = None
            if st.session_state.upload_timestamp:
                time_since_upload = (datetime.now() - st.session_state.upload_timestamp).total_seconds()
            
            # Display Success with timing info
            timing_info = ""
            if summary_time:
                timing_info += f"**Generation Time:** {summary_time:.2f}s<br>"
            if time_since_upload:
                timing_info += f"**Time Since Upload:** {time_since_upload:.2f}s"
            
            ui_components.render_success_box(
                "Summary Generated",
                f"Your AI-powered summary is ready below." + (f"<br><br>{timing_info}" if timing_info else "")
            )
            
        except Exception as e:
            error_msg = str(e)
            logger.error(f"Summarization error: {error_msg}")

            # Auto-fallback: if GPU/CUDA fails, retry once on CPU
            cuda_error_patterns = ["CUDA error", "device-side assert", "Could not summarize any chunks"]
            is_cuda_error = any(pattern in error_msg for pattern in cuda_error_patterns)
            
            # Also fallback if we're using GPU and any error occurs (aggressive fallback)
            is_gpu_enabled = st.session_state.get('use_gpu', True)
            
            # Debug logging
            logger.warning(f"Error message detected: {error_msg}")
            logger.warning(f"CUDA error patterns matched: {is_cuda_error}")
            logger.warning(f"GPU was enabled: {is_gpu_enabled}")
            
            if is_cuda_error or (is_gpu_enabled and "summarize" in error_msg.lower()):
                logger.warning("CUDA error during summarization. Falling back to CPU and retrying.")
                try:
                    # Switch session to CPU and clear cached GPU summarizer
                    st.session_state.use_gpu = False
                    try:
                        get_cached_summarizer.clear()
                    except Exception:
                        # If cache clear fails, continue anyway
                        pass

                    with st.spinner("⚠️ GPU error detected, retrying on CPU..."):
                        summarizer_cpu = get_cached_summarizer(
                            model_name=st.session_state.summarization_model,
                            use_gpu=False
                        )

                        # Reuse same text and length ratio
                        full_text = st.session_state.pdf_text
                        max_chars = 20000
                        text_to_summarize = full_text[:max_chars] if full_text and len(full_text) > max_chars else full_text

                        summary_cpu = summarizer_cpu.summarize(
                            text_to_summarize,
                            length_ratio=length_ratio
                        )

                        st.session_state.summary = summary_cpu
                        st.session_state.generate_summary = False

                    ui_components.render_success_box(
                        "Summary Generated (CPU)",
                        "GPU failed, but the summary was generated on CPU."
                    )
                except Exception as cpu_e:
                    logger.error(f"CPU fallback summarization error: {cpu_e}")
                    ui_components.render_error_box(
                        "Summarization Error",
                        f"GPU failed and CPU fallback also failed: {cpu_e}"
                    )
            else:
                ui_components.render_error_box(
                    "Summarization Error",
                    f"Failed to generate summary: {error_msg}"
                )
    
    render_divider()
    
    # Display Summary
    if st.session_state.get("summary"):
        st.write("### 📋 Generated Summary")
        
        # Display timing information by analyzing performance monitor data
        if st.session_state.upload_timestamp:
            summary_time = monitor.get_average_duration('summarization')
            time_since_upload = (datetime.now() - st.session_state.upload_timestamp).total_seconds()
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("⏱️ Time Since Upload", f"{time_since_upload:.2f}s")
            with col2:
                st.metric("⚡ Summary Generation", f"{summary_time:.2f}s" if summary_time else "N/A")
            with col3:
                st.metric("📅 Upload Time", st.session_state.upload_timestamp.strftime("%H:%M:%S"))
        
        st.markdown(f"""
        <div class="text-content" style="max-height: 500px; overflow-y: auto;">
        {st.session_state.summary}
        </div>
        """, unsafe_allow_html=True)
        
        # Export Options
        st.write("### 📥 Export Summary")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            txt_export = ExportManager.export_summary(
                st.session_state.summary,
                format='txt'
            )
            st.download_button(
                label="📥 TXT",
                data=txt_export,
                file_name="summary.txt",
                use_container_width=True
            )
        
        with col2:
            md_export = ExportManager.export_summary(
                st.session_state.summary,
                format='md'
            )
            st.download_button(
                label="📥 Markdown",
                data=md_export,
                file_name="summary.md",
                use_container_width=True
            )
        
        with col3:
            json_export = ExportManager.export_summary(
                st.session_state.summary,
                format='json'
            )
            st.download_button(
                label="📥 JSON",
                data=json_export,
                file_name="summary.json",
                use_container_width=True
            )
        
        with col4:
            if st.button("📊 View Performance", use_container_width=True):
                st.info(f"⏱️ Generation Time: {monitor.get_average_duration('summarization'):.2f}s")


@measure_time("qa_processing")
def render_qa_tab():
    """Render Q&A tab."""
    st.subheader("❓ Question & Answer")
    
    if not st.session_state.pdf_text:
        st.info("ℹ️ **No Document Loaded**\n\nUpload a PDF document from the sidebar to ask questions.")
        return
    
    # Initialize Q&A Engine
    try:
        if not st.session_state.get("qa_engine"):
            with st.spinner("🔍 Preparing document for Q&A..."):
                # Get cached QA engine (avoids reloading model)
                qa_model = st.session_state.get("qa_model", "deepset/roberta-base-squad2")
                qa_engine = get_cached_qa_engine(
                    qa_model=qa_model, 
                    use_gpu=st.session_state.get("use_gpu", True)
                )
                # Limit text size for performance on very large PDFs
                full_text = st.session_state.pdf_text
                max_chars = 20000
                text_for_qa = full_text[:max_chars] if full_text and len(full_text) > max_chars else full_text

                qa_engine.prepare_document(text_for_qa)
                st.session_state.qa_engine = qa_engine
    except Exception as e:
        error_msg = str(e)
        logger.error(f"Q&A initialization error: {error_msg}")

        cuda_error_patterns = ["CUDA error", "device-side assert"]
        is_cuda_error = any(pattern in error_msg for pattern in cuda_error_patterns)
        is_gpu_enabled = st.session_state.get('use_gpu', True)
        
        if is_cuda_error or (is_gpu_enabled and "answer" in error_msg.lower()):
            logger.warning("CUDA error in Q&A init. Falling back to CPU.")
            try:
                st.session_state.use_gpu = False
                get_cached_qa_engine.clear()
                qa_engine = get_cached_qa_engine(qa_model=qa_model, use_gpu=False)
                # Limit text size for performance on very large PDFs
                full_text = st.session_state.pdf_text
                max_chars = 20000
                text_for_qa = full_text[:max_chars] if full_text and len(full_text) > max_chars else full_text
                qa_engine.prepare_document(text_for_qa)
                st.session_state.qa_engine = qa_engine
            except Exception as cpu_e:
                ui_components.render_error_box("Q&A Error", f"GPU and CPU failed: {cpu_e}")
                return
        else:
            ui_components.render_error_box("Q&A Error", f"Failed: {error_msg}")
            return
    
    # Question Input
    st.write("### 💭 Ask a Question")
    
    question = st.text_input(
        "Enter your question about the document:",
        placeholder="What is the main topic of this document?",
        key="qa_question"
    )
    
    col1, col2 = st.columns([4, 1])
    
    with col1:
        st.write("")  # Spacing
    
    with col2:
        if st.button("🔍 Find Answer", use_container_width=True):
            if question.strip():
                try:
                    with st.spinner("🤔 Searching for answer..."):
                        answer, confidence = st.session_state.qa_engine.answer_question(question)
                    
                    # Store in history
                    SessionManager.add_qa_to_history(question, answer, confidence)
                    st.session_state.last_answer = answer
                    st.session_state.last_confidence = confidence
                except Exception as e:
                    error_msg = str(e)
                    logger.error(f"Q&A error: {error_msg}")
    
                    cuda_error_patterns = ["CUDA error", "device-side assert", "Error processing question"]
                    is_cuda_error = any(pattern in error_msg for pattern in cuda_error_patterns)
                    is_gpu_enabled = st.session_state.get('use_gpu', True)
                    
                    # Debug logging
                    logger.warning(f"Q&A Error message detected: {error_msg}")
                    logger.warning(f"Q&A CUDA error patterns matched: {is_cuda_error}")
                    logger.warning(f"Q&A GPU was enabled: {is_gpu_enabled}")
    
                    if is_cuda_error or (is_gpu_enabled and ("answer" in error_msg.lower() or "question" in error_msg.lower())):
                        logger.warning("CUDA error in Q&A. Falling back to CPU.")
                        try:
                            st.session_state.use_gpu = False
                            get_cached_qa_engine.clear()
                            qa_engine = get_cached_qa_engine(qa_model=st.session_state.qa_model, use_gpu=False)
                            answer, confidence = qa_engine.answer_question(question)
                            
                            # Store in history
                            SessionManager.add_qa_to_history(question, answer, confidence)
                            st.session_state.last_answer = answer
                            st.session_state.last_confidence = confidence
                        except Exception as cpu_e:
                            ui_components.render_error_box("Q&A Error", f"GPU and CPU failed: {cpu_e}")
                    else:
                        ui_components.render_error_box("Q&A Error", f"Failed: {error_msg}")    
               
            else:
                st.warning("Please enter a question.")
    
    render_divider()
    
    # Display Answer
    if st.session_state.get("last_answer"):
        st.write("### 💬 Answer")
        
        # Display timing information by analyzing performance monitor data
        if st.session_state.upload_timestamp:
            qa_time = monitor.get_average_duration('qa_processing')
            time_since_upload = (datetime.now() - st.session_state.upload_timestamp).total_seconds()
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("⏱️ Time Since Upload", f"{time_since_upload:.2f}s")
            with col2:
                st.metric("⚡ Q&A Processing", f"{qa_time:.2f}s" if qa_time else "N/A")
            with col3:
                st.metric("📅 Upload Time", st.session_state.upload_timestamp.strftime("%H:%M:%S"))
        
        col1, col2, col3 = st.columns([3, 1, 1])
        
        with col1:
            st.markdown(f"""
            <div class="text-content">
            {st.session_state.last_answer}
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            confidence = st.session_state.get("last_confidence", 0)
            confidence_pct = int(confidence * 100) if isinstance(confidence, float) else 0
            st.metric("Confidence", f"{confidence_pct}%")
        
        with col3:
            if st.button("✓ Mark Useful", use_container_width=True):
                st.success("Thank you for your feedback!")
    
    render_divider()
    
    # Q&A History
    st.write("### 📚 Question History")
    
    if st.session_state.qa_history:
        for i, qa in enumerate(st.session_state.qa_history[-5:], 1):
            with st.expander(f"{i}. {qa['question'][:50]}..."):
                st.write(f"**Question:** {qa['question']}")
                st.write(f"**Answer:** {qa['answer']}")
                st.write(f"**Confidence:** {int(qa.get('confidence', 0) * 100)}%")
    else:
        st.info("No questions answered yet.")


def render_analytics_tab():
    """Render analytics and performance tab."""
    st.subheader("📊 Analytics & Performance")
    
    # Performance Metrics
    st.write("### ⏱️ Performance Metrics")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        pdf_time = monitor.get_average_duration('pdf_upload_processing')
        render_stat_card(
            f"{pdf_time:.2f}s" if pdf_time else "N/A",
            "PDF Processing",
            "📄"
        )
    
    with col2:
        sum_time = monitor.get_average_duration('summarization')
        render_stat_card(
            f"{sum_time:.2f}s" if sum_time else "N/A",
            "Summarization",
            "✨"
        )
    
    with col3:
        qa_time = monitor.get_average_duration('qa_processing')
        render_stat_card(
            f"{qa_time:.2f}s" if qa_time else "N/A",
            "Q&A Processing",
            "❓"
        )
    
    with col4:
        success_rate = monitor.get_success_rate('pdf_upload_processing')
        render_stat_card(
            f"{success_rate:.0f}%",
            "Success Rate",
            "✓"
        )
    
    render_divider()
    
    # Performance Summary
    st.write("### 📈 Detailed Performance")
    
    if st.button("Show Performance Summary"):
        with st.expander("Performance Details", expanded=True):
            summary = monitor.get_stats_summary()
            st.json(summary)
    
    # Session Statistics
    st.write("### 📋 Session Statistics")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        render_stat_card(
            str(len(st.session_state.get("qa_history", []))),
            "Questions Asked",
            "❓"
        )
    
    with col2:
        render_stat_card(
            "Yes" if st.session_state.get("summary") else "No",
            "Summary Generated",
            "📝"
        )
    
    with col3:
        render_stat_card(
            str(st.session_state.get("pdf_pages", 0)),
            "Document Pages",
            "📄"
        )


def render_settings_tab():
    """Render settings tab."""
    st.subheader("⚙️ Settings & Configuration")
    
    # GPU Information Section
    st.write("### 🎮 GPU Information")
    gpu_status = GPUHelper.check_gpu_availability()
    
    if gpu_status['available']:
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            render_stat_card(
                gpu_status['device_name'].split()[0] if gpu_status['device_name'] else "N/A",
                "GPU Model",
                "🎮"
            )
        with col2:
            render_stat_card(
                f"{gpu_status['memory_gb']} GB",
                "VRAM",
                "💾"
            )
        with col3:
            render_stat_card(
                str(gpu_status['device_count']),
                "GPU Count",
                "🔢"
            )
        with col4:
            render_stat_card(
                "Enabled" if st.session_state.get("use_gpu") else "Disabled",
                "GPU Usage",
                "⚡"
            )
        
        st.markdown(f"""
        <div style="
            background: linear-gradient(135deg, rgba(16, 185, 129, 0.1) 0%, rgba(16, 185, 129, 0.05) 100%);
            padding: 20px;
            border-radius: 12px;
            border-left: 4px solid #10b981;
            margin: 16px 0;
        ">
            <h4 style="color: #065f46; margin: 0 0 12px 0; font-weight: 700;">✓ GPU Ready</h4>
            <p style="color: #047857; margin: 0; font-size: 14px;">
                <strong>Device:</strong> {gpu_status['device_name']}<br>
                <strong>Memory:</strong> {gpu_status['memory_gb']} GB<br>
                <strong>CUDA Version:</strong> {gpu_status.get('cuda_version', 'N/A')}<br>
                <strong>Status:</strong> {'Active' if st.session_state.get("use_gpu") else 'Disabled in Settings'}
            </p>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div style="
            background: linear-gradient(135deg, rgba(245, 158, 11, 0.1) 0%, rgba(245, 158, 11, 0.05) 100%);
            padding: 20px;
            border-radius: 12px;
            border-left: 4px solid #f59e0b;
            margin: 16px 0;
        ">
            <h4 style="color: #92400e; margin: 0 0 12px 0; font-weight: 700;">⚠️ GPU Not Available</h4>
            <p style="color: #78350f; margin: 0; font-size: 14px;">
                {gpu_status.get('error', 'GPU not detected. The app will use CPU mode.')}<br><br>
                <strong>To enable GPU:</strong><br>
                1. Install CUDA-enabled PyTorch:<br>
                &nbsp;&nbsp;&nbsp;<code>pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118</code><br>
                2. Verify GPU detection:<br>
                &nbsp;&nbsp;&nbsp;<code>python -c "import torch; print(torch.cuda.is_available())"</code>
            </p>
        </div>
        """, unsafe_allow_html=True)
    
    st.write("### 🤖 Model Configuration")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Summarization Model**")
        st.info(st.session_state.get("summarization_model", "Not selected"))
    
    with col2:
        st.markdown("**GPU Acceleration**")
        gpu_enabled = st.session_state.get("use_gpu") and gpu_status['available']
        st.info("Enabled ✓" if gpu_enabled else "Disabled (GPU not available or disabled in settings)")
    
    st.write("### 📊 Application Information")
    
    # Get GPU status
    gpu_status = GPUHelper.check_gpu_availability()
    
    info_data = {
        "Version": "1.0.0",
        "Framework": "Streamlit",
        "ML Framework": "PyTorch + HuggingFace Transformers",
        "Python Version": sys.version.split()[0],
        "GPU": gpu_status['device_name'] if gpu_status['available'] else "Not Available",
        "GPU Memory": f"{gpu_status['memory_gb']} GB" if gpu_status['available'] else "N/A",
        "CUDA Version": gpu_status.get('cuda_version', 'N/A') if gpu_status['available'] else "N/A",
        "Session ID": str(st.session_state.get("session_id", "N/A"))[:8]
    }
    
    render_key_value_pairs(info_data)
    
    # GPU Verification Button
    st.write("### 🔍 GPU Verification")
    if st.button("Run GPU Check", use_container_width=True):
        with st.spinner("Checking GPU..."):
            gpu_status = GPUHelper.check_gpu_availability()
            if gpu_status['available']:
                st.success(f"✓ GPU Ready: {gpu_status['device_name']} ({gpu_status['memory_gb']} GB)")
            else:
                st.warning(f"⚠ GPU Not Available: {gpu_status.get('error', 'Unknown')}")
                st.info("Run `python check_gpu.py` for detailed diagnostics")
    
    st.write("### 📚 Documentation")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("[📖 User Guide](https://github.com)")
    
    with col2:
        st.markdown("[🔧 API Documentation](https://github.com)")
    
    with col3:
        st.markdown("[🐛 Report Issues](https://github.com)")


# ========== Main Application Entry ==========
def render_upload_section():
    """Render the document upload section."""
    st.markdown("### 📤 Upload Document")
    
    # Upload section in a card
    with st.container():
        st.markdown("""
        <style>
            .upload-container {
                background: rgba(255, 255, 255, 0.03);
                border-radius: 12px;
                padding: 2rem;
                margin: 1rem 0;
                border: 2px dashed rgba(59, 130, 246, 0.3);
                text-align: center;
                transition: all 0.3s ease;
            }
            .upload-container:hover {
                border-color: #3b82f6;
                background: rgba(59, 130, 246, 0.05);
            }
            .upload-icon {
                font-size: 2.5rem;
                margin-bottom: 1rem;
                color: #3b82f6;
            }
            .file-info {
                margin: 1rem 0;
                padding: 1rem;
                background: rgba(16, 185, 129, 0.1);
                border-radius: 8px;
                border-left: 4px solid #10b981;
            }
        </style>
        """, unsafe_allow_html=True)
        
        uploaded_file = st.file_uploader(
            "Drag and drop your PDF file here or click to browse",
            type=['pdf'],
            help="Upload a PDF document to analyze",
            key="file_uploader"
        )
        
        if uploaded_file:
            st.session_state.uploaded_file = uploaded_file
            st.markdown(f"""
            <div class="file-info">
                <div style="font-weight: 600; color: #10b981;">
                    ✓ {uploaded_file.name}
                </div>
                <div style="font-size: 0.9rem; color: #059669; margin-top: 0.25rem;">
                    Ready to analyze
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            # Process the uploaded file
            if st.button("Process Document", type="primary", use_container_width=True):
                with st.spinner("Processing document..."):
                    try:
                        handle_pdf_upload(
                            uploaded_file,
                            st.session_state.get("summarization_model", "facebook/bart-large-cnn"),
                            st.session_state.get("use_gpu", False)
                        )
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error processing document: {str(e)}")
        
        return uploaded_file


def render_model_settings():
    """Render model configuration settings."""
    st.write("### ⚙️ Model Configuration")
    
    with st.container():
        col1, col2 = st.columns(2)
        
        with col1:
            st.selectbox(
                "Summarization Model",
                ["facebook/bart-large-cnn", "google/pegasus-xsum", "t5-base"],
                key="summarization_model",
                help="Select the AI model for text summarization"
            )
            
            # Define summary length options to match ui_components.py
            SUMMARY_LENGTH_OPTIONS = ["Short (25-30%)", "Medium (35-40%)", "Long (45-50%)"]
            
            # Get current value from session state or use default
            current_value = st.session_state.get("summary_length", "Medium (35-40%)")
            
            # Ensure the current value is in the options
            if current_value not in SUMMARY_LENGTH_OPTIONS:
                current_value = "Medium (35-40%)"
            
            # Use a dedicated widget key to avoid old 'medium' values in widget state
            st.select_slider(
                "Summary Length",
                options=SUMMARY_LENGTH_OPTIONS,
                value=current_value,
                key="summary_length_slider",
                help="Choose the desired summary length"
            )

            # Keep canonical value in st.session_state.summary_length
            st.session_state.summary_length = st.session_state.get("summary_length_slider", current_value)
        
        with col2:
            st.selectbox(
                "Q&A Model",
                [
                    "deepset/roberta-base-squad2",
                    "distilbert-base-cased-distilled-squad",
                    "bert-large-uncased-whole-word-masking-finetuned-squad"
                ],
                key="qa_model",
                help="Select the AI model for question answering"
            )
            
            st.toggle(
                "GPU Acceleration",
                value=st.session_state.get("use_gpu", False),
                key="use_gpu",
                help="Enable GPU acceleration for faster processing"
            )


def render_system_status():
    """Render system status information."""
    st.write("### 💻 System Status")
    
    with st.container():
        gpu_status = GPUHelper.check_gpu_availability()
        col1, col2 = st.columns(2)
        
        with col1:
            if gpu_status['available'] and st.session_state.get("use_gpu", False):
                st.markdown("""
                <div style="background: rgba(16, 185, 129, 0.1);
                            padding: 1rem;
                            border-radius: 8px;
                            border-left: 4px solid #10b981;
                            margin: 0.5rem 0;">
                    <div style="font-weight: 700; color: #10b981;">
                        ✅ GPU Active
                    </div>
                    <div style="font-size: 0.9rem; margin-top: 0.5rem;">
                        <strong>{}</strong><br>
                        {} GB VRAM • CUDA: {}
                    </div>
                </div>
                """.format(
                    gpu_status.get('device_name', 'GPU'),
                    gpu_status.get('memory_gb', 'N/A'),
                    gpu_status.get('cuda_version', 'N/A')
                ), unsafe_allow_html=True)
            else:
                st.markdown("""
                <div style="background: rgba(245, 158, 11, 0.1);
                            padding: 1rem;
                            border-radius: 8px;
                            border-left: 4px solid #f59e0b;
                            margin: 0.5rem 0;">
                    <div style="font-weight: 700; color: #f59e0b;">
                        ⚠️ CPU Mode
                    </div>
                    <div style="font-size: 0.9rem; margin-top: 0.5rem;">
                        {}
                    </div>
                </div>
                """.format(gpu_status.get('error', 'GPU not available')), unsafe_allow_html=True)
        
        with col2:
            # Add any additional system information here
            st.markdown("""
            <div style="background: rgba(99, 102, 241, 0.1);
                        padding: 1rem;
                        border-radius: 8px;
                        border-left: 4px solid #6366f1;
                        margin: 0.5rem 0;">
                <div style="font-weight: 700; color: #6366f1;">
                    ℹ️ System Info
                </div>
                <div style="font-size: 0.85rem; margin-top: 0.5rem; line-height: 1.6;">
                    Python: {}<br>
                    Streamlit: {}<br>
                    Platform: {}
                </div>
            </div>
            """.format(
                sys.version.split()[0],
                st.__version__,
                sys.platform
            ), unsafe_allow_html=True)


def main():
    """Main application entry point."""
    # Initialize session state
    if 'initialized' not in st.session_state:
        st.session_state.initialized = True
        st.session_state.loading = False
        st.session_state.uploaded_file = None
        st.session_state.pdf_text = None
        st.session_state.pdf_chunks = None
        st.session_state.pdf_hash = None
        st.session_state.pdf_filename = None
        st.session_state.pdf_stats = None
        st.session_state.pdf_pages = 0
        st.session_state.summary = None
        st.session_state.qa_model = "deepset/roberta-base-squad2"
        st.session_state.summarization_model = "facebook/bart-large-cnn"
        st.session_state.use_gpu = False
        st.session_state.summary_length = "Medium (35-40%)"
    
    # Apply modern styles
    ui_components.apply_modern_styles()
    
    # Render main header
    render_main_header()
    
    # Render navigation tabs
    doc_tab, summary_tab, qa_tab, analytics_tab, settings_tab = ui_components.render_navigation()
    
    # Document Tab
    with doc_tab:
        st.write("## Document Analysis")
        uploaded_file = render_upload_section()
        
        if st.session_state.get('pdf_text'):
            render_document_analysis_tab()
    
    # Summary Tab
    with summary_tab:
        st.write("## Document Summary")
        if not st.session_state.get('pdf_text'):
            st.warning("Please upload and process a document in the Document tab first.")
        else:
            render_summarization_tab()
    
    # Q&A Tab
    with qa_tab:
        st.write("## Question & Answer")
        if not st.session_state.get('pdf_text'):
            st.warning("Please upload and process a document in the Document tab first.")
        else:
            render_qa_tab()
    
    # Analytics Tab
    with analytics_tab:
        st.write("## Analytics & Performance")
        if not st.session_state.get('pdf_text'):
            st.warning("Please upload and process a document in the Document tab first.")
        else:
            render_analytics_tab()
    
    # Settings Tab
    with settings_tab:
        st.write("## Application Settings")
        render_model_settings()
        st.markdown("---")
        render_system_status()
        
        # Add some space at the bottom
        st.markdown("<br><br>", unsafe_allow_html=True)
        
        # Version info
        st.markdown("""
        <div style="text-align: center; margin-top: 2rem; color: #6b7280; font-size: 0.85rem;">
            PDF Summarizer v1.0.0 • Powered by Streamlit
        </div>
        """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
