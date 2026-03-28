import os, tempfile, unittest
from space.core import Space

class TestSpace(unittest.TestCase):
    def setUp(self):
        self.db = os.path.join(tempfile.mkdtemp(), "test.db")
        self.s = Space(self.db)

    def test_sources_seeded(self):
        sources = self.s.list_sources()
        self.assertTrue(len(sources) >= 20)

    def test_sources_by_agency(self):
        nasa = self.s.list_sources(agency="NASA")
        self.assertTrue(len(nasa) >= 5)

    def test_stats(self):
        s = self.s.stats()
        self.assertTrue(s["total_sources"] > 0)

    def test_search_empty(self):
        r = self.s.search("andromeda")
        self.assertEqual(len(r), 0)

class TestCLI(unittest.TestCase):
    def test_sources(self):
        from space.cli import main
        main(["sources"])

    def test_stats(self):
        from space.cli import main
        main(["stats"])

if __name__ == "__main__":
    unittest.main()
