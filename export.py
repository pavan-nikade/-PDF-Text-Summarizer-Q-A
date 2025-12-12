"""
Advanced export functionality for summaries and Q&A results.
Supports multiple export formats: TXT, Markdown, JSON, CSV.
"""

import json
import csv
import logging
from typing import Dict, List, Optional
from datetime import datetime
from io import StringIO


logger = logging.getLogger(__name__)


class ExportManager:
    """Manages export of summaries and Q&A data in multiple formats."""
    
    SUPPORTED_FORMATS = ['txt', 'md', 'json', 'csv']
    
    @staticmethod
    def export_summary(summary: str, original_text: str = "", format: str = 'txt',
                      metadata: Optional[Dict] = None) -> str:
        """
        Export summary in specified format.
        
        Args:
            summary: Generated summary text
            original_text: Original document text (optional)
            format: Export format ('txt', 'md', 'json', 'csv')
            metadata: Additional metadata to include
            
        Returns:
            Formatted export string
        """
        if format == 'txt':
            return ExportManager._export_summary_txt(summary, original_text, metadata)
        elif format == 'md':
            return ExportManager._export_summary_md(summary, original_text, metadata)
        elif format == 'json':
            return ExportManager._export_summary_json(summary, original_text, metadata)
        else:
            raise ValueError(f"Unsupported format: {format}")
    
    @staticmethod
    def _export_summary_txt(summary: str, original_text: str = "", 
                           metadata: Optional[Dict] = None) -> str:
        """Export summary as plain text."""
        output = []
        
        # Header
        output.append("=" * 70)
        output.append("PDF SUMMARY EXPORT")
        output.append("=" * 70)
        output.append("")
        
        # Timestamp
        output.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        output.append("")
        
        # Metadata
        if metadata:
            output.append("DOCUMENT INFORMATION:")
            for key, value in metadata.items():
                output.append(f"  {key}: {value}")
            output.append("")
        
        # Summary
        output.append("SUMMARY:")
        output.append("-" * 70)
        output.append(summary)
        output.append("")
        
        # Original text (if provided)
        if original_text:
            output.append("ORIGINAL TEXT:")
            output.append("-" * 70)
            output.append(original_text[:1000] + ("..." if len(original_text) > 1000 else ""))
            output.append("")
        
        output.append("=" * 70)
        
        return "\n".join(output)
    
    @staticmethod
    def _export_summary_md(summary: str, original_text: str = "",
                          metadata: Optional[Dict] = None) -> str:
        """Export summary as Markdown."""
        output = []
        
        # Title
        output.append("# PDF Summary Export")
        output.append("")
        
        # Metadata
        if metadata:
            output.append("## Document Information")
            for key, value in metadata.items():
                output.append(f"- **{key}**: {value}")
            output.append("")
        
        # Summary
        output.append("## Summary")
        output.append(summary)
        output.append("")
        
        # Original text
        if original_text:
            output.append("## Original Text")
            output.append("```")
            output.append(original_text[:1000] + ("..." if len(original_text) > 1000 else ""))
            output.append("```")
            output.append("")
        
        # Footer
        output.append("---")
        output.append(f"*Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*")
        
        return "\n".join(output)
    
    @staticmethod
    def _export_summary_json(summary: str, original_text: str = "",
                            metadata: Optional[Dict] = None) -> str:
        """Export summary as JSON."""
        data = {
            'type': 'summary',
            'timestamp': datetime.now().isoformat(),
            'summary': summary,
            'metadata': metadata or {}
        }
        
        if original_text:
            data['original_text_preview'] = original_text[:500]
        
        return json.dumps(data, indent=2)
    
    @staticmethod
    def export_qa_history(qa_history: List[Dict], format: str = 'txt',
                         metadata: Optional[Dict] = None) -> str:
        """
        Export Q&A history in specified format.
        
        Args:
            qa_history: List of Q&A dictionaries
            format: Export format ('txt', 'md', 'json', 'csv')
            metadata: Additional metadata
            
        Returns:
            Formatted export string
        """
        if format == 'txt':
            return ExportManager._export_qa_txt(qa_history, metadata)
        elif format == 'md':
            return ExportManager._export_qa_md(qa_history, metadata)
        elif format == 'json':
            return ExportManager._export_qa_json(qa_history, metadata)
        elif format == 'csv':
            return ExportManager._export_qa_csv(qa_history, metadata)
        else:
            raise ValueError(f"Unsupported format: {format}")
    
    @staticmethod
    def _export_qa_txt(qa_history: List[Dict], metadata: Optional[Dict] = None) -> str:
        """Export Q&A as plain text."""
        output = []
        
        # Header
        output.append("=" * 70)
        output.append("Q&A CONVERSATION HISTORY")
        output.append("=" * 70)
        output.append("")
        
        # Metadata
        if metadata:
            output.append("DOCUMENT INFORMATION:")
            for key, value in metadata.items():
                output.append(f"  {key}: {value}")
            output.append("")
        
        # Q&A entries
        for idx, qa in enumerate(qa_history, 1):
            output.append(f"[Q{idx}] {qa.get('question', 'N/A')}")
            output.append(f"[A{idx}] {qa.get('answer', 'N/A')}")
            
            confidence = qa.get('confidence', 0)
            output.append(f"Confidence: {confidence*100:.1f}%")
            
            if 'timestamp' in qa:
                output.append(f"Time: {qa['timestamp']}")
            
            output.append("")
        
        output.append("=" * 70)
        output.append(f"Total Q&A Pairs: {len(qa_history)}")
        output.append("=" * 70)
        
        return "\n".join(output)
    
    @staticmethod
    def _export_qa_md(qa_history: List[Dict], metadata: Optional[Dict] = None) -> str:
        """Export Q&A as Markdown."""
        output = []
        
        output.append("# Q&A Conversation History")
        output.append("")
        
        if metadata:
            output.append("## Document Information")
            for key, value in metadata.items():
                output.append(f"- **{key}**: {value}")
            output.append("")
        
        output.append("## Questions and Answers")
        output.append("")
        
        for idx, qa in enumerate(qa_history, 1):
            output.append(f"### Q{idx}: {qa.get('question', 'N/A')}")
            output.append(qa.get('answer', 'N/A'))
            
            confidence = qa.get('confidence', 0)
            output.append(f"**Confidence**: {confidence*100:.1f}%")
            
            if 'timestamp' in qa:
                output.append(f"**Time**: {qa['timestamp']}")
            
            output.append("")
        
        output.append("---")
        output.append(f"*Total Q&A Pairs: {len(qa_history)}*")
        output.append(f"*Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*")
        
        return "\n".join(output)
    
    @staticmethod
    def _export_qa_json(qa_history: List[Dict], metadata: Optional[Dict] = None) -> str:
        """Export Q&A as JSON."""
        data = {
            'type': 'qa_history',
            'timestamp': datetime.now().isoformat(),
            'total_count': len(qa_history),
            'metadata': metadata or {},
            'qa_pairs': qa_history
        }
        
        return json.dumps(data, indent=2)
    
    @staticmethod
    def _export_qa_csv(qa_history: List[Dict], metadata: Optional[Dict] = None) -> str:
        """Export Q&A as CSV."""
        output = StringIO()
        
        if not qa_history:
            return ""
        
        # Get all possible field names
        fieldnames = ['index', 'question', 'answer', 'confidence', 'timestamp']
        
        writer = csv.DictWriter(output, fieldnames=fieldnames)
        writer.writeheader()
        
        for idx, qa in enumerate(qa_history, 1):
            row = {
                'index': idx,
                'question': qa.get('question', ''),
                'answer': qa.get('answer', ''),
                'confidence': f"{qa.get('confidence', 0)*100:.1f}%",
                'timestamp': qa.get('timestamp', '')
            }
            writer.writerow(row)
        
        return output.getvalue()
    
    @staticmethod
    def create_combined_report(summary: str, qa_history: List[Dict],
                              original_text: str = "", format: str = 'md',
                              metadata: Optional[Dict] = None) -> str:
        """
        Create a combined report with summary and Q&A history.
        
        Args:
            summary: Generated summary
            qa_history: List of Q&A pairs
            original_text: Original document text
            format: Export format
            metadata: Additional metadata
            
        Returns:
            Combined report string
        """
        if format == 'md':
            return ExportManager._create_combined_md(summary, qa_history, original_text, metadata)
        elif format == 'json':
            return ExportManager._create_combined_json(summary, qa_history, original_text, metadata)
        else:
            # Default to markdown
            return ExportManager._create_combined_md(summary, qa_history, original_text, metadata)
    
    @staticmethod
    def _create_combined_md(summary: str, qa_history: List[Dict],
                           original_text: str = "", metadata: Optional[Dict] = None) -> str:
        """Create combined Markdown report."""
        output = []
        
        output.append("# PDF Analysis Report")
        output.append("")
        output.append(f"**Generated**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        output.append("")
        
        if metadata:
            output.append("## Document Information")
            for key, value in metadata.items():
                output.append(f"- **{key}**: {value}")
            output.append("")
        
        output.append("## Summary")
        output.append(summary)
        output.append("")
        
        if qa_history:
            output.append("## Q&A Conversation")
            for idx, qa in enumerate(qa_history, 1):
                output.append(f"### Q{idx}: {qa.get('question', '')}")
                output.append(f"{qa.get('answer', '')}")
                output.append(f"*Confidence: {qa.get('confidence', 0)*100:.1f}%*")
                output.append("")
        
        output.append("---")
        output.append(f"*Report generated by PDF Summarizer & Q&A Generator*")
        
        return "\n".join(output)
    
    @staticmethod
    def _create_combined_json(summary: str, qa_history: List[Dict],
                             original_text: str = "", metadata: Optional[Dict] = None) -> str:
        """Create combined JSON report."""
        data = {
            'type': 'analysis_report',
            'timestamp': datetime.now().isoformat(),
            'metadata': metadata or {},
            'summary': summary,
            'qa_history': qa_history,
            'statistics': {
                'total_qa_pairs': len(qa_history),
                'average_confidence': sum(qa.get('confidence', 0) for qa in qa_history) / len(qa_history) if qa_history else 0
            }
        }
        
        return json.dumps(data, indent=2)


# Convenient export functions
def export_summary_txt(summary: str, original_text: str = "",
                      metadata: Optional[Dict] = None) -> str:
    """Quick export summary as TXT."""
    return ExportManager.export_summary(summary, original_text, 'txt', metadata)


def export_summary_md(summary: str, original_text: str = "",
                     metadata: Optional[Dict] = None) -> str:
    """Quick export summary as Markdown."""
    return ExportManager.export_summary(summary, original_text, 'md', metadata)


def export_qa_json(qa_history: List[Dict], metadata: Optional[Dict] = None) -> str:
    """Quick export Q&A as JSON."""
    return ExportManager.export_qa_history(qa_history, 'json', metadata)


def export_qa_csv(qa_history: List[Dict], metadata: Optional[Dict] = None) -> str:
    """Quick export Q&A as CSV."""
    return ExportManager.export_qa_history(qa_history, 'csv', metadata)
