# Advanced Features & Enhancements Guide

## 🚀 New Features Added

This document describes the new advanced features added to enhance the PDF Summarizer & Q&A Generator application.

---

## 1. Environment Variables Configuration

### Overview
The application now supports configuration via environment variables, allowing easy customization without code changes.

### Setup

**Step 1: Create .env file**
```bash
cp .env.example .env
```

**Step 2: Customize settings**
Edit `.env` to adjust:
- Model selection
- File size limits
- Timeout settings
- Feature flags
- Logging configuration
- Performance settings

### Example .env Configuration
```env
# Models
SUMMARIZATION_MODEL=facebook/bart-large-cnn
QA_MODEL=deepset/roberta-base-squad2

# Settings
MAX_FILE_SIZE_MB=20
SUMMARIZATION_TIMEOUT=90
USE_GPU=true

# Features
ENABLE_QA=true
ENABLE_DOWNLOAD=true
ENABLE_HISTORY=true

# Logging
LOG_LEVEL=INFO
LOG_FILE=logs/app.log
```

### Benefits
✅ No code changes needed  
✅ Easy deployment customization  
✅ Secure handling of sensitive data  
✅ Environment-specific configurations  

---

## 2. Performance Monitoring

### Overview
Built-in performance monitoring tracks execution times and success rates for all operations.

### Usage

**Basic Timing**
```python
from utils.performance import get_performance_monitor

monitor = get_performance_monitor()

# Time an operation
monitor.start_timer('my_operation')
# ... do work ...
duration = monitor.end_timer('my_operation')

print(f"Operation took {duration:.2f} seconds")
```

**Decorator-based Timing**
```python
from utils.performance import measure_time

@measure_time('pdf_processing')
def process_pdf(file):
    # Processing code
    pass
```

**Performance Statistics**
```python
monitor = get_performance_monitor()

# Get average time
avg = monitor.get_average_duration('pdf_processing')

# Get success rate
success_rate = monitor.get_success_rate('summarization')

# Get full summary
stats = monitor.get_stats_summary()
monitor.print_summary()
```

### Output Example
```
======================================================================
PERFORMANCE SUMMARY
======================================================================

pdf_extraction:
  Total: 5 | Success: 5 | Failed: 0
  Avg: 2.345s | Min: 2.123s | Max: 2.567s
  Success Rate: 100.0%

summarization:
  Total: 3 | Success: 3 | Failed: 0
  Avg: 15.678s | Min: 12.456s | Max: 18.234s
  Success Rate: 100.0%
======================================================================
```

---

## 3. Advanced Export Functionality

### Overview
Multiple export formats for summaries, Q&A history, and combined reports.

### Supported Formats

#### Summary Exports
- **TXT** - Plain text with formatting
- **Markdown** - Formatted markdown document
- **JSON** - Structured JSON data

#### Q&A History Exports
- **TXT** - Readable text format
- **Markdown** - Formatted markdown
- **JSON** - Structured JSON
- **CSV** - Spreadsheet compatible

#### Combined Reports
- **Markdown** - Full report with summary and Q&A
- **JSON** - Complete structured report

### Usage Examples

**Export Summary**
```python
from utils.export import ExportManager

# Export as TXT
txt_content = ExportManager.export_summary(
    summary=summary_text,
    original_text=original_text,
    format='txt',
    metadata={'title': 'My Document', 'pages': 25}
)

# Export as Markdown
md_content = ExportManager.export_summary(
    summary=summary_text,
    format='md'
)

# Export as JSON
json_content = ExportManager.export_summary(
    summary=summary_text,
    format='json'
)
```

**Export Q&A History**
```python
# Export as CSV
csv_content = ExportManager.export_qa_history(
    qa_history=qa_list,
    format='csv'
)

# Export as JSON
json_content = ExportManager.export_qa_history(
    qa_history=qa_list,
    format='json'
)
```

**Create Combined Report**
```python
# Create comprehensive report
report = ExportManager.create_combined_report(
    summary=summary_text,
    qa_history=qa_list,
    original_text=original_text,
    format='md',
    metadata={'title': 'Analysis Report'}
)

# Save to file
with open('report.md', 'w') as f:
    f.write(report)
```

**Quick Export Functions**
```python
from utils.export import (
    export_summary_txt,
    export_summary_md,
    export_qa_json,
    export_qa_csv
)

# Quick exports
txt = export_summary_txt(summary)
md = export_summary_md(summary)
json_data = export_qa_json(qa_history)
csv_data = export_qa_csv(qa_history)
```

---

## 4. Enhanced Configuration Module

### Overview
New `config_enhanced.py` provides environment variable support while maintaining backward compatibility.

### Key Features

**Environment Variable Support**
```python
from config_enhanced import EnvConfig

# All settings loaded from .env or environment
print(EnvConfig.MAX_FILE_SIZE_MB)  # From .env
print(EnvConfig.SUMMARIZATION_MODEL)  # From .env
print(EnvConfig.USE_GPU)  # From .env
```

**Configuration Validation**
```python
from config_enhanced import EnvConfig

# Validate all settings
if EnvConfig.validate():
    print("Configuration is valid!")
else:
    print("Configuration validation failed!")
```

**Configuration Logging**
```python
# Log current configuration
EnvConfig.log_config()

# Get model info
model_info = EnvConfig.get_model_info()
print(f"Using model: {model_info['summarization_model']}")
print(f"GPU available: {model_info['use_gpu']}")
```

**Backward Compatibility**
```python
# Original Config class still works
from config import Config

# All settings available
print(Config.MAX_FILE_SIZE_MB)
print(Config.DEFAULT_SUMMARY_MODEL)
```

