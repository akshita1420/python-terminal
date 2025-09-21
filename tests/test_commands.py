"""Test module for command functionality."""
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import unittest
from pathlib import Path
import tempfile
import os
from core.sandbox import init_sandbox, resolve_sandbox_path, SandboxViolation


class TestSandboxCommands(unittest.TestCase):
    """Test cases for sandbox functionality."""
    
    def setUp(self):
        """Set up test environment."""
        self.temp_dir = tempfile.mkdtemp()
        self.sandbox_base = init_sandbox(self.temp_dir)
    
    def tearDown(self):
        """Clean up test environment."""
        import shutil
        shutil.rmtree(self.temp_dir)
    
    def test_init_sandbox(self):
        """Test sandbox initialization."""
        self.assertTrue(self.sandbox_base.exists())
        self.assertTrue(self.sandbox_base.is_dir())
    
    def test_resolve_safe_path(self):
        """Test resolving paths within sandbox."""
        current = self.sandbox_base
        target = "safe_file.txt"
        
        resolved = resolve_sandbox_path(self.sandbox_base, current, target)
        self.assertTrue(str(resolved).startswith(str(self.sandbox_base)))
    
    def test_resolve_traversal_attack(self):
        """Test path traversal prevention."""
        current = self.sandbox_base
        target = "../../../etc/passwd"
        
        with self.assertRaises(SandboxViolation):
            resolve_sandbox_path(self.sandbox_base, current, target)


if __name__ == "__main__":
    unittest.main()
