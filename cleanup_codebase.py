#!/usr/bin/env python3
"""
Codebase Cleanup Script
Helps organize and clean the WHINT API Assistant codebase
"""

import os
import shutil
from pathlib import Path
import json

def analyze_codebase():
    """Analyze the current codebase structure"""
    
    print("🔍 ANALYZING CODEBASE STRUCTURE")
    print("=" * 60)
    
    # Get current directory
    root_dir = Path(".")
    
    # Analyze files and directories
    files_to_organize = []
    directories_to_clean = []
    
    for item in root_dir.iterdir():
        if item.is_file():
            if item.suffix in ['.md', '.txt'] and item.name not in ['README.md', 'pyproject.toml', '.gitignore']:
                files_to_organize.append(item)
        elif item.is_dir() and item.name not in ['.git', '.venv', '__pycache__', 'docs', 'src', 'methods', 'assets', 'deployment', 'tests', 'test', 'examples', 'knowledge_cache', 'knowledge_summaries', 'dist', 'build', '.streamlit']:
            directories_to_clean.append(item)
    
    print(f"📁 Files to organize: {len(files_to_organize)}")
    for file in files_to_organize:
        print(f"   - {file.name}")
    
    print(f"\n📁 Directories to review: {len(directories_to_clean)}")
    for dir in directories_to_clean:
        print(f"   - {dir.name}")
    
    return files_to_organize, directories_to_clean

def suggest_organization():
    """Suggest organization for files"""
    
    print("\n📋 SUGGESTED ORGANIZATION")
    print("=" * 60)
    
    suggestions = {
        "docs/": {
            "description": "All documentation files",
            "files": ["*.md", "*.txt"],
            "subdirs": {
                "user-guide/": "User-facing documentation",
                "developer-guide/": "Developer documentation", 
                "validation/": "Validation and testing guides",
                "fixes/": "Fix documentation",
                "deployment/": "Deployment guides",
                "legacy/": "Old/archived documentation"
            }
        },
        "scripts/": {
            "description": "Utility and analysis scripts",
            "files": ["*_analysis.py", "*_analyzer.py", "test_*.py", "demo_*.py"],
            "subdirs": {
                "analysis/": "Data analysis scripts",
                "testing/": "Test scripts",
                "utilities/": "Utility scripts"
            }
        },
        "examples/": {
            "description": "Example usage and demonstrations",
            "files": ["example_*.py", "demo_*.py"],
            "subdirs": {
                "usage/": "Usage examples",
                "demos/": "Demonstration scripts"
            }
        }
    }
    
    for dir_name, config in suggestions.items():
        print(f"\n📁 {dir_name}")
        print(f"   Description: {config['description']}")
        print(f"   Files: {', '.join(config['files'])}")
        print("   Subdirectories:")
        for subdir, desc in config['subdirs'].items():
            print(f"     {subdir} - {desc}")

def create_organization_plan():
    """Create a plan for organizing the codebase"""
    
    print("\n🎯 ORGANIZATION PLAN")
    print("=" * 60)
    
    plan = [
        {
            "action": "Create scripts directory",
            "description": "Move analysis and test scripts",
            "files": ["sap_calculation_analysis.py", "interface_validation_analyzer.py", "test_filtering.py", "test_pagination.py", "test_models.py", "demo_chunking.py", "example_usage.py"]
        },
        {
            "action": "Organize documentation",
            "description": "Move remaining docs to appropriate subdirectories",
            "files": ["phaseplan.txt", "llmprovidermanagerfunction.txt", "python commands to extract .txt"]
        },
        {
            "action": "Clean up root directory",
            "description": "Remove unnecessary files from root",
            "files": [".DS_Store"]
        }
    ]
    
    for step in plan:
        print(f"\n📝 {step['action']}")
        print(f"   {step['description']}")
        print("   Files:")
        for file in step['files']:
            if Path(file).exists():
                print(f"     ✅ {file}")
            else:
                print(f"     ❌ {file} (not found)")

def execute_cleanup():
    """Execute the cleanup plan"""
    
    print("\n🚀 EXECUTING CLEANUP")
    print("=" * 60)
    
    # Create scripts directory
    scripts_dir = Path("scripts")
    scripts_dir.mkdir(exist_ok=True)
    
    # Create subdirectories
    (scripts_dir / "analysis").mkdir(exist_ok=True)
    (scripts_dir / "testing").mkdir(exist_ok=True)
    (scripts_dir / "utilities").mkdir(exist_ok=True)
    
    # Move analysis scripts
    analysis_scripts = ["sap_calculation_analysis.py", "interface_validation_analyzer.py", "qa_analyzer.py"]
    for script in analysis_scripts:
        if Path(script).exists():
            shutil.move(script, scripts_dir / "analysis" / script)
            print(f"✅ Moved {script} to scripts/analysis/")
    
    # Move test scripts
    test_scripts = ["test_filtering.py", "test_pagination.py", "test_models.py"]
    for script in test_scripts:
        if Path(script).exists():
            shutil.move(script, scripts_dir / "testing" / script)
            print(f"✅ Moved {script} to scripts/testing/")
    
    # Move demo/example scripts
    demo_scripts = ["demo_chunking.py", "example_usage.py"]
    for script in demo_scripts:
        if Path(script).exists():
            shutil.move(script, scripts_dir / "utilities" / script)
            print(f"✅ Moved {script} to scripts/utilities/")
    
    # Move text files to docs
    text_files = ["phaseplan.txt", "llmprovidermanagerfunction.txt", "python commands to extract .txt"]
    for file in text_files:
        if Path(file).exists():
            shutil.move(file, Path("docs") / "legacy" / file)
            print(f"✅ Moved {file} to docs/legacy/")
    
    # Remove system files
    system_files = [".DS_Store"]
    for file in system_files:
        if Path(file).exists():
            Path(file).unlink()
            print(f"🗑️  Removed {file}")

def create_cleanup_report():
    """Create a report of the cleanup"""
    
    print("\n📊 CLEANUP REPORT")
    print("=" * 60)
    
    # Check current structure
    root_files = [f for f in Path(".").iterdir() if f.is_file() and f.suffix in ['.py', '.md', '.txt']]
    
    print(f"📁 Files in root directory: {len(root_files)}")
    for file in sorted(root_files):
        print(f"   - {file.name}")
    
    # Check organized directories
    organized_dirs = ["docs", "scripts", "src", "methods", "assets", "deployment"]
    
    print(f"\n📁 Organized directories:")
    for dir_name in organized_dirs:
        dir_path = Path(dir_name)
        if dir_path.exists():
            file_count = len([f for f in dir_path.rglob("*") if f.is_file()])
            print(f"   - {dir_name}/ ({file_count} files)")

def main():
    """Main cleanup function"""
    
    print("🧹 WHINT API ASSISTANT - CODEBASE CLEANUP")
    print("=" * 60)
    print("This script helps organize and clean the codebase structure.")
    print()
    
    # Analyze current state
    files_to_organize, directories_to_clean = analyze_codebase()
    
    # Show suggestions
    suggest_organization()
    
    # Create plan
    create_organization_plan()
    
    # Ask for confirmation
    print("\n❓ Do you want to execute the cleanup? (y/n): ", end="")
    response = input().lower().strip()
    
    if response in ['y', 'yes']:
        execute_cleanup()
        create_cleanup_report()
        print("\n✅ Cleanup completed successfully!")
        print("\n📋 Next steps:")
        print("1. Review the organized structure")
        print("2. Update any import paths if needed")
        print("3. Test the application to ensure everything works")
    else:
        print("\n❌ Cleanup cancelled.")

if __name__ == "__main__":
    main()

