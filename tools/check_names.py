"""Run with python -B tools/check_names.py."""
import random
import sys
import unittest
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "game" / "python-packages"))
import rw_names as names


class Names(unittest.TestCase):
    def test_pool(self):
        self.assertGreaterEqual(len(names.NAMES), 1000)
        self.assertGreaterEqual(len(set(names.GIVEN_NAMES)), 700)
        self.assertEqual(len(names.NAMES), len(set(names.NAMES)))
        self.assertTrue(all(names.valid(name) for name in names.NAMES))
        for name in names.GIVEN_NAMES:
            self.assertRegex(name, "^[가-힣]{2}$")

    def test_filters(self):
        for given in ("도윤", "도유", "민준", "지우", "시우", "선우", "지훈", "하준"):
            self.assertFalse(any(names.valid(s + given) for s in names.SURNAMES))
        for value in (None, [], 3, "윤", "서지우", "배다솔 ", "손[유리]", "가다솔"):
            self.assertFalse(names.valid(value))
        for name in ("배다솔", "윤초롱", "손유리", "한소율", "정하나", "김수연"):
            self.assertTrue(names.valid(name))

    def test_exclusions(self):
        rng = random.Random(77)
        excluded = {"서지우"}
        for _ in range(200):
            full = names.pick(rng, excluded)
            self.assertTrue(names.valid(full))
            self.assertNotIn(full[1:], {n[1:] for n in excluded})
            excluded.add(full)
        self.assertEqual(names.pick(rng, names.NAMES[:-1]), names.NAMES[-1])
        with self.assertRaises(ValueError):
            names.pick(rng, names.NAMES)

    def test_weights(self):
        rng = random.Random(965)
        sample = [names.pick(rng) for _ in range(20000)]
        counter = Counter(name[0] for name in sample)
        self.assertEqual([n for n, _ in counter.most_common(3)], ["김", "이", "박"])
        self.assertTrue(.35 < sum(counter[s] for s in "김이박") / len(sample) < .55)


if __name__ == "__main__":
    print(len(names.GIVEN_NAMES), len(names.SURNAMES), len(names.NAMES))
    unittest.main()
