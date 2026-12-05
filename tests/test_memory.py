import tempfile
import unittest
from pathlib import Path
from jarvis.memory import MemoryStore

class MemoryStoreTests(unittest.TestCase):
    def test_remember_and_read(self):
        with tempfile.TemporaryDirectory() as directory:
            store = MemoryStore(str(Path(directory) / "test.sqlite3"))
            memory_id = store.remember("JARVIS est mon assistant.")
            self.assertGreater(memory_id, 0)
            self.assertEqual(store.recent(1)[0][1], "JARVIS est mon assistant.")

    def test_forget(self):
        with tempfile.TemporaryDirectory() as directory:
            store = MemoryStore(str(Path(directory) / "test.sqlite3"))
            memory_id = store.remember("À oublier")
            self.assertTrue(store.forget(memory_id))
            self.assertFalse(store.forget(memory_id))

    def test_reject_empty_memory(self):
        with tempfile.TemporaryDirectory() as directory:
            store = MemoryStore(str(Path(directory) / "test.sqlite3"))
            with self.assertRaises(ValueError):
                store.remember("  ")

if __name__ == "__main__":
    unittest.main()
