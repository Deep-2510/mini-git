import os
from pathlib import Path
from typing import List, Optional

from .repository import Repository
from .objects import Blob, Tree, Commit

class MiniGitCommands:
    """Command-line interface for the Git-like system"""
    
    def __init__(self, repo_path: str = "."):
        self.repo = Repository(repo_path)
    
    def init(self) -> str:
        """Initialize a new repository"""
        return f"Initialized empty MiniGit repository in {self.repo.git_dir}"
    
    def add(self, file_path: str) -> str:
        """Add file to staging area (in this simplified version, we directly commit)"""
        abs_path = self.repo.root_path / file_path
        if not abs_path.exists():
            return f"Error: {file_path} does not exist"
        
        return f"Added {file_path}"
    
    def commit(self, message: str, author: str = "Unknown") -> str:
        """Create a new commit with current directory state"""
        # Build tree from current directory
        tree = self.repo.build_tree_from_path(self.repo.root_path)
        tree_hash = self.repo.store_object(tree)
        
        # Create commit
        commit_hash = self.repo.create_commit(tree_hash, message, author)
        
        return f"Committed {commit_hash[:8]}: {message}"
    
    def log(self) -> str:
        """Display commit history"""
        history = self.repo.get_commit_history()
        
        if not history:
            return "No commits yet"
        
        log_output = []
        for commit in history:
            log_output.append(
                f"commit {commit.hash}\n"
                f"Author: {commit.author}\n"
                f"Date:   {commit.timestamp}\n"
                f"\n    {commit.message}\n"
            )
        
        return "\n".join(log_output)
    
    def status(self) -> str:
        """Show working directory status"""
        current_commit_hash = self.repo.get_current_commit_hash()
        
        if not current_commit_hash:
            return "On initial commit\n\nNo commits yet"
        
        # Build current tree
        current_tree = self.repo.build_tree_from_path(self.repo.root_path)
        
        # Get last commit tree
        last_commit = self.repo.get_object(current_commit_hash)
        if isinstance(last_commit, Commit):
            last_tree = self.repo.get_object(last_commit.tree_hash)
            diff = self.repo._compare_trees(last_commit.tree_hash, current_tree.hash)
        else:
            diff = {'added': [], 'modified': [], 'deleted': []}
            for entry in current_tree.entries:
                diff['added'].append(entry.name)
        
        status_output = [f"On commit {current_commit_hash[:8]}"]
        
        if diff['added']:
            status_output.append("\nNew files:")
            for file in diff['added']:
                status_output.append(f"  {file}")
        
        if diff['modified']:
            status_output.append("\nModified files:")
            for file in diff['modified']:
                status_output.append(f"  {file}")
        
        if diff['deleted']:
            status_output.append("\nDeleted files:")
            for file in diff['deleted']:
                status_output.append(f"  {file}")
        
        if not any([diff['added'], diff['modified'], diff['deleted']]):
            status_output.append("\nWorking directory clean")
        
        return "\n".join(status_output)
    
    def diff(self, commit_hash1: Optional[str] = None, commit_hash2: Optional[str] = None) -> str:
        """Show differences between commits"""
        if not commit_hash1 and not commit_hash2:
            # Compare current working directory with last commit
            current_commit_hash = self.repo.get_current_commit_hash()
            if not current_commit_hash:
                return "No commits to compare"
            
            current_tree = self.repo.build_tree_from_path(self.repo.root_path)
            last_commit = self.repo.get_object(current_commit_hash)
            
            if isinstance(last_commit, Commit):
                diff = self.repo._compare_trees(last_commit.tree_hash, current_tree.hash)
            else:
                diff = {'added': [], 'modified': [], 'deleted': []}
        else:
            if not commit_hash1 or not commit_hash2:
                return "Please provide two commit hashes"
            
            diff = self.repo.get_diff(commit_hash1, commit_hash2)
        
        diff_output = []
        if diff['added']:
            diff_output.append("Added files:")
            for file in diff['added']:
                diff_output.append(f"  + {file}")
        
        if diff['modified']:
            diff_output.append("Modified files:")
            for file in diff['modified']:
                diff_output.append(f"  * {file}")
        
        if diff['deleted']:
            diff_output.append("Deleted files:")
            for file in diff['deleted']:
                diff_output.append(f"  - {file}")
        
        return "\n".join(diff_output) if diff_output else "No differences found"