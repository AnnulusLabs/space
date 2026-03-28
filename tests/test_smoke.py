import unittest
from space.core import Space

class TestSmoke(unittest.TestCase):
    def test_import(self):
        s = Space(":memory:")
        self.assertIsNotNone(s)

if __name__ == "__main__":
    unittest.main()
