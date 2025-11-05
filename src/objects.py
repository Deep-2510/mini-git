import hashlib
import json
import os
from datetime import datetime
from typing import Dict, List, Optional, Union

class GitObject:
    """Base class for all Git objects"""
    def __init__(self, data: bytes):
        self.data = data
        self.hash = self.calculate_hash()
    
    def calculate_hash(self) -> str:
        """Calculate SHA-256 hash of the object data"""
        return hashlib.sha256(self.data).hexdigest()
    
    def serialize(self) -> bytes:
        """Serialize object to bytes for storage"""
        return self.data

class Blob(GitObject):
    """Represents file content"""
    def __init__(self, content: bytes):
        super().__init__(content)
        self.content = content
    
    @classmethod
    def from_file(cls, file_path: str) -> 'Blob':
        """Create blob from file"""
        with open(file_path, 'rb') as f:
            content = f.read()
        return cls(content)
    
    def __str__(self):
        return f"Blob({self.hash[:8]})"

class TreeEntry:
    """Represents an entry in a tree (file or directory)"""
    def __init__(self, mode: str, name: str, hash: str, type: str):
        self.mode = mode  # '100644' for file, '040000' for directory
        self.name = name
        self.hash = hash
        self.type = type  # 'blob' or 'tree'
    
    def serialize(self) -> bytes:
        """Serialize tree entry to bytes"""
        return f"{self.mode} {self.name}\0{bytes.fromhex(self.hash)}".encode()
    
    @classmethod
    def from_dict(cls, data: dict) -> 'TreeEntry':
        return cls(data['mode'], data['name'], data['hash'], data['type'])

class Tree(GitObject):
    """Represents directory structure"""
    def __init__(self, entries: List[TreeEntry]):
        self.entries = entries
        serialized_data = self.serialize()
        super().__init__(serialized_data)
    
    def serialize(self) -> bytes:
        """Serialize tree to bytes"""
        entries_data = b''.join(entry.serialize() for entry in self.entries)
        return entries_data
    
    def find_entry(self, name: str) -> Optional[TreeEntry]:
        """Find entry by name"""
        for entry in self.entries:
            if entry.name == name:
                return entry
        return None
    
    def __str__(self):
        entries_str = ", ".join([f"{entry.name}({entry.type})" for entry in self.entries])
        return f"Tree({self.hash[:8]}, entries: [{entries_str}])"

class Commit(GitObject):
    """Represents a commit in the linked list"""
    def __init__(self, tree_hash: str, parent_hash: Optional[str], 
                 author: str, message: str, timestamp: Optional[datetime] = None):
        self.tree_hash = tree_hash
        self.parent_hash = parent_hash
        self.author = author
        self.message = message
        self.timestamp = timestamp or datetime.now()
        
        serialized_data = self.serialize()
        super().__init__(serialized_data)
    
    def serialize(self) -> bytes:
        """Serialize commit to bytes"""
        commit_data = {
            'tree': self.tree_hash,
            'parent': self.parent_hash,
            'author': self.author,
            'message': self.message,
            'timestamp': self.timestamp.isoformat()
        }
        return json.dumps(commit_data, indent=2).encode()
    
    @classmethod
    def deserialize(cls, data: bytes) -> 'Commit':
        """Deserialize commit from bytes"""
        commit_dict = json.loads(data.decode())
        return cls(
            tree_hash=commit_dict['tree'],
            parent_hash=commit_dict['parent'],
            author=commit_dict['author'],
            message=commit_dict['message'],
            timestamp=datetime.fromisoformat(commit_dict['timestamp'])
        )
    
    def __str__(self):
        parent_str = self.parent_hash[:8] if self.parent_hash else "None"
        return f"Commit({self.hash[:8]}, tree: {self.tree_hash[:8]}, parent: {parent_str})"