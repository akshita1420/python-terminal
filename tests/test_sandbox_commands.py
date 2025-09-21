"""Pytest tests for sandbox terminal commands."""
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import pytest
import tempfile
import shutil
from pathlib import Path

from core.sandbox import init_sandbox, SandboxViolation
from core.file_ops import handle_ls, handle_cd, handle_pwd, handle_mkdir, handle_touch, handle_rm
from terminal import TerminalState


@pytest.fixture
def sandbox_state(tmp_path):
    """Create a temporary sandbox state for testing."""
    sandbox_dir = tmp_path / "test_sandbox"
    base_dir = init_sandbox(sandbox_dir)
    
    state = TerminalState(
        base_dir=base_dir,
        current_dir=base_dir,
        history_file=base_dir / ".history"
    )
    return state


def test_pwd_initial(sandbox_state):
    """Test that pwd returns sandbox path after initialization."""
    result = handle_pwd(sandbox_state, [])
    assert result == str(sandbox_state.base_dir)
    assert str(sandbox_state.current_dir) in result


def test_ls_empty(sandbox_state):
    """Test that new sandbox returns empty string for ls."""
    result = handle_ls(sandbox_state, [])
    # Should be empty or just show .history file
    assert result == '' or result == '.history'


def test_mkdir_and_ls(sandbox_state):
    """Test creating subdirectory and listing it with '/' suffix."""
    # Create a subdirectory
    subdir = sandbox_state.base_dir / "testdir"
    subdir.mkdir()
    
    result = handle_ls(sandbox_state, [])
    lines = result.split('\n') if result else []
    
    # Should show directory with '/' suffix
    assert any(line == 'testdir/' for line in lines)


def test_cd_into_subdir(sandbox_state):
    """Test cd into subdirectory and pwd reflects new path."""
    # Create and cd into subdirectory
    subdir = sandbox_state.base_dir / "subdir"
    subdir.mkdir()
    
    # Change directory
    result = handle_cd(sandbox_state, ["subdir"])
    assert result == ''
    
    # Check pwd reflects new location
    pwd_result = handle_pwd(sandbox_state, [])
    assert pwd_result == str(subdir)
    assert sandbox_state.current_dir == subdir


def test_ls_file(sandbox_state):
    """Test creating a file and ls shows file name."""
    # Create a file
    test_file = sandbox_state.base_dir / "test.txt"
    test_file.write_text("test content")
    
    result = handle_ls(sandbox_state, [])
    lines = result.split('\n') if result else []
    
    # Should show file without suffix
    assert 'test.txt' in lines


def test_invalid_cd(sandbox_state):
    """Test cd into nonexistent directory raises FileNotFoundError."""
    with pytest.raises(FileNotFoundError) as exc_info:
        handle_cd(sandbox_state, ["nonexistent"])
    
    assert "'nonexistent'" in str(exc_info.value)


def test_cd_not_directory(sandbox_state):
    """Test cd into file raises NotADirectoryError."""
    # Create a file
    test_file = sandbox_state.base_dir / "not_a_dir.txt"
    test_file.write_text("content")
    
    with pytest.raises(NotADirectoryError) as exc_info:
        handle_cd(sandbox_state, ["not_a_dir.txt"])
    
    assert "'not_a_dir.txt'" in str(exc_info.value)
    assert "Not a directory" in str(exc_info.value)


def test_sandbox_escape(sandbox_state):
    """Test trying to cd to '../' raises SandboxViolation."""
    with pytest.raises(SandboxViolation) as exc_info:
        handle_cd(sandbox_state, ["../"])
    
    # Should mention path traversal attempt
    assert "outside the sandbox" in str(exc_info.value)


def test_ls_with_path(sandbox_state):
    """Test ls with specific path argument."""
    # Create subdirectory with file
    subdir = sandbox_state.base_dir / "subdir"
    subdir.mkdir()
    (subdir / "file.txt").write_text("content")
    
    # List specific directory
    result = handle_ls(sandbox_state, ["subdir"])
    assert "file.txt" in result


def test_cd_no_args_returns_to_base(sandbox_state):
    """Test cd with no arguments returns to base directory."""
    # Create and move to subdirectory
    subdir = sandbox_state.base_dir / "subdir"
    subdir.mkdir()
    handle_cd(sandbox_state, ["subdir"])
    
    # Verify we're in subdirectory
    assert sandbox_state.current_dir == subdir
    
    # cd with no args should return to base
    result = handle_cd(sandbox_state, [])
    assert result == ''
    assert sandbox_state.current_dir == sandbox_state.base_dir


def test_ls_single_file(sandbox_state):
    """Test ls on a single file returns just the filename."""
    # Create a file
    test_file = sandbox_state.base_dir / "single.txt"
    test_file.write_text("content")
    
    # ls the specific file
    result = handle_ls(sandbox_state, ["single.txt"])
    assert result == "single.txt"


def test_ls_nonexistent_path(sandbox_state):
    """Test ls on nonexistent path raises FileNotFoundError."""
    with pytest.raises(FileNotFoundError) as exc_info:
        handle_ls(sandbox_state, ["nonexistent"])
    
    assert "'nonexistent'" in str(exc_info.value)


