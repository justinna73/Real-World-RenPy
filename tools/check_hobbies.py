"""Run with python -B tools/check_hobbies.py."""
import random
import sys
import unittest
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "game" / "python-packages"))
import rw_hobbies as hobbies


class Fixed:
    def __init__(self, roll, index):
        self.roll = roll
        self.index = index

    def randrange(self, top):
        assert top == 100
        return self.roll

    def choice(self, group):
        return group[self.index]


class Hobbies(unittest.TestCase):
    def test_count(self):
        self.assertIsInstance(hobbies.ALL, tuple)
        self.assertEqual(len(set(hobbies.ALL)), 100)
        self.assertEqual([len(g) for g in hobbies.GROUPS], [25] * 4)
        self.assertTrue({"산책", "음악 감상", "오X워치"}.issubset(hobbies.ALL))
        self.assertTrue(all(h == h.strip() and 1 <= len(h) <= 18 for h in hobbies.ALL))

    def test_exact_weights(self):
        outcomes = Counter(hobbies.pick(Fixed(roll, index))
                           for roll in range(100) for index in range(25))
        self.assertEqual(set(outcomes), set(hobbies.ALL))
        for group, expected in zip(hobbies.GROUPS, (60, 25, 12, 3)):
            self.assertEqual({outcomes[name] for name in group}, {expected})
        a, b = random.Random(23), random.Random(23)
        self.assertEqual([hobbies.pick(a) for _ in range(100)],
                         [hobbies.pick(b) for _ in range(100)])

    def test_openers(self):
        for name in hobbies.ALL:
            replies = {hobbies.greeting(name, day) for day in (3, 6, 9, 12)}
            self.assertEqual(len(replies), 4)
            self.assertTrue(all(reply.endswith("?") and len(reply) < 100 for reply in replies))
        self.assertEqual(len({hobbies.greeting(name, 3) for name in hobbies.ALL}), 100)
        self.assertEqual(len({hobbies.greeting(name, 12) for name in hobbies.ALL}), 100)

    def test_unknown(self):
        for name in ("갈색 연필로 풍경 그리기", "[untrusted]", "", None, []):
            text = hobbies.greeting(name, 3)
            self.assertTrue(text.endswith("?"))
            self.assertNotIn("생각", text)
            if name:
                self.assertNotIn(name, text)


if __name__ == "__main__":
    unittest.main()
