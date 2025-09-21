# PyTerminal

A secure sandbox-enabled terminal application with path traversal protection.

## Project Structure

```
pyterminal/
├── core/
│   ├── __init__.py
│   └── sandbox.py          # Sandbox security module
├── tests/
│   └── test_commands.py    # Test cases
├── sandbox/                # Sandbox working directory
├── terminal.py             # Main application
├── requirements.txt        # Dependencies
└── README.md              # This file
```

## Features

- **Sandbox Security**: All file operations are restricted to a designated sandbox directory
- **Path Traversal Protection**: Prevents `../` attacks and absolute path escapes
- **Clean API**: Simple functions for initializing and validating sandbox paths

## Core Functions

### `init_sandbox(base: Union[str, Path]) -> Path`
Creates and initializes a sandbox directory, returning its resolved path.

### `resolve_sandbox_path(base: Path, current: Path, target: str) -> Path`
Safely resolves a target path within sandbox boundaries. Raises `SandboxViolation` if the path would escape the sandbox.

### `SandboxViolation(Exception)`
Custom exception raised when operations attempt to escape the sandbox.

## Usage

```python
from core.sandbox import init_sandbox, resolve_sandbox_path, SandboxViolation

# Initialize sandbox
sandbox = init_sandbox("/path/to/sandbox")

# Safely resolve paths
try:
    safe_path = resolve_sandbox_path(sandbox, sandbox, "subdir/file.txt")
    print(f"Safe path: {safe_path}")
except SandboxViolation as e:
    print(f"Security violation: {e}")
```

## Running Tests

```bash
python -m unittest tests.test_commands
```

## Security

This module prevents:
- Path traversal attacks (`../../../etc/passwd`)
- Absolute path escapes (`/etc/passwd`)
- Symlink-based escapes (through path resolution)

All paths are normalized and checked against the sandbox boundary before use.
