"""
Common utilities for CLI and scripts
"""

import sys
from typing import Optional
from pathlib import Path

def print_header(title: str, width: int = 70) -> None:
    """Print formatted header"""
    print("\n" + "=" * width)
    print(f"  {title}")
    print("=" * width + "\n")

def print_step(step_num: int, description: str) -> None:
    """Print step indicator"""
    print(f"▶ STEP {step_num}: {description}")

def print_success(message: str) -> None:
    """Print success message"""
    print(f"✅ {message}")

def print_error(message: str) -> None:
    """Print error message"""
    print(f"❌ {message}", file=sys.stderr)

def print_warning(message: str) -> None:
    """Print warning message"""
    print(f"⚠️  {message}")

def print_info(message: str) -> None:
    """Print info message"""
    print(f"ℹ️  {message}")

def confirm(prompt: str = "Continue?", default: bool = True) -> bool:
    """Get user confirmation"""
    choice = "Y/n" if default else "y/N"
    reply = input(f"{prompt} [{choice}]: ").lower().strip()
    
    if reply == '':
        return default
    return reply in ['y', 'yes']

def progress_bar(current: int, total: int, prefix: str = "", length: int = 50) -> None:
    """Display progress bar"""
    percent = current / float(total)
    filled = int(length * percent)
    bar = '█' * filled + '░' * (length - filled)
    print(f"\r{prefix} |{bar}| {percent:.1%}", end="")
    if current == total:
        print()
