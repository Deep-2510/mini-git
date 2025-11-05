import os
import tempfile
import unittest
from pathlib import Path

# Add the src directory to the Python path for imports
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.commands import MiniGitCommands
from src.objects import Blob, Tree, TreeEntry, Commit
from src.repository import Repository

class TestMiniGit(unittest.TestCase):
    def setUp(self):
        """Set up a temporary directory for each test"""
        self.test_dir = tempfile.mkdtemp()
        self.git = MiniGitCommands(self.test_dir)
        
    def tearDown(self):
        """Clean up temporary directory after each test"""
        import shutil
        shutil.rmtree(self.test_dir, ignore_errors=True)
    
    def test_blob_creation(self):
        """Test blob object creation and hashing"""
        content = b"Hello, World!"
        blob = Blob(content)
        
        self.assertEqual(blob.content, content)
        self.assertEqual(len(blob.hash), 64)  # SHA-256 should be 64 chars
        self.assertIsInstance(blob.hash, str)
    
    def test_tree_creation(self):
        """Test tree object creation"""
        entries = [
            TreeEntry('100644', 'file1.txt', 'abc123', 'blob'),
            TreeEntry('040000', 'src', 'def456', 'tree')
        ]
        tree = Tree(entries)
        
        self.assertEqual(len(tree.entries), 2)
        self.assertEqual(tree.entries[0].name, 'file1.txt')
        self.assertEqual(tree.entries[1].name, 'src')
    
    def test_commit_creation(self):
        """Test commit object creation"""
        commit = Commit(
            tree_hash='tree123',
            parent_hash='parent456',
            author='Test User',
            message='Test commit'
        )
        
        self.assertEqual(commit.tree_hash, 'tree123')
        self.assertEqual(commit.parent_hash, 'parent456')
        self.assertEqual(commit.author, 'Test User')
        self.assertEqual(commit.message, 'Test commit')
        self.assertIsNotNone(commit.timestamp)
    
    def test_repository_init(self):
        """Test repository initialization"""
        repo = Repository(self.test_dir)
        
        self.assertTrue(repo.git_dir.exists())
        self.assertTrue(repo.objects_dir.exists())
        self.assertTrue(repo.refs_dir.exists())
        self.assertTrue(repo.head_path.exists())
    
    def test_init_and_commit(self):
        """Test repository initialization and first commit"""
        # Create a test file
        test_file = Path(self.test_dir) / "test.txt"
        test_file.write_text("Hello, World!")
        
        # Initial commit
        result = self.git.commit("Initial commit", author="Test User")
        self.assertIn("Committed", result)
        
        # Check log
        log = self.git.log()
        self.assertIn("Initial commit", log)
        self.assertIn("Test User", log)
    
    def test_status_clean(self):
        """Test status with clean working directory"""
        # Create file and commit
        test_file = Path(self.test_dir) / "test.txt"
        test_file.write_text("Hello, World!")
        self.git.commit("Initial commit")
        
        status = self.git.status()
        self.assertIn("Working directory clean", status)
    
    def test_status_modified(self):
        """Test status with modified files"""
        # Create file and commit
        test_file = Path(self.test_dir) / "test.txt"
        test_file.write_text("Hello, World!")
        self.git.commit("Initial commit")
        
        # Modify file
        test_file.write_text("Hello, Modified World!")
        
        status = self.git.status()
        self.assertIn("Modified files", status)
        self.assertIn("test.txt", status)
    
    def test_status_added(self):
        """Test status with new files"""
        # Create file and commit
        test_file = Path(self.test_dir) / "test.txt"
        test_file.write_text("Hello, World!")
        self.git.commit("Initial commit")
        
        # Add new file
        new_file = Path(self.test_dir) / "new_file.txt"
        new_file.write_text("New content")
        
        status = self.git.status()
        self.assertIn("New files", status)
        self.assertIn("new_file.txt", status)
    
    def test_commit_history(self):
        """Test commit history traversal (linked list)"""
        # Create multiple commits
        test_file = Path(self.test_dir) / "test.txt"
        
        test_file.write_text("Version 1")
        self.git.commit("First commit")
        
        test_file.write_text("Version 2")
        self.git.commit("Second commit")
        
        test_file.write_text("Version 3")
        self.git.commit("Third commit")
        
        # Check history
        history = self.git.repo.get_commit_history()
        self.assertEqual(len(history), 3)
        
        # Verify linked list structure
        self.assertIsNone(history[2].parent_hash)  # First commit has no parent
        self.assertEqual(history[1].parent_hash, history[2].hash)  # Second points to first
        self.assertEqual(history[0].parent_hash, history[1].hash)  # Third points to second
    
    def test_object_storage(self):
        """Test hash map object storage"""
        # Create and store objects
        blob = Blob(b"Test content")
        blob_hash = self.git.repo.store_object(blob)
        
        # Retrieve object
        retrieved_obj = self.git.repo.get_object(blob_hash)
        
        self.assertIsNotNone(retrieved_obj)
        self.assertEqual(retrieved_obj.hash, blob_hash)
        self.assertEqual(retrieved_obj.content, b"Test content")
    
    def test_diff_between_commits(self):
        """Test diff functionality between commits"""
        # First commit
        file1 = Path(self.test_dir) / "file1.txt"
        file1.write_text("Content 1")
        self.git.commit("First commit")
        
        # Second commit with changes
        file1.write_text("Content 2")
        file2 = Path(self.test_dir) / "file2.txt"
        file2.write_text("New file")
        self.git.commit("Second commit")
        
        # Get commit history for diff
        history = self.git.repo.get_commit_history()
        self.assertEqual(len(history), 2)
        
        # Test diff
        diff = self.git.diff(history[1].hash, history[0].hash)
        self.assertIn("Modified files", diff)
        self.assertIn("Added files", diff)
    
    def test_tree_structure(self):
        """Test tree structure building"""
        # Create complex directory structure
        (Path(self.test_dir) / "src").mkdir()
        (Path(self.test_dir) / "docs").mkdir()
        
        file1 = Path(self.test_dir) / "README.md"
        file2 = Path(self.test_dir) / "src" / "main.py"
        file3 = Path(self.test_dir) / "docs" / "guide.txt"
        
        file1.write_text("# Project")
        file2.write_text("print('hello')")
        file3.write_text("Documentation")
        
        # Build tree
        tree = self.git.repo.build_tree_from_path(Path(self.test_dir))
        
        # Verify tree structure
        self.assertEqual(len(tree.entries), 3)  # README.md, src, docs
        self.assertTrue(any(entry.name == "README.md" for entry in tree.entries))
        self.assertTrue(any(entry.name == "src" for entry in tree.entries))
        self.assertTrue(any(entry.name == "docs" for entry in tree.entries))


class TestCLI(unittest.TestCase):
    def test_cli_import(self):
        """Test that CLI module can be imported"""
        try:
            from src.cli import main
            self.assertTrue(callable(main))
        except ImportError as e:
            self.fail(f"Failed to import CLI module: {e}")


if __name__ == '__main__':
    # Run the tests
    unittest.main(verbosity=2)