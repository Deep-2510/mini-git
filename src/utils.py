import hashlib
from pathlib import Path

def calculate_file_hash(file_path: str) -> str:
    """Calculate SHA-256 hash of a file"""
    with open(file_path, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()

def read_file_content(file_path: str) -> bytes:
    """Read file content as bytes"""
    with open(file_path, 'rb') as f:
        return f.read()

def write_file_content(file_path: str, content: bytes):
    """Write bytes content to file"""
    with open(file_path, 'wb') as f:
        f.write(content)

def ensure_directory(path: str):
    """Ensure directory exists"""
    Path(path).mkdir(parents=True, exist_ok=True)