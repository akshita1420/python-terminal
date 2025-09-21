"""Sandbox security module for safe path operations."""

from pathlib import Path
from typing import Union


class SandboxViolation(Exception):
    """Raised when an operation attempts to escape the sandbox."""
    pass


def init_sandbox(base: Union[str, Path]) -> Path:
    """
    Initialize a sandbox directory.
    
    Args:
        base: Base directory path for the sandbox
        
    Returns:
        Resolved Path object of the created/existing sandbox directory
    """
    base_path = Path(base)
    base_path.mkdir(parents=True, exist_ok=True)
    return base_path.resolve()


def resolve_sandbox_path(base: Path, current: Path, target: str) -> Path:
    """
    Resolve a target path within the sandbox boundaries.
    
    Args:
        base: Base sandbox directory (must be resolved)
        current: Current working directory within sandbox
        target: Target path to resolve (relative or absolute)
        
    Returns:
        Resolved Path object within the sandbox
        
    Raises:
        SandboxViolation: If the resolved path escapes the sandbox
    """
    if Path(target).is_absolute():
        resolved_path = Path(target).resolve()
    else:
        resolved_path = (current / target).resolve()
    
    # Check if the resolved path is within the sandbox
    try:
        resolved_path.relative_to(base)
    except ValueError:
        raise SandboxViolation(
            f"Path '{target}' resolves to '{resolved_path}' which is outside "
            f"the sandbox directory '{base}'"
        )
    
    return resolved_path
