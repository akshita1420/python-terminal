"""System monitoring command handlers for the sandbox terminal."""

import logging
import psutil
from typing import List

# Configure logger for system monitoring
sysmon_logger = logging.getLogger('sysmon_logger')
sysmon_logger.setLevel(logging.INFO)


def handle_cpu(state, args: List[str]) -> str:
    """
    Show CPU usage information.
    
    Args:
        state: Terminal state object (unused for system monitoring)
        args: Command arguments ("all" for per-core usage)
        
    Returns:
        String representation of CPU usage
    """
    sysmon_logger.info(f"CPU command started with args: {args}")
    
    if args and args[0].lower() == "all":
        # Show per-core CPU usage
        cpu_percentages = psutil.cpu_percent(interval=1, percpu=True)
        lines = []
        for i, cpu in enumerate(cpu_percentages):
            lines.append(f"CPU{i}: {cpu:5.1f}%")
        result = '\n'.join(lines)
        sysmon_logger.info(f"CPU command finished: per-core usage for {len(cpu_percentages)} cores")
        return result
    else:
        # Show overall CPU usage
        cpu_percent = psutil.cpu_percent(interval=1)
        result = f"CPU Usage: {cpu_percent:5.1f}%"
        sysmon_logger.info(f"CPU command finished: overall usage {cpu_percent:5.1f}%")
        return result


def handle_mem(state, args: List[str]) -> str:
    """
    Show memory usage information.
    
    Args:
        state: Terminal state object (unused for system monitoring)
        args: Command arguments (unused)
        
    Returns:
        String representation of memory usage
    """
    sysmon_logger.info(f"Memory command started with args: {args}")
    
    memory = psutil.virtual_memory()
    
    # Convert bytes to GB for readability
    total_gb = memory.total / (1024**3)
    used_gb = memory.used / (1024**3)
    available_gb = memory.available / (1024**3)
    
    lines = [
        f"Memory Usage:",
        f"  Total:     {total_gb:6.1f} GB",
        f"  Used:      {used_gb:6.1f} GB ({memory.percent:5.1f}%)",
        f"  Available: {available_gb:6.1f} GB"
    ]
    
    result = '\n'.join(lines)
    sysmon_logger.info(f"Memory command finished: {total_gb:.1f}GB total, {memory.percent:.1f}% used")
    return result


def handle_ps(state, args: List[str]) -> str:
    """
    Show running processes sorted by CPU usage.
    
    Args:
        state: Terminal state object (unused for system monitoring)
        args: Command arguments (unused)
        
    Returns:
        String representation of top processes
    """
    sysmon_logger.info(f"Process list command started with args: {args}")
    
    try:
        # Get all processes with their info
        processes = []
        for proc in psutil.process_iter(['pid', 'name', 'cpu_percent']):
            try:
                # Get CPU percentage over a short interval
                proc.cpu_percent()  # First call to initialize
                processes.append(proc)
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                # Skip processes we can't access
                continue
        
        # Wait a bit and get actual CPU percentages
        psutil.cpu_percent(interval=0.1)
        
        # Update CPU percentages and create process list
        process_list = []
        for proc in processes:
            try:
                info = proc.as_dict(['pid', 'name', 'cpu_percent'])
                cpu_percent = proc.cpu_percent()
                process_list.append({
                    'pid': info['pid'],
                    'name': info['name'] or 'Unknown',
                    'cpu_percent': cpu_percent
                })
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue
        
        # Sort by CPU usage (descending) and take top 5
        process_list.sort(key=lambda x: x['cpu_percent'], reverse=True)
        top_processes = process_list[:5]
        
        # Format output
        lines = ["Top 5 Processes (by CPU usage):", "PID      NAME                    CPU%"]
        lines.append("-" * 40)
        
        for proc in top_processes:
            name = proc['name'][:20]  # Truncate long names
            lines.append(f"{proc['pid']:<8} {name:<20} {proc['cpu_percent']:>5.1f}%")
        
        result = '\n'.join(lines)
        top_proc_name = top_processes[0]['name'] if top_processes else "none"
        sysmon_logger.info(f"Process list command finished: {len(top_processes)} processes, top: {top_proc_name}")
        return result
        
    except Exception as e:
        error_msg = f"Error getting process information: {e}"
        sysmon_logger.error(f"Process list command failed: {e}")
        return error_msg
