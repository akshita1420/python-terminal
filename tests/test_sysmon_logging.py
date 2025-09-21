"""Pytest tests for system monitoring command logging."""
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import pytest
import logging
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


def test_cpu_logging_no_args(dummy_state, caplog):
    """Test that CPU command logs start and finish messages with no arguments."""
    with caplog.at_level(logging.INFO, logger='sysmon_logger'):
        result = handle_cpu(dummy_state, [])
    
    # Check that we have log records
    assert len(caplog.records) >= 2
    
    # Check start message
    start_record = caplog.records[0]
    assert start_record.levelname == 'INFO'
    assert "CPU command started with args: []" in start_record.message
    
    # Check finish message
    finish_record = caplog.records[1]
    assert finish_record.levelname == 'INFO'
    assert "CPU command finished: overall usage" in finish_record.message
    assert "%" in finish_record.message
    
    # Ensure no error logs
    error_logs = [record for record in caplog.records if record.levelname == 'ERROR']
    assert len(error_logs) == 0
    
    # Verify result is still returned correctly
    assert isinstance(result, str)
    assert "CPU Usage:" in result


def test_cpu_logging_with_all_arg(dummy_state, caplog):
    """Test that CPU command logs start and finish messages with 'all' argument."""
    with caplog.at_level(logging.INFO, logger='sysmon_logger'):
        result = handle_cpu(dummy_state, ["all"])
    
    # Check that we have log records
    assert len(caplog.records) >= 2
    
    # Check start message
    start_record = caplog.records[0]
    assert start_record.levelname == 'INFO'
    assert "CPU command started with args: ['all']" in start_record.message
    
    # Check finish message
    finish_record = caplog.records[1]
    assert finish_record.levelname == 'INFO'
    assert "CPU command finished: per-core usage for" in finish_record.message
    assert "cores" in finish_record.message
    
    # Ensure no error logs
    error_logs = [record for record in caplog.records if record.levelname == 'ERROR']
    assert len(error_logs) == 0
    
    # Verify result is still returned correctly
    assert isinstance(result, str)
    assert "CPU0:" in result


def test_mem_logging(dummy_state, caplog):
    """Test that memory command logs start and finish messages."""
    with caplog.at_level(logging.INFO, logger='sysmon_logger'):
        result = handle_mem(dummy_state, [])
    
    # Check that we have log records
    assert len(caplog.records) >= 2
    
    # Check start message
    start_record = caplog.records[0]
    assert start_record.levelname == 'INFO'
    assert "Memory command started with args: []" in start_record.message
    
    # Check finish message
    finish_record = caplog.records[1]
    assert finish_record.levelname == 'INFO'
    assert "Memory command finished:" in finish_record.message
    assert "GB total" in finish_record.message
    assert "% used" in finish_record.message
    
    # Ensure no error logs
    error_logs = [record for record in caplog.records if record.levelname == 'ERROR']
    assert len(error_logs) == 0
    
    # Verify result is still returned correctly
    assert isinstance(result, str)
    assert "Memory Usage:" in result


def test_mem_logging_with_args(dummy_state, caplog):
    """Test that memory command logs with ignored arguments."""
    with caplog.at_level(logging.INFO, logger='sysmon_logger'):
        result = handle_mem(dummy_state, ["ignored", "args"])
    
    # Check start message includes the arguments
    start_record = caplog.records[0]
    assert start_record.levelname == 'INFO'
    assert "Memory command started with args: ['ignored', 'args']" in start_record.message
    
    # Ensure no error logs
    error_logs = [record for record in caplog.records if record.levelname == 'ERROR']
    assert len(error_logs) == 0


def test_ps_logging_success(dummy_state, caplog):
    """Test that process list command logs start and finish messages on success."""
    with caplog.at_level(logging.INFO, logger='sysmon_logger'):
        result = handle_ps(dummy_state, [])
    
    # Check that we have log records
    assert len(caplog.records) >= 2
    
    # Check start message
    start_record = caplog.records[0]
    assert start_record.levelname == 'INFO'
    assert "Process list command started with args: []" in start_record.message
    
    # Check finish message
    finish_record = caplog.records[-1]  # Last record should be finish
    assert finish_record.levelname == 'INFO'
    assert "Process list command finished:" in finish_record.message
    assert "processes" in finish_record.message
    assert "top:" in finish_record.message
    
    # Ensure no error logs
    error_logs = [record for record in caplog.records if record.levelname == 'ERROR']
    assert len(error_logs) == 0
    
    # Verify result is still returned correctly
    assert isinstance(result, str)
    assert "Top 5 Processes" in result


