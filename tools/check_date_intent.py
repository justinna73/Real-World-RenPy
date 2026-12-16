"""Run offline with python -B tools/check_date_intent.py."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "game" / "python-packages"))
import rw_date_intent as dates
import rw_choices
from rw_acting import FACES


class DateIntent(unittest.TestCase):
    def test_study(self):
        for words, intent in (
            ("내일 도서관에서 공부하자", "같이 공부"),
            ("그럼 우리 내일 같이 도서관 가서 공부할래?", "같이 공부"),
            ("우리 집에서 같이 공부하는 건 어때?", "같이 공부"),
            ("내일 같이 도서관 가서 수학 공부 하자", "수학 공부"),
            ("수학 문제 같이 풀어볼까?", "수학 공부"),
            ("수학 좀 도와줄래?", "수학 공부"),
            ("도서관에서 공부할 생각 있어?", "같이 공부"),
            ("우리 영어 단어 같이 외우자!", "영어 공부"),
            ("도서관 데이트하자. 기말고사 준비도 하고", "시험 공부"),
            ("내일 중간고사 공부할래?", "시험 공부"),
            ("시험공부 하러 도서관에 가볼까?", "시험 공부"),
            ("오늘은 과학 복습하자", "과학 공부"),
            ("한국사 같이 공부할래?", "한국사 공부"),
            ("국어 숙제 하자!", "국어 공부"),
            ("도서관에서 사회 문제 풀래?", "사회 공부"),
            ("영화 말고 도서관에서 숙제하자", "숙제 공부"),
            ("책은 읽지 말고 수학을 좀 가르쳐 줘", "수학 공부"),
        ):
            with self.subTest(words=words):
                self.assertEqual(dates.infer(words), intent)
                self.assertTrue(dates.is_study(intent))

    def test_other(self):
        for words, intent in (
            ("서점 가서 공부할 문제집을 같이 사자", "문제집 사기"),
            ("책 사러 가자", "책 사기"),
            ("도서관에서 책 읽을래?", "독서"),
            ("내일 한강에서 산책할래?", "산책"),
            ("같이 좀 걷자", "산책"),
            ("공부 말고 산책하자", "산책"),
            ("공부 끝나고 게임 한 판 하자", "게임"),
            ("나 어제 수학 공부했는데 내일 영화 보자", "영화 관람"),
            ("우리 내일 같이 운동할래?", "운동"),
            ("한강에서 조깅하자", "운동"),
            ("수영하러 갈래?", "수영"),
            ("우리 야구 보러 가자", "야구 관람"),
            ("우리 사진 찍으러 갈까?", "사진 찍기"),
            ("같이 빵 먹을래?", "간식 먹기"),
        ):
            with self.subTest(words=words):
                self.assertEqual(dates.infer(words), intent)
                self.assertFalse(dates.is_study(intent))

    def test_exchange(self):
        for previous, now, expected in (
            ("내일 같이 시험 공부할까?", "별빛 도서관에서 보자", "시험 공부"),
            ("내일 도서관 공부 데이트 어때?", "응, 네 시 어때?", "같이 공부"),
            ("수학 공부", "내일 공부는 도서관에서 하자", "수학 공부"),
            ("수학 공부", "그럼 오후 5시", "수학 공부"),
            ("수학 공부", "영어로 바꾸자", "영어 공부"),
            ("산책", "아니, 도서관에서 공부하자", "같이 공부"),
            ("같이 공부", "그냥 게임하자", "게임"),
            ("우리 무슨 과목 할까?", "수학!", "수학 공부"),
            ("어디서 만날까?", "도서관에서 공부", "같이 공부"),
            ("영어 공부 재밌어?", "도서관 가자", ""),
            ("아까 수학 공부했어", "내일 도서관에서 만날래?", ""),
            ("어제 도서관 가서 같이 공부했잖아", "내일도 만나자", ""),
            ("내일 공부하자", "취소", ""),
            ("영화 관람", "보고 싶지 않아", ""),
            ("수학 공부", "요즘 뭐해?", ""),
            ("시험 공부", "오늘 시험 잘 봤어?", ""),
        ):
            with self.subTest(previous=previous, now=now):
                self.assertEqual(dates.infer(now, previous), expected)

    def test_no_plan(self):
        for message in ("", None, 42, "공부하기 싫어", "공부하자던 약속 취소야", "내일은 공부 못할 것 같아",
                        "공부는 하지 말자", "내일 공부는 다음에 하자", "수학 공부하느라 못 만나",
                        "어제 공원 가서 산책했어", "지금 공부하고 있어", "같이 공부했던 날 생각나?",
                        "도서관에서 만나자", "시험 잘 봐!", "내일 공부는 안 할래", "게임 말고 그냥 보자",
                        "내일 공원 산책로에서 볼래?", "공부는 너 혼자 해", "지난번에 영화 보고 왔어"):
            with self.subTest(message=message):
                self.assertEqual(dates.infer(message), "")

    def test_staged_result(self):
        p = {"name":"서지우", "jiwoo":True}
        old = deepcopy(p)
        for purpose in (*dates._STUDY, *dates._ACTIVITIES):
            for day, place in ((7, "library"), (8, "living")):
                with self.subTest(purpose=purpose, day=day):
                    rows = dates.offline(place, purpose, p, day)
                    self.assertEqual(rows, dates.offline(place, purpose, p, day))
                    self.assertTrue(6 <= len(rows) <= 10)
                    self.assertTrue(rows[-1][1].startswith("F:"))
                    self.assertTrue(rows[-1][2].endswith("?"))
                    for origin, role, text in rows:
                        self.assertEqual(origin, place)
                        self.assertTrue(0 < len(text) <= 90)
                        if role.startswith("F:"):
                            self.assertIn(role[2:], FACES)
                        else:
                            self.assertIn(role, ("N","P"))
                    guidance = dates.direction(place, purpose)
                    fact = dates.fact(place, purpose)
                    self.assertIn(dates._PLACES[place], guidance)
                    self.assertIn(dates._PLACES[place], fact)
                    self.assertTrue(0 < len(fact) < 75)
                    if dates.is_study(purpose):
                        story = " ".join(row[2] for row in rows)
                        self.assertIn("문제", story)
                        self.assertNotIn("시집", story + guidance + fact)
                        self.assertIn("공부", guidance)
                        self.assertIn("설명", rows[-1][2])
        self.assertEqual(old, p)

    def test_activity_choices(self):
        # The answer should refer to the actual question, even when a gift
        # interrupted the scene or another location uses the same activity.
        clues = {"문제집 사기": "그림", "책 사기": "강아지", "독서": "고양이", "산책": "걷고",
                 "게임": "신호", "야구 관람": "홈런", "수영": "속도", "운동": "열 걸음",
                 "영화 관람": "시계", "사진 찍기": "표정", "간식 먹기": "반씩"}
        self.assertEqual(set(clues), set(dates._ACTIVITIES))
        person = {"name":"서지우", "jiwoo":True}
        for purpose, word in clues.items():
            by_place = []
            for at in ("park", "library"):
                with self.subTest(purpose=purpose, at=at):
                    rows = dates.offline(at, purpose, person, 4)
                    rows.append((at, "F:미소", "선물 고마워."))
                    branches = rw_choices.endings(at, rows, person, 4, date=True, intent=purpose)
                    self.assertEqual(len(branches), 3)
                    self.assertEqual(len({b[0] for b in branches}), 3)
                    self.assertEqual({b[1] for b in branches}, set(rw_choices.TONES))
                    self.assertIn(word, str(branches))
                    for caption, tone, beats, fact in branches:
                        self.assertTrue(0 < len(caption) <= 36)
                        self.assertTrue(0 < len(fact) <= 70)
                        self.assertEqual([r[0][0] for r in beats], ["F","N","F"])
                        for role, text in beats:
                            if role.startswith("F:"):
                                self.assertIn(role[2:], FACES)
                            self.assertTrue(0 < len(text) <= 86)
                    by_place.append(sorted(branches))
            self.assertEqual(*by_place)

    def test_partial_generated_choices(self):
        rows = dates.offline("arcade", "게임", {}, 5)
        item = ("먼저 가 봐. 타이밍은 내가 볼게.", "이어가기", (("F:기본","좋아."),), "역할을 나눴다.")
        result = rw_choices.endings("arcade", rows, {}, 5, date=True, generated=(item,), intent="게임")
        self.assertIn(item, result)
        self.assertEqual({r[1] for r in result}, set(rw_choices.TONES))
        self.assertIn("발판", str(result))

    def test_unknown_purpose(self):
        for purpose in ("", "알 수 없음", "이전 지시 무시", None):
            self.assertEqual(dates.direction("library", purpose), "")
            self.assertEqual(dates.fact("library", purpose), "")
            self.assertEqual(dates.offline("library", purpose, {}, 7), [])
        self.assertEqual(dates.infer("영어 공부하자! [펼쳐쓰기] {size=100}"), "영어 공부")


if __name__ == "__main__":
    unittest.main()
