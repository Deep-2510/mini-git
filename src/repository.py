import os
import json
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from .objects import Blob, Tree, TreeEntry, Commit

class Repository:
    """Main repository class managing the Git-like system"""
    
    def __init__(self, root_path: str = "."):
        self.root_path = Path(root_path).resolve()
        self.git_dir = self.root_path / ".mini_git"
        self.objects_dir = self.git_dir / "objects"
        self.refs_dir = self.git_dir / "refs"
        self.head_path = self.git_dir / "HEAD"
        
        # In-memory object storage (hash map)
        self.objects: Dict[str, object] = {}
        
        self.init()
    
    def init(self):
        """Initialize repository directories"""
        self.git_dir.mkdir(exist_ok=True)
        self.objects_dir.mkdir(exist_ok=True)
        self.refs_dir.mkdir(exist_ok=True)
        
        # Initialize HEAD pointing to main branch
        if not self.head_path.exists():
            self.update_ref("HEAD", "refs/heads/main")
    
    def store_object(self, obj: object) -> str:
        """Store object in hash map and filesystem"""
        if hasattr(obj, 'hash'):
            hash_key = obj.hash
            self.objects[hash_key] = obj
            
            # Also store in filesystem for persistence
            obj_path = self.objects_dir / hash_key
            if not obj_path.exists():
                with open(obj_path, 'wb') as f:
                    f.write(obj.serialize())
            
            return hash_key
        raise ValueError("Object must have a hash")
    
    def get_object(self, hash: str) -> Optional[object]:
        """Retrieve object from hash map or filesystem"""
        # First try memory
        if hash in self.objects:
            return self.objects[hash]
        
        # Then try filesystem
        obj_path = self.objects_dir / hash
        if obj_path.exists():
            with open(obj_path, 'rb') as f:
                data = f.read()
            
            # Try to determine object type and deserialize
            try:
                commit = Commit.deserialize(data)
                self.objects[hash] = commit
                return commit
            except:
                pass
            
            # For now, return as blob (in real Git, there's type metadata)
            blob = Blob(data)
            self.objects[hash] = blob
            return blob
        
        return None
    
    def build_tree_from_path(self, path: Path) -> Tree:
        """Build tree object from directory structure"""
        entries = []
        
        for item in path.iterdir():
            if item.name == ".mini_git":
                continue  # Skip git directory
            
            if item.is_file():
                # Create blob for file
                blob = Blob.from_file(str(item))
                blob_hash = self.store_object(blob)
                entries.append(TreeEntry('100644', item.name, blob_hash, 'blob'))
            
            elif item.is_dir():
                # Recursively build tree for subdirectory
                sub_tree = self.build_tree_from_path(item)
                tree_hash = self.store_object(sub_tree)
                entries.append(TreeEntry('040000', item.name, tree_hash, 'tree'))
        
        tree = Tree(entries)
        return tree
    
    def get_current_commit_hash(self) -> Optional[str]:
        """Get the current commit hash from HEAD"""
        if self.head_path.exists():
            with open(self.head_path, 'r') as f:
                head_content = f.read().strip()
            
            if head_content.startswith('ref:'):
                # HEAD points to a branch reference
                ref_path = self.git_dir / head_content[5:]  # Remove 'ref: '
                if ref_path.exists():
                    with open(ref_path, 'r') as f:
                        return f.read().strip()
            else:
                # HEAD contains direct commit hash
                return head_content
        
        return None
    
    def update_ref(self, ref: str, value: str):
        """Update a reference (branch or HEAD)"""
        if ref == "HEAD":
            with open(self.head_path, 'w') as f:
                f.write(value)
        else:
            ref_path = self.git_dir / ref
            ref_path.parent.mkdir(parents=True, exist_ok=True)
            with open(ref_path, 'w') as f:
                f.write(value)
    
    def create_commit(self, tree_hash: str, message: str, author: str) -> str:
        """Create a new commit object"""
        parent_hash = self.get_current_commit_hash()
        commit = Commit(tree_hash, parent_hash, author, message)
        commit_hash = self.store_object(commit)
        
        # Update HEAD to point to new commit
        self.update_ref("HEAD", commit_hash)
        
        return commit_hash
    
    def get_commit_history(self) -> List[Commit]:
        """Traverse commit linked list to get history"""
        history = []
        current_hash = self.get_current_commit_hash()
        
        while current_hash:
            commit = self.get_object(current_hash)
            if isinstance(commit, Commit):
                history.append(commit)
                current_hash = commit.parent_hash
            else:
                break
        
        return history
    
    def get_diff(self, commit_hash1: str, commit_hash2: str) -> Dict:
        """Compare two commits and return differences"""
        commit1 = self.get_object(commit_hash1)
        commit2 = self.get_object(commit_hash2)
        
        if not isinstance(commit1, Commit) or not isinstance(commit2, Commit):
            raise ValueError("Invalid commit hashes")
        
        return self._compare_trees(commit1.tree_hash, commit2.tree_hash)
    
    def _compare_trees(self, tree_hash1: str, tree_hash2: str, path: str = "") -> Dict:
        """Recursively compare two trees"""
        diff = {'added': [], 'modified': [], 'deleted': []}
        
        tree1 = self.get_object(tree_hash1) if tree_hash1 else None
        tree2 = self.get_object(tree_hash2) if tree_hash2 else None
        
        entries1 = {entry.name: entry for entry in tree1.entries} if tree1 else {}
        entries2 = {entry.name: entry for entry in tree2.entries} if tree2 else {}
        
        all_files = set(entries1.keys()) | set(entries2.keys())
        
        for name in all_files:
            current_path = f"{path}/{name}" if path else name
            
            if name in entries1 and name not in entries2:
                diff['deleted'].append(current_path)
            elif name not in entries1 and name in entries2:
                diff['added'].append(current_path)
            else:
                entry1 = entries1[name]
                entry2 = entries2[name]
                
                if entry1.hash != entry2.hash:
                    if entry1.type == 'tree' and entry2.type == 'tree':
                        # Recursively compare subtrees
                        sub_diff = self._compare_trees(entry1.hash, entry2.hash, current_path)
                        diff['added'].extend(sub_diff['added'])
                        diff['modified'].extend(sub_diff['modified'])
                        diff['deleted'].extend(sub_diff['deleted'])
                    else:
                        diff['modified'].append(current_path)
        
        return diff