def test_ps_logging_with_args(dummy_state, caplog):
    """Test that process list command logs with ignored arguments."""
    with caplog.at_level(logging.INFO, logger='sysmon_logger'):
        result = handle_ps(dummy_state, ["ignored"])
    
    # Check start message includes the arguments
    start_record = caplog.records[0]
    assert start_record.levelname == 'INFO'
    assert "Process list command started with args: ['ignored']" in start_record.message
    
    # Ensure no error logs during normal execution
    error_logs = [record for record in caplog.records if record.levelname == 'ERROR']
    assert len(error_logs) == 0


def test_all_commands_log_at_info_level(dummy_state, caplog):
    """Test that all system monitoring commands log at INFO level."""
    with caplog.at_level(logging.INFO, logger='sysmon_logger'):
        # Run all commands
        cpu_result = handle_cpu(dummy_state, [])
        mem_result = handle_mem(dummy_state, [])
        ps_result = handle_ps(dummy_state, [])
    
    # Should have at least 6 log records (2 per command)
    assert len(caplog.records) >= 6
    
    # All log records should be INFO level (except any potential errors)
    info_logs = [record for record in caplog.records if record.levelname == 'INFO']
    assert len(info_logs) >= 6
    
    # Check that we have start and finish logs for each command
    cpu_start_logs = [r for r in info_logs if "CPU command started" in r.message]
    cpu_finish_logs = [r for r in info_logs if "CPU command finished" in r.message]
    mem_start_logs = [r for r in info_logs if "Memory command started" in r.message]
    mem_finish_logs = [r for r in info_logs if "Memory command finished" in r.message]
    ps_start_logs = [r for r in info_logs if "Process list command started" in r.message]
    ps_finish_logs = [r for r in info_logs if "Process list command finished" in r.message]
    
    assert len(cpu_start_logs) == 1
    assert len(cpu_finish_logs) == 1
    assert len(mem_start_logs) == 1
    assert len(mem_finish_logs) == 1
    assert len(ps_start_logs) == 1
    assert len(ps_finish_logs) == 1
    
    # Verify all commands returned valid results
    assert isinstance(cpu_result, str) and len(cpu_result) > 0
    assert isinstance(mem_result, str) and len(mem_result) > 0
    assert isinstance(ps_result, str) and len(ps_result) > 0


def test_logger_name_consistency(dummy_state, caplog):
    """Test that all logs use the correct logger name."""
    with caplog.at_level(logging.INFO, logger='sysmon_logger'):
        handle_cpu(dummy_state, [])
    
    # All log records should use the 'sysmon_logger' logger
    for record in caplog.records:
        assert record.name == 'sysmon_logger'


def test_log_messages_contain_useful_info(dummy_state, caplog):
    """Test that log messages contain useful debugging information."""
    with caplog.at_level(logging.INFO, logger='sysmon_logger'):
        # Test CPU command with specific args
        handle_cpu(dummy_state, ["all"])
        
    # Check that arguments are properly logged
    start_record = caplog.records[0]
    assert "['all']" in start_record.message
    
    # Check that finish message contains meaningful summary
    finish_record = caplog.records[1]
    assert any(word in finish_record.message for word in ["cores", "usage", "%"])


def test_no_exception_during_logging(dummy_state, caplog):
    """Test that logging doesn't interfere with normal command execution."""
    # This test ensures that adding logging doesn't break existing functionality
    with caplog.at_level(logging.INFO, logger='sysmon_logger'):
        try:
            cpu_result = handle_cpu(dummy_state, [])
            mem_result = handle_mem(dummy_state, [])
            ps_result = handle_ps(dummy_state, [])
            
            # All commands should complete without exceptions
            assert cpu_result is not None
            assert mem_result is not None  
            assert ps_result is not None
            
        except Exception as e:
            pytest.fail(f"Logging caused exception in command execution: {e}")
    
    # Should have logged messages for all commands
    assert len(caplog.records) >= 6