---

## 5. API Documentation

### Overview
Comprehensive API documentation available in `API_DOCUMENTATION.py`.

### Accessing Documentation

**View in Python**
```python
from API_DOCUMENTATION import print_api_docs

print_api_docs()
```

**What's Documented**
- ✅ PDF Processor API
- ✅ Summarizer API
- ✅ Q&A Engine API
- ✅ Helpers API
- ✅ Export API
- ✅ Performance Monitoring API
- ✅ Configuration API
- ✅ Usage Examples
- ✅ Error Handling
- ✅ Troubleshooting

---

## 6. Logging Configuration

### Overview
Enhanced logging with file support and configurable log levels.

### Configuration

Via environment variables:
```env
LOG_LEVEL=DEBUG
LOG_FILE=logs/app.log
```

Via code:
```python
import logging
from config_enhanced import logger

# Use logger throughout application
logger.info("Processing PDF...")
logger.warning("Large file detected")
logger.error("Processing failed")
logger.debug("Detailed debug information")
```

### Log Levels
- `DEBUG` - Detailed debug information
- `INFO` - General informational messages
- `WARNING` - Warning messages
- `ERROR` - Error messages
- `CRITICAL` - Critical errors

---

## 7. Feature Flags

### Overview
Control features via environment variables without code changes.

### Available Flags

```env
# Enable/disable Q&A feature
ENABLE_QA=true

# Enable/disable download functionality
ENABLE_DOWNLOAD=true

# Enable/disable conversation history
ENABLE_HISTORY=true

# Show model information in UI
SHOW_MODEL_INFO=false

# Allow multiple PDF uploads (future)
ALLOW_MULTIPLE_PDFS=false
```

### Usage in Code
```python
from config_enhanced import EnvConfig

if EnvConfig.ENABLE_QA:
    # Initialize Q&A engine
    qa_engine = QAEngine()
    
if EnvConfig.ENABLE_DOWNLOAD:
    # Show download button
    st.download_button(...)
```

---

## Integration Examples

### Example 1: Using Environment-based Configuration

```python
from config_enhanced import EnvConfig
from utils import PDFProcessor, Summarizer

# Load configuration
EnvConfig.log_config()

# Create summarizer with configured model
summarizer = Summarizer(model_name=EnvConfig.SUMMARIZATION_MODEL)

# Process PDF
text, pages = PDFProcessor.extract_text(file)
summary = summarizer.summarize(text, length='medium')
```

### Example 2: Performance Monitoring with Export

```python
from utils.performance import get_performance_monitor
from utils.export import ExportManager

monitor = get_performance_monitor()

# Monitor summarization
monitor.start_timer('summarization')
summary = summarizer.summarize(text)
monitor.end_timer('summarization')

# Export with metrics
metadata = {
    'processing_time': monitor.get_average_duration('summarization'),
    'success_rate': monitor.get_success_rate('summarization')
}

report = ExportManager.export_summary(summary, format='md', metadata=metadata)
```

### Example 3: Conditional Features

```python
from config_enhanced import EnvConfig
from utils.export import ExportManager

if EnvConfig.ENABLE_DOWNLOAD:
    # Export in multiple formats
    txt = ExportManager.export_summary(summary, format='txt')
    md = ExportManager.export_summary(summary, format='md')
    json_data = ExportManager.export_summary(summary, format='json')
    
if EnvConfig.ENABLE_QA:
    # Initialize Q&A
    qa_engine = QAEngine()
    qa_engine.prepare_document(text)
    
if EnvConfig.ENABLE_HISTORY:
    # Track conversation history
    SessionManager.add_qa_to_history(question, answer, confidence)
```

---

## Performance Optimization Tips

### 1. Use Smaller Models for Speed
```env
SUMMARIZATION_MODEL=t5-small
QA_MODEL=distilbert-base-cased-distilled-squad
```

### 2. Enable GPU
```env
USE_GPU=true
```

### 3. Adjust Timeouts
```env
SUMMARIZATION_TIMEOUT=120
QA_TIMEOUT=60
PDF_EXTRACTION_TIMEOUT=45
```

### 4. Monitor Performance
```python
from utils.performance import get_performance_monitor

monitor = get_performance_monitor()
monitor.print_summary()
```

---

## Troubleshooting

### Configuration Issues

**Issue**: Environment variables not loading
**Solution**: Ensure .env file is in project root and properly formatted

**Issue**: Settings not updating
**Solution**: Restart application after changing .env file

**Issue**: Invalid configuration values
**Solution**: Check EnvConfig.validate() output for details

### Performance Issues

**Issue**: Slow processing
**Solution**: 
- Enable GPU: `USE_GPU=true`
- Use smaller model: `SUMMARIZATION_MODEL=t5-small`
- Check monitor.print_summary() for bottlenecks

**Issue**: Out of memory
**Solution**:
- Use smaller model or CPU
- Reduce `MAX_CHUNK_SIZE`
- Restart application

---

## Next Steps

1. **Copy .env.example to .env** and customize settings
2. **Explore API Documentation** with `API_DOCUMENTATION.print_api_docs()`
3. **Monitor Performance** with `get_performance_monitor()`
4. **Export Results** in multiple formats with `ExportManager`
5. **Fine-tune Configuration** based on your needs

---

For more help, see:
- README.md - Complete project guide
- INSTALLATION_GUIDE.md - Detailed setup
- QUICKSTART.md - Quick start guide
- API_DOCUMENTATION.py - Comprehensive API reference
