"""
Performance monitoring and metrics tracking.
Tracks execution times, memory usage, and performance metrics.
"""

import time
import logging
from typing import Dict, List, Optional, Callable
from datetime import datetime, timedelta
from functools import wraps
from dataclasses import dataclass, field


logger = logging.getLogger(__name__)


@dataclass
class PerformanceMetric:
    """Stores a performance metric."""
    name: str
    duration: float  # in seconds
    timestamp: datetime = field(default_factory=datetime.now)
    success: bool = True
    error_message: Optional[str] = None
    
    def __str__(self) -> str:
        status = "✓" if self.success else "✗"
        return f"{status} {self.name}: {self.duration:.2f}s"


class PerformanceMonitor:
    """Monitors and tracks performance metrics."""
    
    def __init__(self, max_history: int = 100):
        """Initialize performance monitor."""
        self.metrics: List[PerformanceMetric] = []
        self.max_history = max_history
        self.active_timers: Dict[str, float] = {}
    
    def start_timer(self, name: str) -> None:
        """Start a named timer."""
        self.active_timers[name] = time.time()
        logger.debug(f"Started timer: {name}")
    
    def end_timer(self, name: str, success: bool = True, error_msg: Optional[str] = None) -> float:
        """End a named timer and record metric."""
        if name not in self.active_timers:
            logger.warning(f"Timer {name} was not started")
            return 0.0
        
        duration = time.time() - self.active_timers[name]
        del self.active_timers[name]
        
        metric = PerformanceMetric(
            name=name,
            duration=duration,
            success=success,
            error_message=error_msg
        )
        
        self.metrics.append(metric)
        
        # Keep only max_history metrics
        if len(self.metrics) > self.max_history:
            self.metrics = self.metrics[-self.max_history:]
        
        logger.debug(f"Ended timer: {metric}")
        return duration
    
    def record_metric(self, name: str, duration: float, success: bool = True, 
                     error_msg: Optional[str] = None) -> None:
        """Manually record a metric."""
        metric = PerformanceMetric(
            name=name,
            duration=duration,
            success=success,
            error_message=error_msg
        )
        
        self.metrics.append(metric)
        
        if len(self.metrics) > self.max_history:
            self.metrics = self.metrics[-self.max_history:]
        
        logger.debug(f"Recorded metric: {metric}")
    
    def get_metrics(self, name: Optional[str] = None) -> List[PerformanceMetric]:
        """Get metrics, optionally filtered by name."""
        if name:
            return [m for m in self.metrics if m.name == name]
        return self.metrics
    
    def get_average_duration(self, name: str) -> float:
        """Get average duration for a metric name."""
        metrics = self.get_metrics(name)
        if not metrics:
            return 0.0
        successful = [m.duration for m in metrics if m.success]
        return sum(successful) / len(successful) if successful else 0.0
    
    def get_success_rate(self, name: Optional[str] = None) -> float:
        """Get success rate (0.0 to 1.0)."""
        metrics = self.get_metrics(name)
        if not metrics:
            return 0.0
        successful = sum(1 for m in metrics if m.success)
        return successful / len(metrics)
    
    def get_stats_summary(self) -> Dict[str, Dict]:
        """Get summary statistics for all metrics."""
        summary = {}
        metric_names = set(m.name for m in self.metrics)
        
        for name in metric_names:
            metrics = self.get_metrics(name)
            durations = [m.duration for m in metrics if m.success]
            
            summary[name] = {
                'count': len(metrics),
                'successful': sum(1 for m in metrics if m.success),
                'failed': sum(1 for m in metrics if not m.success),
                'avg_duration': sum(durations) / len(durations) if durations else 0.0,
                'min_duration': min(durations) if durations else 0.0,
                'max_duration': max(durations) if durations else 0.0,
                'success_rate': self.get_success_rate(name)
            }
        
        return summary
    
    def print_summary(self) -> None:
        """Print performance summary."""
        summary = self.get_stats_summary()
        
        logger.info("=" * 70)
        logger.info("PERFORMANCE SUMMARY")
        logger.info("=" * 70)
        
        for name, stats in summary.items():
            logger.info(f"\n{name}:")
            logger.info(f"  Total: {stats['count']} | Success: {stats['successful']} | Failed: {stats['failed']}")
            logger.info(f"  Avg: {stats['avg_duration']:.3f}s | Min: {stats['min_duration']:.3f}s | Max: {stats['max_duration']:.3f}s")
            logger.info(f"  Success Rate: {stats['success_rate']*100:.1f}%")
        
        logger.info("=" * 70)
    
    def clear(self) -> None:
        """Clear all metrics."""
        self.metrics.clear()
        self.active_timers.clear()
        logger.debug("Performance metrics cleared")


def measure_time(name: Optional[str] = None):
    """Decorator to measure function execution time."""
    def decorator(func: Callable):
        metric_name = name or func.__name__
        
        @wraps(func)
        def wrapper(*args, **kwargs):
            monitor = get_performance_monitor()
            monitor.start_timer(metric_name)
            
            try:
                result = func(*args, **kwargs)
                monitor.end_timer(metric_name, success=True)
                return result
            except Exception as e:
                monitor.end_timer(metric_name, success=False, error_msg=str(e))
                raise
        
        return wrapper
    
    return decorator


# Global performance monitor instance
_performance_monitor: Optional[PerformanceMonitor] = None


def get_performance_monitor() -> PerformanceMonitor:
    """Get or create global performance monitor."""
    global _performance_monitor
    if _performance_monitor is None:
        _performance_monitor = PerformanceMonitor()
    return _performance_monitor


def reset_performance_monitor() -> None:
    """Reset global performance monitor."""
    global _performance_monitor
    if _performance_monitor:
        _performance_monitor.clear()
