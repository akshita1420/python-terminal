"""File operation handlers for the sandbox terminal."""

import shutil
from pathlib import Path
from typing import List
from .sandbox import resolve_sandbox_path, SandboxViolation


def handle_ls(state, args: List[str]) -> str:
    """
    List directory contents.
    
    Args:
        state: Terminal state object with base_dir and current_dir attributes
        args: Command arguments (optional target path)
        
    Returns:
        String representation of directory contents or file name
        
    Raises:
        FileNotFoundError: If target path doesn't exist
        SandboxViolation: If path escapes sandbox
    """
    if not args:
        target_path = state.current_dir
    else:
        target_path = resolve_sandbox_path(state.base_dir, state.current_dir, args[0])
    
    if not target_path.exists():
        raise FileNotFoundError(f"'{args[0] if args else '.'}'")
    
    if target_path.is_file():
        return target_path.name
    
    if target_path.is_dir():
        entries = []
        directories = []
        files = []
        
        for item in target_path.iterdir():
            if item.is_dir():
                directories.append(item.name + '/')
            else:
                files.append(item.name)
        
        # Sort alphabetically and put directories first
        directories.sort()
        files.sort()
        entries = directories + files
        
        return '\n'.join(entries) if entries else ''
    
    return ''


def handle_cd(state, args: List[str]) -> str:
    """
    Change current directory.
    
    Args:
        state: Terminal state object with base_dir and current_dir attributes
        args: Command arguments (optional target directory)
        
    Returns:
        Empty string on success
        
    Raises:
        FileNotFoundError: If target path doesn't exist
        NotADirectoryError: If target is not a directory
        SandboxViolation: If path escapes sandbox
    """
    if not args:
        # No arguments - change to base directory
        state.current_dir = state.base_dir
        return ''
    
    target_path = resolve_sandbox_path(state.base_dir, state.current_dir, args[0])
    
    if not target_path.exists():
        raise FileNotFoundError(f"'{args[0]}'")
    
    if not target_path.is_dir():
        raise NotADirectoryError(f"'{args[0]}': Not a directory")
    
    state.current_dir = target_path
    return ''


def handle_pwd(state, args: List[str]) -> str:
    """
    Print working directory.
    
    Args:
        state: Terminal state object with base_dir and current_dir attributes
        args: Command arguments (unused)
        
    Returns:
        String representation of current directory path
    """
    return str(state.current_dir)


def handle_mkdir(state, args: List[str]) -> str:
    """
    Create a directory.
    
    Args:
        state: Terminal state object with base_dir and current_dir attributes
        args: Command arguments (directory name)
        
    Returns:
        Empty string on success
        
    Raises:
        ValueError: If no directory name provided
        FileExistsError: If directory already exists
        SandboxViolation: If path escapes sandbox
    """
    if not args:
        raise ValueError("mkdir: missing operand")
    
    target_path = resolve_sandbox_path(state.base_dir, state.current_dir, args[0])
    
    if target_path.exists():
        raise FileExistsError(f"mkdir: cannot create directory '{args[0]}': File exists")
    
    target_path.mkdir(parents=True)
    return ''


def handle_touch(state, args: List[str]) -> str:
    """
    Create an empty file or update timestamp.
    
    Args:
        state: Terminal state object with base_dir and current_dir attributes
        args: Command arguments (file name)
        
    Returns:
        Empty string on success
        
    Raises:
        ValueError: If no file name provided
        SandboxViolation: If path escapes sandbox
    """
    if not args:
        raise ValueError("touch: missing file operand")
    
    target_path = resolve_sandbox_path(state.base_dir, state.current_dir, args[0])
    
    # Create file or update timestamp
    target_path.touch()
    return ''


def handle_rm(state, args: List[str]) -> str:
    """
    Remove a file or directory.
    
    Args:
        state: Terminal state object with base_dir and current_dir attributes
        args: Command arguments (path to remove)
        
    Returns:
        Empty string on success
        
    Raises:
        ValueError: If no path provided
        FileNotFoundError: If target doesn't exist
        SandboxViolation: If path escapes sandbox
    """
    if not args:
        raise ValueError("rm: missing operand")
    
    target_path = resolve_sandbox_path(state.base_dir, state.current_dir, args[0])
    
    if not target_path.exists():
        raise FileNotFoundError(f"rm: cannot remove '{args[0]}': No such file or directory")
    
    if target_path.is_file():
        target_path.unlink()
    elif target_path.is_dir():
        shutil.rmtree(target_path)
    
    return ''
