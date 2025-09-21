"""Main terminal application module."""

import shlex
from dataclasses import dataclass
from pathlib import Path
from core.sandbox import init_sandbox, SandboxViolation
from core.file_ops import handle_ls, handle_cd, handle_pwd, handle_mkdir, handle_touch, handle_rm
from core.sysmon import handle_cpu, handle_mem, handle_ps


@dataclass
class TerminalState:
    """State object for the terminal session."""
    base_dir: Path
    current_dir: Path
    history_file: Path
    
    def __post_init__(self):
        """Ensure history file exists inside base_dir as '.history'."""
        self.history_file = self.base_dir / ".history"
        self.history_file.touch(exist_ok=True)


def run_repl():
    """Run the main REPL loop for the sandbox terminal."""
    # Initialize sandbox
    base_dir = init_sandbox("sandbox")
    state = TerminalState(
        base_dir=base_dir,
        current_dir=base_dir,
        history_file=base_dir / ".history"
    )
    
    print("PyTerminal - Sandbox-enabled terminal")
    print(f"Sandbox initialized at: {base_dir}")
    print("Type 'exit' or 'quit' to exit.\n")
    
    # Command handlers
    handlers = {
        'ls': handle_ls,
        'cd': handle_cd,
        'pwd': handle_pwd,
        'mkdir': handle_mkdir,
        'touch': handle_touch,
        'rm': handle_rm,
        'cpu': handle_cpu,
        'mem': handle_mem,
        'ps': handle_ps
    }
    
    while True:
        try:
            # Show prompt
            prompt = f"{state.current_dir.name} $ "
            user_input = input(prompt).strip()
            
            # Log to history
            with state.history_file.open('a', encoding='utf-8') as f:
                f.write(user_input + '\n')
            
            # Skip empty input
            if not user_input:
                continue
            
            # Parse command
            try:
                args = shlex.split(user_input)
            except ValueError as e:
                print(f"Error parsing command: {e}")
                continue
            
            if not args:
                continue
            
            command = args[0].lower()
            command_args = args[1:]
            
            # Handle exit commands
            if command in ('exit', 'quit'):
                print("Goodbye!")
                break
            
            # Handle known commands
            if command in handlers:
                try:
                    result = handlers[command](state, command_args)
                    if result:
                        print(result)
                except FileNotFoundError as e:
                    print(f"Error: {e}")
                except NotADirectoryError as e:
                    print(f"Error: {e}")
                except SandboxViolation as e:
                    print(f"Security Error: {e}")
                except Exception as e:
                    print(f"Unexpected error: {e}")
            else:
                print(f"Unknown command: {command}")
                
        except KeyboardInterrupt:
            print("\nUse 'exit' or 'quit' to exit.")
        except EOFError:
            print("\nGoodbye!")
            break


if __name__ == "__main__":
    run_repl()
