"""Run with Python 3. No Ren'Py SDK or network required."""
import random
import sys
import unittest
from copy import deepcopy
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "game" / "python-packages"))
from rw_contacts import remove, roll


SPOTS = ("school", "park", "hill", "station", "playground", "river", "market")


class Contacts(unittest.TestCase):
    def setUp(self):
        self.cast = [
            dict(role=0, name="서지우", events=["1일: 지도"], dating=True),
            dict(role=1, name="한소율", events=["1일: 지우와 산책", "1일: 지우개를 빌렸다."],
                 messages=[(1, False, "서지우에게 줘."), (1, True, "안녕!")], unread=True),
            dict(role=2, name="손미나", events=[], bio="서지우의 친구", hobby="농구", bond=6),
        ]
        self.story = ("1|시작|전체|서울에 왔다.\n1|약속|서지우|공원에서 약속\n"
                      "2|활동|한소율|서지우와 산책\n2|만남|전체|지우가 전학 왔다.\n2|관계|손미나|농구")

    def test_block_and_scrub(self):
        before = deepcopy(self.cast)
        cast, story, plan = remove(self.cast, self.story, dict(slot=0, day=3), 0)
        self.assertEqual(self.cast, before)
        self.assertIsNone(plan)
        self.assertEqual(story, "1|시작|전체|서울에 왔다.\n2|관계|손미나|농구")
        self.assertEqual(cast[0]["events"], ["1일: 지우개를 빌렸다."])
        self.assertEqual(cast[0]["messages"], [(1, True, "안녕!")])
        self.assertFalse(cast[0]["unread"])
        self.assertNotIn("서지우", str(cast))
        self.assertEqual(cast[1]["bond"], 6)
        self.assertEqual(cast[1]["hobby"], "농구")

    def test_each_slot_and_target(self):
        for slot in range(3):
            for target in range(3):
                plan = dict(day=5, place="park", slot=target, date=True)
                cast, _, updated = remove(self.cast, "", plan, slot)
                self.assertEqual([p["role"] for p in cast], [0, 1])
                self.assertEqual(plan["slot"], target)
                if target == slot:
                    self.assertIsNone(updated)
                else:
                    self.assertIsNot(updated, plan)
                    self.assertEqual(cast[updated["slot"]]["name"], self.cast[target]["name"])
                    self.assertEqual(dict(updated, slot=target), plan)

    def test_empty_and_invalid(self):
        self.assertEqual(remove(self.cast[:1], "2|활동|서지우|산책", None, 0), ([], "", None))
        for slot in (-1, 3, None, False):
            with self.assertRaises(IndexError):
                remove(self.cast, "", None, slot)

    def test_map(self):
        for size, expected in enumerate((3, 2, 2, 0)):
            maps = set()
            for seed in range(50):
                result = roll(random.Random(seed), SPOTS, size)
                self.assertEqual(result, roll(random.Random(seed), [(p, 10, 20) for p in SPOTS], size))
                self.assertEqual(set(result), set(SPOTS))
                self.assertEqual(list(result.values()).count(-1), expected)
                self.assertEqual(set(result.values()) - {-1,-2}, set(range(size)))
                maps.add(tuple(result.values()))
            if size:
                self.assertGreater(len(maps), 1)
        self.assertEqual(roll(random.Random(0), [], 1), {})
        self.assertEqual(set(roll(random.Random(0), SPOTS[:2], 2).values()), {0, 1})


if __name__ == "__main__":
    unittest.main()
