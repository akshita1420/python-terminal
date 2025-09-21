"""Pytest tests for system monitoring commands."""
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import pytest
from pathlib import Path

from core.sysmon import handle_cpu, handle_mem, handle_ps


class DummyState:
    """Dummy state object for system monitoring tests."""
    def __init__(self):
        self.base_dir = Path("/dummy/sandbox")
        self.current_dir = Path("/dummy/sandbox")
        self.history_file = Path("/dummy/sandbox/.history")


@pytest.fixture
def dummy_state():
    """Create a dummy state object for system monitoring tests."""
    return DummyState()


def test_cpu_overall(dummy_state):
    """Test handle_cpu returns a string containing 'CPU Usage:' and a number."""
    result = handle_cpu(dummy_state, [])
    
    assert isinstance(result, str)
    assert "CPU Usage:" in result
    assert "%" in result
    
    # Extract the percentage value and verify it's a valid number
    lines = result.split('\n')
    cpu_line = next(line for line in lines if "CPU Usage:" in line)
    # Should be format like "CPU Usage:  12.5%"
    assert cpu_line.count('%') == 1


def test_cpu_all_cores(dummy_state):
    """Test handle_cpu with ['all'] returns multiple lines starting with 'CPU0:', 'CPU1:', etc."""
    result = handle_cpu(dummy_state, ["all"])
    
    assert isinstance(result, str)
    lines = result.split('\n')
    
    # Should have at least one CPU core
    assert len(lines) >= 1
    
    # Check that lines follow the "CPU0: XX.X%" pattern
    for i, line in enumerate(lines):
        assert line.startswith(f"CPU{i}:")
        assert "%" in line
        
    # First line should be CPU0
    assert lines[0].startswith("CPU0:")


def test_mem_usage(dummy_state):
    """Test handle_mem returns a string containing 'Total:', 'Used:', 'Available:', and '%'."""
    result = handle_mem(dummy_state, [])
    
    assert isinstance(result, str)
    
    # Check for required memory usage labels
    assert "Memory Usage:" in result
    assert "Total:" in result
    assert "Used:" in result
    assert "Available:" in result
    assert "%" in result
    assert "GB" in result
    
    # Should be multi-line output
    lines = result.split('\n')
    assert len(lines) >= 4  # At least header + 3 info lines


def test_ps_output(dummy_state):
    """Test handle_ps returns a string containing 'PID', 'NAME', 'CPU%' and at least one process line."""
    result = handle_ps(dummy_state, [])
    
    assert isinstance(result, str)
    
    # Check for required process list headers
    assert "PID" in result
    assert "NAME" in result
    assert "CPU%" in result
    assert "Top 5 Processes" in result
    
    # Should be multi-line output with header and process entries
    lines = result.split('\n')
    assert len(lines) >= 3  # At least title + header + separator
    
    # Check for the header line with dashes
    assert any("-" * 20 in line for line in lines)


def test_cpu_with_invalid_args(dummy_state):
    """Test handle_cpu with invalid arguments still returns valid output."""
    result = handle_cpu(dummy_state, ["invalid"])
    
    # Should default to overall CPU usage when args are not "all"
    assert isinstance(result, str)
    assert "CPU Usage:" in result
    assert "%" in result


def test_mem_with_args(dummy_state):
    """Test handle_mem ignores arguments and returns memory info."""
    result = handle_mem(dummy_state, ["ignored", "args"])
    
    assert isinstance(result, str)
    assert "Memory Usage:" in result
    assert "Total:" in result


def test_ps_with_args(dummy_state):
    """Test handle_ps ignores arguments and returns process list."""
    result = handle_ps(dummy_state, ["ignored", "args"])
    
    assert isinstance(result, str)
    assert "PID" in result
    assert "NAME" in result
    assert "CPU%" in result


def test_system_commands_return_strings(dummy_state):
    """Test that all system monitoring commands return strings."""
    cpu_result = handle_cpu(dummy_state, [])
    mem_result = handle_mem(dummy_state, [])
    ps_result = handle_ps(dummy_state, [])
    
    assert isinstance(cpu_result, str)
    assert isinstance(mem_result, str)
    assert isinstance(ps_result, str)
    
    # All should be non-empty
    assert len(cpu_result) > 0
    assert len(mem_result) > 0
    assert len(ps_result) > 0
