"""Offline relationship regressions. Run with python -B tools/check_relationship.py."""
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "game" / "python-packages"))
import rw
import rw_life as life
import rw_tension as tension


class Relationship(unittest.TestCase):
    def setUp(self):
        self.p = life.jiwoo()
        self.partner = dict(self.p, dates=2, dating=True, bond=5, warmth=20)

    def test_silence_is_measured_by_waiting_questions(self):
        p = self.p
        for day in range(1, 7):
            p = dict(p, tension_wait=day, unread=bool(day % 2))
            p, gain, fact = tension.nightly(p, day)
            self.assertEqual(gain, -1 if day % 3 == 0 else 0)
            self.assertEqual(bool(fact), bool(gain))
            self.assertEqual(tension.nightly(p, day), (p, 0, ""))
            p = life.migrate(json.loads(json.dumps(p)))
        self.assertEqual(p["tension"], 6)
        self.assertEqual(p["warmth"], 8)  # Only rw_bond should apply a gain.
        p = self.p
        for day in range(1, 22):
            p, line = tension.greet(p, day, "잘 자! 답 안 해도 돼.")
            p = life.message(p, day, False, line)
            p, gain, _ = tension.nightly(p, day)
            self.assertEqual(gain, 0)
        self.assertNotIn("neglect_day", p)

    def test_contact_resets_the_grace_period(self):
        delayed = dict(self.p, tension_wait=3, missed_questions=2)
        for contacted in (tension.reply(delayed, 3, "응!"), tension.met(delayed, 3),
                          dict(delayed, last_reply=3), tension.cancelled(delayed, 3)):
            p, gain, _ = tension.nightly(contacted, 3)
            self.assertEqual(gain, 0)
            p, gain, _ = tension.nightly(dict(p, tension_wait=4), 4)
            self.assertEqual(gain, 0)
        self.assertEqual(tension.nightly(delayed, 3)[1], -1)
        self.assertNotIn("checked_night", delayed)

    def test_dates_grace_booking_and_legacy(self):
        p = tension.met(self.partner, 10)
        for day in range(10, 17):
            p, gain, _ = tension.nightly(p, day)
            self.assertEqual(gain, 0)
        self.assertEqual(tension.nightly(p, 17, planned=True)[1], 0)
        self.assertEqual(tension.nightly(tension.cancelled(p, 17), 17)[1], 0)
        self.assertEqual(tension.nightly(tension.met(p, 17), 17)[1], 0)
        p, gain, fact = tension.nightly(p, 17)
        self.assertEqual(gain, -1)
        self.assertIn("만나지", fact)
        self.assertEqual(tension.nightly(p, 23)[1], 0)
        self.assertEqual(tension.nightly(p, 24)[1], -1)
        friend = tension.met(dict(self.p, dates=1), 1)
        self.assertEqual(tension.nightly(friend, 14)[1], 0)
        self.assertEqual(tension.nightly(friend, 15)[1], -1)
        self.assertEqual(tension.nightly(dict(friend, bond=1, warmth=7), 15)[1], 0)
        old, cost, _ = tension.nightly(self.partner, 99)
        self.assertEqual(cost, 0)
        old = life.migrate(json.loads(json.dumps(old)))
        self.assertEqual(tension.nightly(old, 106)[1], -1)

    def test_one_neglect_reason_per_three_days(self):
        p = dict(tension.met(self.partner, 1), tension_wait=8, missed_questions=2)
        p, amount, _ = tension.nightly(p, 8)
        self.assertEqual(amount, -1)
        for day in (9, 10):
            p, amount, _ = tension.nightly(dict(p, tension_wait=day), day)
            self.assertEqual(amount, 0)
        hurt, _, _ = tension.exchange(tension.met(self.partner, 1), 8, "닥쳐", 1, "", True)
        self.assertEqual(tension.nightly(hurt, 8)[1], 0)

    def test_local_context(self):
        for words in ("닥쳐", "야 꺼져", "씨발", "너는 진짜 멍청하다", "어쩌라고", "넌 개새끼야",
                      "너는 쓸모없어", "너 진짜 한심하다", "ㅅㅂ ㅅㅂ", "네가 뭘 안다고 지랄이야 씨발 씨발"):
            with self.subTest(words=words):
                self.assertTrue(tension.hurt(words))
                expected = tension.hurt_reply(self.partner, 1)
                self.assertEqual(life.offline(self.partner, words, True, 1), expected)
                self.assertEqual(life.visit_reply(self.partner, words, 1), ("슬픔", expected))
                self.assertEqual(life.conversation_reply("좋아!", self.partner, words, True, 1), (expected, ""))
        for words in ("힘들어", "오늘은 만나기 싫어", "하지 마", "그런 말 하지 말아 줘", "나도 바보 같다",
                      "시험 망쳤어 씨발 진짜", "아까 꺼지라고 해서 미안해", "아까 친구가 나한테 닥쳐라고 했어",
                      "애들이 '병신'이라고 놀려", "넌 바보가 아니야", "너무 보고 싶어", "대박 미쳤다",
                      "시발점이 뭘까?", "핸드폰이 자꾸 꺼져", "태풍이 닥쳐와", "잘 자", "반응: 상처"):
            self.assertFalse(tension.hurt(words), words)

    def test_model_signal_never_reaches_dialogue_or_memory(self):
        prompt = life.short_request(self.p, "준", 2, "집", "", "뭐 어때?", "", True, None)
        self.assertIn("반응: 상처", prompt)
        self.assertIn("반응: 보통", prompt)
        line = "그 말은 좀 속상해."
        for raw in ("반응: 상처\n"+line, line+"\n기억: 서로 의견이 달랐다.\n반응： 상처",
                    "반응: 상처\n"+line+"\n기억: 서지우가 속상해했다."):
            self.assertTrue(tension.hurt("그래서 뭐?", raw))
            self.assertFalse("반응" in tension.clean_signal(raw))
            self.assertEqual(life.short_result(raw)[0], line)
            self.assertEqual(life.conversation_reply(raw, self.p, "그래서 뭐?", True, 3), (line, ""))
        self.assertEqual(life.short_result("그래.\n기억: 좋았다. 반응: 보통"), ("그래.", "좋았다."))
        self.assertEqual(life.conversation_reply("좋아!", self.p, "그래서 뭐?", True, 3, wounded=True),
                         (tension.hurt_reply(self.p, 3), ""))
        for raw in ("반응: 상처", "[슬픔] 안 좋은 일 있었어?", "괜찮아.\n기억: 반응: 상처",
                    "너도 속상했겠다.\n반응: 보통", "마음이 아프다.\n반응: 상처\n반응: 보통"):
            self.assertFalse(tension.hurt("요즘 속상해.", raw), raw)
        self.assertRaises(ValueError, life.short_result, "반응: 상처")

    def test_gain_replacement_and_daily_cap(self):
        raw = "[슬픔] 그 말에 상처받았어.\n반응: 상처"
        p = dict(self.partner, tension_wait=1)
        for words, day, expected in (("닥쳐", 1, -2), ("씨발", 1, -1), ("꺼져", 1, 0),
                                     ("네 얘기 누가 궁금하대?", 2, -1)):
            hurt = tension.hurt(words, raw)
            self.assertTrue(hurt)
            p, gain, fact = tension.exchange(p, day, words, 1, "기존 사실", hurt)
            self.assertEqual(gain, expected)
            self.assertEqual(p["tension_wait"], 0)
            self.assertEqual(bool(fact), bool(gain))
            self.assertNotIn("반응:", fact)
            p = rw.remember(p, day, fact, gain)
        self.assertEqual((p["warmth"], p["bond"]), (16, 4))
        p, gain, fact = tension.exchange(p, 3, "심하게 말해서 미안해", 1, "사과했다.", False)
        self.assertEqual((gain, fact, p["tension"]), (1, "사과했다.", 0))
        self.assertNotIn("hurt_day", self.partner)


if __name__ == "__main__":
    unittest.main()