def test_mkdir_creates_directory(sandbox_state):
    """Test mkdir creates a directory and ls shows it."""
    result = handle_mkdir(sandbox_state, ["newdir"])
    assert result == ''
    
    # Check that directory was created
    ls_result = handle_ls(sandbox_state, [])
    lines = ls_result.split('\n') if ls_result else []
    assert any(line == 'newdir/' for line in lines)
    
    # Verify directory actually exists
    assert (sandbox_state.base_dir / "newdir").is_dir()


def test_mkdir_existing_directory(sandbox_state):
    """Test mkdir on existing directory raises FileExistsError."""
    # Create directory first
    existing_dir = sandbox_state.base_dir / "existing"
    existing_dir.mkdir()
    
    # Try to create it again
    with pytest.raises(FileExistsError) as exc_info:
        handle_mkdir(sandbox_state, ["existing"])
    
    assert "File exists" in str(exc_info.value)
    assert "'existing'" in str(exc_info.value)


def test_touch_creates_file(sandbox_state):
    """Test touch creates a file and ls shows it."""
    result = handle_touch(sandbox_state, ["newfile.txt"])
    assert result == ''
    
    # Check that file was created
    ls_result = handle_ls(sandbox_state, [])
    lines = ls_result.split('\n') if ls_result else []
    assert 'newfile.txt' in lines
    
    # Verify file actually exists
    assert (sandbox_state.base_dir / "newfile.txt").is_file()


def test_touch_updates_timestamp(sandbox_state):
    """Test touching same file twice does not error."""
    # Touch file first time
    result1 = handle_touch(sandbox_state, ["timestamp.txt"])
    assert result1 == ''
    
    # Touch file second time - should not error
    result2 = handle_touch(sandbox_state, ["timestamp.txt"])
    assert result2 == ''
    
    # File should still exist
    assert (sandbox_state.base_dir / "timestamp.txt").is_file()


def test_rm_file(sandbox_state):
    """Test rm removes a file successfully."""
    # Create a file
    test_file = sandbox_state.base_dir / "to_remove.txt"
    test_file.write_text("content")
    
    # Remove it
    result = handle_rm(sandbox_state, ["to_remove.txt"])
    assert result == ''
    
    # Verify file is gone
    assert not test_file.exists()
    
    # Check ls doesn't show it
    ls_result = handle_ls(sandbox_state, [])
    assert "to_remove.txt" not in (ls_result or "")


def test_rm_directory(sandbox_state):
    """Test rm removes a directory and its contents recursively."""
    # Create directory with files
    test_dir = sandbox_state.base_dir / "dir_to_remove"
    test_dir.mkdir()
    (test_dir / "file1.txt").write_text("content1")
    (test_dir / "subdir").mkdir()
    (test_dir / "subdir" / "file2.txt").write_text("content2")
    
    # Remove directory
    result = handle_rm(sandbox_state, ["dir_to_remove"])
    assert result == ''
    
    # Verify directory and all contents are gone
    assert not test_dir.exists()
    
    # Check ls doesn't show it
    ls_result = handle_ls(sandbox_state, [])
    assert "dir_to_remove/" not in (ls_result or "")


def test_rm_nonexistent(sandbox_state):
    """Test rm on non-existent path raises FileNotFoundError."""
    with pytest.raises(FileNotFoundError) as exc_info:
        handle_rm(sandbox_state, ["nonexistent_file"])
    
    assert "No such file or directory" in str(exc_info.value)
    assert "'nonexistent_file'" in str(exc_info.value)


def test_rm_prevents_escape(sandbox_state):
    """Test rm on '../' raises SandboxViolation."""
    with pytest.raises(SandboxViolation) as exc_info:
        handle_rm(sandbox_state, ["../"])
    
    # Should mention path traversal attempt
    assert "outside the sandbox" in str(exc_info.value)


def test_mkdir_no_args(sandbox_state):
    """Test mkdir without arguments raises ValueError."""
    with pytest.raises(ValueError) as exc_info:
        handle_mkdir(sandbox_state, [])
    
    assert "missing operand" in str(exc_info.value)


def test_touch_no_args(sandbox_state):
    """Test touch without arguments raises ValueError."""
    with pytest.raises(ValueError) as exc_info:
        handle_touch(sandbox_state, [])
    
    assert "missing file operand" in str(exc_info.value)


def test_rm_no_args(sandbox_state):
    """Test rm without arguments raises ValueError."""
    with pytest.raises(ValueError) as exc_info:
        handle_rm(sandbox_state, [])
    
    assert "missing operand" in str(exc_info.value)


def test_mkdir_nested_path(sandbox_state):
    """Test mkdir can create nested directories."""
    result = handle_mkdir(sandbox_state, ["nested/deep/path"])
    assert result == ''
    
    # Verify nested directory structure exists
    nested_path = sandbox_state.base_dir / "nested" / "deep" / "path"
    assert nested_path.is_dir()
    
    # Check intermediate directories exist too
    assert (sandbox_state.base_dir / "nested").is_dir()
    assert (sandbox_state.base_dir / "nested" / "deep").is_dir()
