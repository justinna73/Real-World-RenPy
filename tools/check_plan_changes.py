"""Run with python -B tools/check_plan_changes.py."""
import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "game" / "python-packages"))
import rw_contacts as contacts
import rw_life as life
import rw_plans as plans


class Changes(unittest.TestCase):
    def test_restore_and_move(self):
        for n in range(1, 4):
            for index in range(n):
                initial = contacts.roll(random.Random(21), life.SPOTS, n)
                home = initial.copy()
                contacts.move(home, index, "living")
                contacts.move(home, index, "living")
                self.assertNotIn(index, home.values())
                self.assertNotIn("living", home)
                for stop in life.SPOTS:
                    changed = home.copy()
                    contacts.move(changed, index, stop)
                    self.assertEqual(index, changed[stop])
                    self.assertCountEqual(initial.values(), changed.values())
                contacts.restore(home, index)
                contacts.restore(home, index)
                self.assertCountEqual(initial.values(), home.values())

    def test_destination(self):
        self.assertEqual(life.invite_text("공원 말고 서울숲역에서 보자"), "station")
        self.assertEqual(life.invite_text("내일 공원 말고 우리 집에서 만날까?"), "living")
        self.assertEqual(life.invite_text("우리 집 말고 강변에서 보자"), "river")
        for text in ("공원 말고", "공원 말고 서울숲역은 못 가", "공원 말고 다음 주에 학교 가자",
                     "서울숲역에서 만나지 말고", "오늘 공원 말고 역에서 보자"):
            self.assertIsNone(life.invite_text(text))

    def test_time(self):
        self.assertEqual(plans.ask_time("오후 4시 말고 5시 반 어때?", False), "오후 5시 반")
        self.assertEqual(plans.ask_time("오전 10시로 바꿀까?", True), "오전 10시")
        self.assertIsNone(plans.ask_time("오전 10시로 바꿀까?", False))
        self.assertIsNone(plans.ask_time("오후 5시 말고", True))


if __name__ == "__main__":
    unittest.main()
