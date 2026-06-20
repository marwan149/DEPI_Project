#!/usr/bin/env python
"""
Folder Structure Organization & Verification Script
"""

import os
import sys
from pathlib import Path
from typing import List, Dict

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.cli.common import (
    print_header, print_step, print_success, 
    print_error, print_info, progress_bar
)

def verify_structure() -> bool:
    """Verify the project structure is correctly organized"""
    print_header("PROJECT STRUCTURE VERIFICATION")
    
    required_dirs = {
        "src": ["backend", "routers", "schemas", "database", "data_processing", "analytics", "utils", "cli", "frontend"],
        "data": ["raw", "processed", "backups"],
        "database": ["migrations"],
        "docs": ["guides", "api", "pdfs"],
        "tests": [],
        "scripts": [],
        "config": [],
        "deployment": [],
        "logs": [],
        "visualizations": ["charts"],
        "reports": [],
    }
    
    project_root = Path(__file__).parent.parent  # Go up from scripts/ to project root
    missing = []
    
    print_step(1, "Checking directory structure...")
    
    for base_dir, subdirs in required_dirs.items():
        base_path = project_root / base_dir
        if not base_path.exists():
            missing.append(str(base_path))
        
        for subdir in subdirs:
            sub_path = base_path / subdir
            if not sub_path.exists():
                missing.append(str(sub_path))
    
    if missing:
        print_error(f"Missing {len(missing)} directories:")
        for path in missing:
            print(f"  ❌ {path}")
        return False
    
    print_success("All required directories exist")
    
    print_step(2, "Checking for __init__.py files...")
    packages = [
        "src",
        "src/routers",
        "src/schemas",
        "src/database",
        "src/data_processing",
        "src/analytics",
        "src/utils",
        "src/cli",
        "tests",
    ]
    
    missing_inits = []
    for package in packages:
        init_file = project_root / package / "__init__.py"
        if not init_file.exists():
            missing_inits.append(package)
    
    if missing_inits:
        print_info(f"Creating missing __init__.py files ({len(missing_inits)})...")
        for package in missing_inits:
            init_file = project_root / package / "__init__.py"
            init_file.touch()
            print(f"  ✓ {package}/__init__.py")
    
    print_success("All __init__.py files present")
    
    print_step(3, "Verifying key files...")
    
    key_files = {
        "requirements.txt": "Dependencies",
        "README.md": "Main documentation",
        ".env.example": "Environment template",
        "Dockerfile": "Docker configuration",
        "docker-compose.yml": "Docker Compose configuration",
        "pytest.ini": "Pytest configuration",
        "Makefile": "Development tasks",
        ".gitignore": "Git ignore rules",
    }
    
    missing_files = []
    for filename, description in key_files.items():
        file_path = project_root / filename
        if file_path.exists():
            print(f"  ✓ {filename} ({description})")
        else:
            missing_files.append(filename)
            print(f"  ❌ {filename} ({description})")
    
    if missing_files:
        print_error(f"Missing {len(missing_files)} key files")
        return False
    
    print_success("All key files present")
    return True

def get_structure_info() -> Dict[str, int]:
    """Get statistics about the project structure"""
    print_header("PROJECT STATISTICS")
    
    project_root = Path(__file__).parent.parent  # Go up from scripts/ to project root
    stats = {
        "total_files": 0,
        "python_files": 0,
        "test_files": 0,
        "doc_files": 0,
        "config_files": 0,
        "total_lines": 0,
    }
    
    print_step(1, "Counting files...")
    
    for path in project_root.rglob("*"):
        if path.is_file() and not path.name.startswith("."):
            stats["total_files"] += 1
            
            if path.suffix == ".py":
                stats["python_files"] += 1
                if "test_" in path.name:
                    stats["test_files"] += 1
                
                try:
                    with open(path, "r", encoding="utf-8") as f:
                        stats["total_lines"] += len(f.readlines())
                except:
                    pass
            
            elif path.suffix in [".md", ".rst", ".txt"]:
                stats["doc_files"] += 1
            
            elif path.suffix in [".yml", ".yaml", ".json", ".toml", ".ini"]:
                stats["config_files"] += 1
    
    print("\nProject Statistics:")
    print(f"  Total files: {stats['total_files']}")
    print(f"  Python files: {stats['python_files']}")
    print(f"  Test files: {stats['test_files']}")
    print(f"  Documentation files: {stats['doc_files']}")
    print(f"  Configuration files: {stats['config_files']}")
    print(f"  Total Python lines: {stats['total_lines']:,}")
    
    return stats

def print_folder_tree(directory: str = ".", prefix: str = "", max_depth: int = 3, current_depth: int = 0) -> None:
    """Print folder structure as tree"""
    if current_depth > max_depth:
        return
    
    try:
        entries = sorted(os.listdir(directory))
    except PermissionError:
        return
    
    # Filter out hidden and cache directories
    entries = [e for e in entries if not e.startswith(".") and e not in ["__pycache__", "node_modules"]]
    
    for i, entry in enumerate(entries):
        path = os.path.join(directory, entry)
        is_last = i == len(entries) - 1
        current_prefix = "└── " if is_last else "├── "
        print(prefix + current_prefix + entry)
        
        if os.path.isdir(path) and current_depth < max_depth:
            next_prefix = prefix + ("    " if is_last else "│   ")
            print_folder_tree(path, next_prefix, max_depth, current_depth + 1)

def main():
    """Main execution"""
    print_header("FOLDER STRUCTURE ORGANIZATION")
    
    print_info("Verifying and organizing project structure...")
    
    # Get project root
    project_root = Path(__file__).parent.parent
    
    # Verify structure
    if not verify_structure():
        print_error("Structure verification failed")
        return 1
    
    # Get statistics
    get_structure_info()
    
    # Show tree
    print_header("PROJECT TREE (first 3 levels)")
    project_root = Path(__file__).parent.parent
    print_folder_tree(str(project_root), max_depth=3)
    
    print_header("ORGANIZATION COMPLETE")
    print_success("Project structure is properly organized!")
    print_info("See docs/guides/PROJECT_STRUCTURE.md for detailed information")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
