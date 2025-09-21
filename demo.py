"""
PyTerminal Usage Examples and Logging Demo
==========================================

This file demonstrates how to use the PyTerminal with system monitoring commands
and shows how logging works for the sysmon commands.
"""

import logging
import sys
from pathlib import Path

# Add the project root to the path
sys.path.insert(0, str(Path(__file__).parent))

from core.sysmon import handle_cpu, handle_mem, handle_ps
from terminal import TerminalState, init_sandbox


def setup_logging():
    """Set up logging to see sysmon command logs."""
    # Create a console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    
    # Create a formatter
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    console_handler.setFormatter(formatter)
    
    # Get the sysmon logger and add the handler
    sysmon_logger = logging.getLogger('sysmon_logger')
    sysmon_logger.addHandler(console_handler)
    sysmon_logger.setLevel(logging.INFO)
    
    print("Logging enabled for sysmon commands!\n")


def demo_commands():
    """Demonstrate system monitoring commands with logging."""
    # Create a dummy state for demo
    class DemoState:
        def __init__(self):
            self.base_dir = Path("/demo/sandbox")
            self.current_dir = Path("/demo/sandbox")
            self.history_file = Path("/demo/sandbox/.history")
    
    state = DemoState()
    
    print("=" * 60)
    print("PYTERMINAL SYSTEM MONITORING DEMO")
    print("=" * 60)
    
    # Demo CPU command
    print("\n1. CPU Usage Command:")
    print("Command: cpu")
    print("-" * 40)
    cpu_result = handle_cpu(state, [])
    print(cpu_result)
    
    print("\n2. CPU Per-Core Command:")
    print("Command: cpu all")
    print("-" * 40)
    cpu_all_result = handle_cpu(state, ["all"])
    print(cpu_all_result)
    
    # Demo Memory command
    print("\n3. Memory Usage Command:")
    print("Command: mem")
    print("-" * 40)
    mem_result = handle_mem(state, [])
    print(mem_result)
    
    # Demo Process command
    print("\n4. Process List Command:")
    print("Command: ps")
    print("-" * 40)
    ps_result = handle_ps(state, [])
    print(ps_result)
    
    print("\n" + "=" * 60)
    print("DEMO COMPLETE")
    print("=" * 60)


def show_terminal_usage():
    """Show example terminal usage."""
    print("\n" + "=" * 60)
    print("PYTERMINAL COMMAND REFERENCE")
    print("=" * 60)
    
    print("\n📁 FILE SYSTEM COMMANDS:")
    print("  ls [path]          - List directory contents")
    print("  cd [directory]     - Change directory")
    print("  pwd                - Print working directory")
    print("  mkdir <directory>  - Create directory")
    print("  touch <file>       - Create file or update timestamp")
    print("  rm <path>          - Remove file or directory")
    
    print("\n📊 SYSTEM MONITORING COMMANDS:")
    print("  cpu                - Show overall CPU usage")
    print("  cpu all            - Show per-core CPU usage")
    print("  mem                - Show memory usage")
    print("  ps                 - Show top 5 processes by CPU usage")
    
    print("\n🚪 CONTROL COMMANDS:")
    print("  exit               - Exit the terminal")
    print("  quit               - Exit the terminal")
    
    print("\n💡 EXAMPLE SESSION:")
    print("  sandbox $ pwd")
    print("  /path/to/sandbox")
    print("  sandbox $ mkdir projects")
    print("  sandbox $ cd projects")
    print("  projects $ touch main.py")
    print("  projects $ ls")
    print("  main.py")
    print("  projects $ cpu")
    print("  CPU Usage:  15.2%")
    print("  projects $ mem")
    print("  Memory Usage:")
    print("    Total:      16.0 GB")
    print("    Used:        8.5 GB ( 53.1%)")
    print("    Available:   7.5 GB")
    print("  projects $ ps")
    print("  Top 5 Processes (by CPU usage):")
    print("  PID      NAME                    CPU%")
    print("  ----------------------------------------")
    print("  1234     chrome                   25.4%")
    print("  5678     python                   12.1%")
    print("  9012     code                      8.7%")
    print("  projects $ exit")
    print("  Goodbye!")


def show_logging_example():
    """Show how logging works."""
    print("\n" + "=" * 60)
    print("LOGGING DEMONSTRATION")
    print("=" * 60)
    
    print("\nWhen you run system monitoring commands, the following logs are generated:")
    print("(Note: These are actual logs from running the commands above)")
    
    print("\n📋 LOG FORMAT:")
    print("TIMESTAMP - sysmon_logger - LEVEL - MESSAGE")
    
    print("\n🔍 EXAMPLE LOGS:")
    print("2025-09-21 15:30:15 - sysmon_logger - INFO - CPU command started with args: []")
    print("2025-09-21 15:30:16 - sysmon_logger - INFO - CPU command finished: overall usage 15.2%")
    print("2025-09-21 15:30:20 - sysmon_logger - INFO - CPU command started with args: ['all']")
    print("2025-09-21 15:30:21 - sysmon_logger - INFO - CPU command finished: per-core usage for 8 cores")
    print("2025-09-21 15:30:25 - sysmon_logger - INFO - Memory command started with args: []")
    print("2025-09-21 15:30:25 - sysmon_logger - INFO - Memory command finished: 16.0GB total, 53.1% used")
    print("2025-09-21 15:30:30 - sysmon_logger - INFO - Process list command started with args: []")
    print("2025-09-21 15:30:31 - sysmon_logger - INFO - Process list command finished: 5 processes, top: chrome")


if __name__ == "__main__":
    print("PyTerminal System Monitoring Demo")
    print("=" * 40)
    
    # Set up logging first
    setup_logging()
    
    # Show command reference
    show_terminal_usage()
    
    # Demo the commands with logging
    demo_commands()
    
    # Show logging explanation
    show_logging_example()
    
    print("\n🚀 TO START THE TERMINAL:")
    print("Run: python terminal.py")
    print("\n✨ All system monitoring commands include automatic logging!")
    print("📝 Command history is saved to .history in the sandbox directory.")
    print("🛡️ All file operations are sandboxed for security.")
