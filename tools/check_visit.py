"""Run from the project root. Uses no credentials or personal saves."""
from pathlib import Path
import random
import sys
import unittest

GAME = Path(__file__).resolve().parents[1] / "game"
sys.path.insert(0, str(GAME / "python-packages"))
import rw
import rw_life as life
import rw_visit as visit


class VisitTests(unittest.TestCase):
    def test_everyday_and_old_profiles(self):
        self.assertEqual([rw.casual_outfit(dict(casual=i)) for i in (2, 3, 4)], [2, 3, 3])
        self.assertEqual(rw.casual_outfit(life.jiwoo()), 3)
        for kit in (0, 1):
            rng = random.Random(72)
            self.assertEqual({rw.generate(rng, [], 0, kit)["casual"] for _ in range(40)}, {2, 3})
            for layer in ("uniform", "dress", "hoodie", "swim"):
                image=GAME / "gui" / "cast" / f"{layer}.svg"
                self.assertGreater(image.stat().st_size, 300)

    def test_guest_only(self):
        self.assertEqual(visit.requested("옷 좀 갈아입어 줘", 0, 2), ("clothes", 3))
        self.assertEqual(visit.requested("다른 옷 입을래?", 1, 3), ("clothes", 2))
        self.assertEqual(visit.requested("원피스로 갈아입을래?", 1, 3), ("clothes", 2))
        self.assertEqual(visit.requested("후드티 입어 줘", 0, 2), ("clothes", 3))
        self.assertEqual(visit.requested("바람막이 입어 볼래?", 1, 2), ("clothes", 3))
        for words in ("피아노 좋아해?", "옷 어디서 샀어?", "그 옷 잘 어울려", "오늘은 옷 갈아입지 마",
                      "다음에 원피스 입어줘", "어제 다른 옷 입었잖아", "노래 같이 들을까?", "후드티 입어 줘",
                      "수영복으로 갈아입어 줘", "목도리로 바꿔 줘"):
            self.assertIsNone(visit.requested(words, 1, 3), words)
        self.assertEqual(visit.requested("피아노 틀어 줘", 0, 2), ("music", "피아노"))
        self.assertEqual(visit.requested("오X워치 한 판 할까?", 1, 3), ("game", None))
        fact = visit.scene(1, 3, "수학 공부", "피아노", "함께 손을 잡았다.")
        for detail in ("바람막이", "수학 공부", "피아노", "손을 잡았다"):
            self.assertIn(detail, fact)

    def test_saved_messages_only_strip_directions_from_friends(self):
        original=[(1,True,"말해 봐. 활짝"),(1,False,"그럼 내일 보자. 안도")]
        p=dict(messages=original)
        self.assertEqual(life.thread(p)[0][2],original[0][2])
        self.assertEqual(life.last_text(p),"그럼 내일 보자.")
        self.assertTrue(p["messages"][1][2].endswith("안도"))


if __name__ == "__main__":
    unittest.main()
