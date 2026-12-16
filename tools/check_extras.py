"""Exercise all offline combinations without starting the game."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "game/python-packages"))
import rw_extra
import rw_extras_story as story
import rw_life


STOPS = set(rw_life.SPOTS) | set(rw_extra.PLACES)
GUESTS = {"M" + f.stem for f in (ROOT / "game/images/people").glob("*.svg")}


class Extras(unittest.TestCase):
    def test_every_stop_and_guest(self):
        self.assertEqual(len(STOPS), 17)
        self.assertEqual(story.COUNT, 10)
        for stop in STOPS:
            guests = set()
            for number in range(story.COUNT):
                with self.subTest(place=stop, episode=number):
                    lines = story.scene(stop, number, "한결")
                    roles = {role for _, role, _ in lines}
                    self.assertTrue({"P", "N"} <= roles)
                    self.assertTrue(roles <= GUESTS | {"N", "D", "P"})
                    self.assertEqual(len(roles & GUESTS), 1)
                    guests.update(roles & GUESTS)
                    self.assertGreaterEqual(len(lines), 6)
                    for place, _, line in lines:
                        self.assertEqual(place, stop)
                        self.assertTrue(line.strip())
                        self.assertLessEqual(len(line), 82)
                        self.assertFalse(set("{}[]\n") & set(line))
            self.assertEqual(len(guests), 10)

    def test_locations_and_rotation(self):
        first_lines = set()
        for stop in STOPS:
            for n in range(10):
                rows = story.scene(stop, n, "겨울")
                first_lines.add(rows[0][2])
                self.assertEqual(rows, story.scene(stop, n + 10, "겨울"))
                rows.clear()
                self.assertTrue(story.scene(stop, n, "겨울"))
        self.assertEqual(len(first_lines), 170)
        self.assertTrue(any("겨울" in line for _, _, line in story.scene("park", 1, "겨울")))


if __name__ == "__main__":
    unittest.main()
