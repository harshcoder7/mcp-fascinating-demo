"""System statistics monitoring tool for MCP demo."""
import psutil
import platform
from typing import Dict, List
from datetime import datetime


def get_system_stats(metrics: List[str] = None) -> Dict:
    """
    Get real-time system statistics.

    Args:
        metrics: List of metrics to retrieve. Options: "cpu", "memory", "disk", "network", "all"
                If None or empty, returns all metrics.

    Returns:
        Dictionary with requested system statistics
    """
    if not metrics or "all" in metrics:
        metrics = ["cpu", "memory", "disk", "network", "system"]

    result = {
        "timestamp": datetime.now().isoformat(),
        "metrics": {},
    }

    # CPU metrics
    if "cpu" in metrics:
        cpu_percent = psutil.cpu_percent(interval=0.1)
        cpu_count = psutil.cpu_count(logical=True)
        cpu_count_physical = psutil.cpu_count(logical=False)

        result["metrics"]["cpu"] = {
            "usage_percent": cpu_percent,
            "count_logical": cpu_count,
            "count_physical": cpu_count_physical,
            "per_cpu_percent": psutil.cpu_percent(interval=0.1, percpu=True),
            "status": _get_status_label(cpu_percent, "cpu"),
        }

    # Memory metrics
    if "memory" in metrics:
        mem = psutil.virtual_memory()
        swap = psutil.swap_memory()

        result["metrics"]["memory"] = {
            "total_gb": round(mem.total / (1024**3), 2),
            "available_gb": round(mem.available / (1024**3), 2),
            "used_gb": round(mem.used / (1024**3), 2),
            "percent": mem.percent,
            "status": _get_status_label(mem.percent, "memory"),
            "swap_total_gb": round(swap.total / (1024**3), 2),
            "swap_used_gb": round(swap.used / (1024**3), 2),
            "swap_percent": swap.percent,
        }

    # Disk metrics
    if "disk" in metrics:
        disk = psutil.disk_usage('/')
        disk_io = psutil.disk_io_counters()

        result["metrics"]["disk"] = {
            "total_gb": round(disk.total / (1024**3), 2),
            "used_gb": round(disk.used / (1024**3), 2),
            "free_gb": round(disk.free / (1024**3), 2),
            "percent": disk.percent,
            "status": _get_status_label(disk.percent, "disk"),
        }

        if disk_io:
            result["metrics"]["disk"]["io"] = {
                "read_mb": round(disk_io.read_bytes / (1024**2), 2),
                "write_mb": round(disk_io.write_bytes / (1024**2), 2),
                "read_count": disk_io.read_count,
                "write_count": disk_io.write_count,
            }

    # Network metrics
    if "network" in metrics:
        net_io = psutil.net_io_counters()

        result["metrics"]["network"] = {
            "bytes_sent_mb": round(net_io.bytes_sent / (1024**2), 2),
            "bytes_recv_mb": round(net_io.bytes_recv / (1024**2), 2),
            "packets_sent": net_io.packets_sent,
            "packets_recv": net_io.packets_recv,
            "errors_in": net_io.errin,
            "errors_out": net_io.errout,
            "drops_in": net_io.dropin,
            "drops_out": net_io.dropout,
        }

    # System info
    if "system" in metrics:
        boot_time = datetime.fromtimestamp(psutil.boot_time())
        uptime = datetime.now() - boot_time

        result["metrics"]["system"] = {
            "platform": platform.system(),
            "platform_release": platform.release(),
            "platform_version": platform.version(),
            "architecture": platform.machine(),
            "processor": platform.processor(),
            "python_version": platform.python_version(),
            "boot_time": boot_time.isoformat(),
            "uptime_hours": round(uptime.total_seconds() / 3600, 2),
        }

    return result


def _get_status_label(percent: float, metric_type: str) -> str:
    """Get a status label based on percentage."""
    if metric_type == "cpu":
        if percent < 30:
            return "😊 Low"
        elif percent < 70:
            return "😐 Normal"
        else:
            return "😰 High"
    elif metric_type in ["memory", "disk"]:
        if percent < 50:
            return "✅ Good"
        elif percent < 80:
            return "⚠️ Moderate"
        else:
            return "🔴 Critical"
    else:
        return "N/A"
