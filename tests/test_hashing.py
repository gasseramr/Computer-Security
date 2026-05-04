import os
import unittest
import tempfile
import hashlib
from core.hashing import HashingManager

class TestHashingManager(unittest.TestCase):
    def setUp(self):
        # Create a temporary file for testing
        self.test_file = tempfile.NamedTemporaryFile(delete=False)
        self.content = b"Hello, World!"
        self.test_file.write(self.content)
        self.test_file.close()

    def tearDown(self):
        # Remove the temporary file
        os.unlink(self.test_file.name)

    def test_sha256_generation(self):
        hash_val = HashingManager.calculate_hash(self.test_file.name, "SHA-256")
        expected = hashlib.sha256(self.content).hexdigest()
        self.assertEqual(hash_val, expected)

    def test_md5_generation(self):
        hash_val = HashingManager.calculate_hash(self.test_file.name, "MD5")
        expected = hashlib.md5(self.content).hexdigest()
        self.assertEqual(hash_val, expected)

    def test_invalid_algorithm(self):
        with self.assertRaises(ValueError):
            HashingManager.calculate_hash(self.test_file.name, "INVALID")

    def test_missing_file(self):
        with self.assertRaises(FileNotFoundError):
            HashingManager.calculate_hash("non_existent_file.txt")

if __name__ == "__main__":
    unittest.main()
