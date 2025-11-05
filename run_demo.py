#!/usr/bin/env python3
"""
Demo script to showcase MiniGit functionality
"""
import os
import tempfile
import shutil
from pathlib import Path

from src.commands import MiniGitCommands

def run_demo():
    # Create a temporary directory for the demo
    demo_dir = tempfile.mkdtemp(prefix="minigit_demo_")
    print(f"🚀 Starting MiniGit Demo in: {demo_dir}")
    
    try:
        # Initialize MiniGit
        git = MiniGitCommands(demo_dir)
        print("✅ " + git.init())
        print()
        
        # Create some files
        file1 = Path(demo_dir) / "hello.txt"
        file2 = Path(demo_dir) / "src" / "main.py"
        
        # Create directory structure
        file2.parent.mkdir(parents=True, exist_ok=True)
        
        # Write initial content
        file1.write_text("Hello, MiniGit!\nThis is version 1.")
        file2.write_text('print("Hello from main.py")')
        
        print("📁 Created project structure:")
        print(f"   {file1.relative_to(demo_dir)}")
        print(f"   {file2.relative_to(demo_dir)}")
        print()
        
        # First commit
        print("📝 Making first commit...")
        print("✅ " + git.commit("Initial project setup", author="Demo User"))
        print()
        
        # Show log
        print("📜 Commit history:")
        print(git.log())
        print()
        
        # Show status (should be clean)
        print("📊 Current status:")
        print(git.status())
        print()
        
        # Modify files
        print("🔧 Modifying files...")
        file1.write_text("Hello, MiniGit!\nThis is version 2.\nAdded a new feature!")
        file3 = Path(demo_dir) / "README.md"
        file3.write_text("# MiniGit Demo Project")
        
        # Show status (should show changes)
        print("📊 Status after modifications:")
        print(git.status())
        print()
        
        # Second commit
        print("📝 Making second commit...")
        print("✅ " + git.commit("Add new feature and README", author="Demo User"))
        print()
        
        # Show log again
        print("📜 Updated commit history:")
        print(git.log())
        print()
        
        # Show diff between current and previous
        print("🔍 Diff between last two commits:")
        history = git.repo.get_commit_history()
        if len(history) >= 2:
            commit1 = history[1].hash  # Previous commit
            commit2 = history[0].hash  # Current commit
            print(git.diff(commit1, commit2))
        print()
        
        # Final status
        print("📊 Final status:")
        print(git.status())
        print()
        
        print("🎉 Demo completed successfully!")
        print(f"💡 You can explore the repository at: {demo_dir}")
        print(f"   The MiniGit data is stored in: {Path(demo_dir) / '.mini_git'}")
        
        # Keep the directory for inspection
        print(f"\n⚠️  Note: The demo directory '{demo_dir}' will NOT be automatically deleted.")
        print("   You can manually delete it when you're done exploring.")
        
    except Exception as e:
        print(f"❌ Demo failed with error: {e}")
        shutil.rmtree(demo_dir, ignore_errors=True)
        raise

if __name__ == '__main__':
    run_demo()