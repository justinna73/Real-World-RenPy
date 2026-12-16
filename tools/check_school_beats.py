"""Standalone Korean dialogue checks. Run with python -B tools/check_school_beats.py."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "game" / "python-packages"))
from rw_acting import FACES
import rw_school_beats as beats


PUBLIC = {
    "kind": "public", "when": "오전 수업 직후", "private": True,
    "lines": [
        ("P", "내일 학교에서 공개 프로포즈 하고싶어 모두 앞ㅇ"),
        ("F", "공개는 조금 부끄러운데… 우리끼리 먼저 얘기해보자."),
        ("P", "싫어 내일 할 거니까 마음 단단히 먹고 학교에 오렴… 오전 수업시간 끝나자마자 바로 고백할거야"),
        ("F", "야 공개는 진짜 부끄럽다니까… 그래도 네 마음은 고마워."),
    ],
}
JIWOO = {"name": "서지우", "dating": True, "jiwoo": True}


def body(rows):
    return " ".join(text for _, _, text in rows)


class SchoolBeats(unittest.TestCase):
    def check_lines(self, rows):
        self.assertIsInstance(rows, list)
        self.assertTrue(rows)
        for place, role, text in rows:
            self.assertEqual(place, "classroom")
            if role.startswith("F:"):
                self.assertIn(role[2:], FACES)
            else:
                self.assertIn(role, ("P", "N"))
            self.assertTrue(0 < len(text) <= 86)
            self.assertFalse(any(mark in text for mark in "[]{}\n"))
            self.assertNotIn("RAW_PLAYER", text)

    def test_public_rine(self):
        part = beats.opening(JIWOO, PUBLIC, 17)
        self.assertIn("오전 수업 끝나자마자", body(part))
        self.assertIn("나랑 먼저", body(part))
        self.assertIn("수업이 끝났다", part[-1][2])
        text = body(part + beats.offline(JIWOO, PUBLIC, 17))
        self.assertIn("이미 사귀", text)
        self.assertIn("우리끼리", text)
        for role, line in PUBLIC["lines"]:
            self.assertNotIn(line, text)
        for key, reaction in (("private", "다가가기"), ("later", "이어가기"), ("public", "밀어내기")):
            rows, fact, tone = beats.resolve(JIWOO, PUBLIC, key)
            self.assertEqual(tone, reaction)
            if key == "public":
                self.assertIn("안 할게", body(rows))
                self.assertIn("멈췄다", fact)
                self.assertNotIn("박수", body(rows))
        # Explicit reluctance still matters if the source only supplied raw chat.
        self.assertEqual(beats.resolve(JIWOO, dict(PUBLIC, private=False), "public")[2], "밀어내기")
        open_hook = dict(PUBLIC, private=False, lines=[])
        rows, fact, tone = beats.resolve(JIWOO, open_hook, "public")
        self.assertIn("동의", fact)
        self.assertEqual(tone, "다가가기")
        self.assertIn("박수", body(rows))

    def test_all_topics_and_times(self):
        for index, when in enumerate(("등교 직후", "오전 수업 직후", "첫 수업 직후", "쉬는 시간", "점심시간", "등굣길")):
            for kind in ("public", "confession", "talk", "study", "item", "walk"):
                for dating in (False, True):
                    for private in (True, False):
                        p = dict(name="배다솔", homeroom="1학년 5반", dating=dating)
                        hook = dict(kind=kind, when=when, private=private, lines=[("P", "RAW_PLAYER[이름]{size=99}")])
                        old = deepcopy((p, hook))
                        first = beats.opening(p, hook, index+2)
                        self.assertIn(len(first), (2, 3))
                        self.assertIn("배다솔이", first[0][2])
                        main = beats.offline(p, hook, index+2)
                        self.check_lines(first)
                        self.check_lines(main)
                        self.assertGreaterEqual(len(main), 4)
                        self.assertEqual(main, beats.offline(p, hook, index+2))
                        options = beats.choices(p, hook)
                        if kind in ("public", "confession"):
                            self.assertIn(len(options), (2, 3))
                            self.assertEqual(len(options), len(dict(options)))
                        else:
                            self.assertEqual([], options)
                        for key, caption in options:
                            rows, fact, tone = beats.resolve(p, hook, key)
                            self.check_lines(rows)
                            self.assertEqual(rows[0], ("classroom", "P", caption))
                            self.assertIn(tone, ("다가가기", "이어가기", "밀어내기"))
                            self.assertTrue(0 < len(fact) <= 70)
                            if not dating:
                                for word in ("이미 사귀", "사귀어서", "사귀기로", "오늘부터"):
                                    self.assertNotIn(word, body(first + main + rows) + fact)
                        self.assertEqual(old, (p, hook))

    def test_context_without_quoting(self):
        for kind, message, cue in (
            ("study", "내일 아침에 수학 문제집 같이 풀자!", "수학 문제집"),
            ("item", "내일 학교에 볼펜 가져갈게", "볼펜이"),
            ("talk", "아까는 미안했어", "엇갈려서"),
        ):
            hook = {"kind": kind, "lines": [("P", message)]}
            text = body(beats.offline(JIWOO, hook, 7))
            self.assertIn(cue, text)
            self.assertNotIn(message, text)
        self.assertEqual(beats.resolve(JIWOO, PUBLIC, "obsolete"), ([], "", "이어가기"))


if __name__ == "__main__":
    unittest.main()
