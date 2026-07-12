"""
Common utilities for CLI and scripts
"""

import sys
from typing import Optional
from pathlib import Path


def _supports_unicode() -> bool:
    """Detect whether the current stdout encoding supports Unicode symbols."""
    encoding = sys.stdout.encoding or sys.getdefaultencoding()
    try:
        "▶".encode(encoding)
        return True
    except Exception:
        return False

_UNICODE_OK = _supports_unicode()
_ARROW = "▶" if _UNICODE_OK else ">"
_CHECK = "✅" if _UNICODE_OK else "OK"
_CROSS = "❌" if _UNICODE_OK else "ERROR"
_WARNING = "⚠️" if _UNICODE_OK else "WARNING"
_INFO = "ℹ️" if _UNICODE_OK else "INFO"


def print_header(title: str, width: int = 70) -> None:
    """Print formatted header"""
    print("\n" + "=" * width)
    print(f"  {title}")
    print("=" * width + "\n")

def print_step(step_num: int, description: str) -> None:
    """Print step indicator"""
    print(f"{_ARROW} STEP {step_num}: {description}")

def print_success(message: str) -> None:
    """Print success message"""
    print(f"{_CHECK} {message}")

def print_error(message: str) -> None:
    """Print error message"""
    print(f"{_CROSS} {message}", file=sys.stderr)

def print_warning(message: str) -> None:
    """Print warning message"""
    print(f"{_WARNING} {message}")

def print_info(message: str) -> None:
    """Print info message"""
    print(f"{_INFO} {message}")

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
