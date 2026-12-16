"""Offline checks for the Seoul story, RINE and the school-life economy."""
import json
from datetime import date, timedelta
from pathlib import Path
import random
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "game/python-packages"))
import rw
import rw_life as life
import rw_days as days
import rw_extra as extra

rw.PLACES.update(extra.PLACES)


def roster(seed=0):
    rng = random.Random(seed)
    people = [life.jiwoo()]
    for i in (1, 2):
        people.append(life.newcomer(rng, people, i))
    return people


class LifeTests(unittest.TestCase):
    def test_cast_and_locations(self):
        for seed in range(100):
            people = roster(seed)
            self.assertEqual(people[0], life.jiwoo())
            self.assertEqual(people[0]["name"], "서지우")
            self.assertEqual(people[0]["color"], 4)
            for field in ("name", "back", "front", "color", "tint"):
                self.assertEqual(len({p[field] for p in people}), 3)
            for p in people:
                self.assertFalse(p["dates"] or p["dating"] or p["events"])
                self.assertIn(p["favorite"], range(len(life.GIFTS)))
        self.assertEqual(set(life.SPOTS) | set(extra.PLACES) | {"living"}, set(life.DATES))
        self.assertEqual(set(extra.PLACES), set(extra.DATES))
        self.assertEqual(set(extra.PLACES), set(extra.ALIASES))
        for spot, date in life.DATES.items():
            self.assertEqual(len(date), 4)
            self.assertTrue(all(s.strip() for s in date))
            self.assertEqual(date[0], rw.PLACES[spot])
        for spot in life.SPOTS:
            self.assertTrue(days.outing(spot,"서지우","게임",0,False))
        for spot, _ in life.ACTIVITIES.values():
            self.assertIn(spot, rw.PLACES)

    def test_progression(self):
        for kind in life.ACTIVITIES:
            limits = (50000, 100000, 200000) if kind == "job" else (5, 20, 50)
            self.assertEqual(life.level_for(kind, 0), 1)
            for level, threshold in enumerate(limits, 2):
                self.assertEqual(life.level_for(kind, threshold-1), level-1)
                self.assertEqual(life.level_for(kind, threshold), level)
            self.assertEqual(life.level_for(kind, 1000000), 4)
            for level in range(1, 5):
                for score in range(101):
                    expected = next(g for g, cutoff in zip("SABCF", (100, 90, 70, 50, 0)) if score >= cutoff)
                    grade, amount = life.reward(kind, score, level)
                    self.assertEqual(grade, expected)
                    if score:
                        previous = life.reward(kind, score - 1, level)
                        self.assertEqual(amount > previous[1], grade != previous[0])
                        self.assertGreaterEqual(amount, previous[1])
                    if level > 1 and (grade != "F" or kind == "job"):
                        self.assertGreater(amount, life.reward(kind, score, level-1)[1])
                self.assertEqual(life.reward(kind, 0, level)[1] > 0, kind == "job")
            for invalid in (0, 5):
                self.assertRaises(ValueError, life.reward, kind, 100, invalid)

    def test_gifts_and_relationships(self):
        for p in roster():
            for index, (_, price, points) in enumerate(life.GIFTS):
                self.assertGreater(price, 0)
                interest = life.interest_category(p)==life.gift_category(index)
                normal = 1 + int(points>=7) + int(points>=12) + int(interest)
                self.assertEqual(life.gift_bond(p, index), normal + int(index==p["favorite"]))
                self.assertEqual(life.gift_bond(dict(p, favorite=index), index), normal + 1)
            for bond in range(6):
                q = dict(p, bond=bond, dates=0, met_day=1)
                self.assertEqual(life.eligible(q), bond >= 2)
                self.assertFalse(life.eligible(q, serious=True))
                self.assertEqual(life.eligible(dict(q, dates=1), serious=True), bond == 5)
                self.assertFalse(life.eligible(dict(q, dates=1, dating=True), serious=True))
        p = life.jiwoo()
        for change, warmth in ((1,9), (3,12), (99,19), (-99,0)):
            p = rw.remember(p, 1, "이야기", change)
            self.assertEqual((p["warmth"], p["bond"]), (warmth, warmth//4))

    def test_legacy_favorites(self):
        for name, expected in (("서지우", 1), ("김다온", 0)):
            for old in (dict(name=name, bond=2), dict(name=name, bond=3, warmth=12, favorite_known=True)):
                p = life.migrate(old)
                self.assertNotIn("favorite", old)
                self.assertEqual(p["favorite"], expected)
                self.assertIn(life.GIFTS[p["favorite"]][0], life.favorite_line(p))
                self.assertEqual(life.migrate(p), p)
                last = len(life.GIFTS) - 1
                self.assertEqual(life.migrate(dict(p, favorite=last))["favorite"], last)
                for invalid in (None, -1, len(life.GIFTS), "1", True):
                    self.assertEqual(life.migrate(dict(p, favorite=invalid))["favorite"], expected)

    def test_rine_time_and_negation(self):
        for phrase, destination in (
            ("내일 학교 끝나고 수족관 갈래?", "aquarium"),
            ("학교 마치고 롯데월드 가자", "fun"),
            ("내일 학교 수업 후에 야구장 갈까?", "stadium"),
            ("내일 학교에서 만나자", "school"),
            ("내일 학교 후문에서 보자", "school"),
            ("내일 학교 끝나고 교문에서 보자", "school"),
            ("내일 미술관에서 만나면 안 돼?", "museum"),
        ):
            self.assertEqual(life.invite_text(phrase), destination, phrase)
            self.assertFalse(life.cancel_invite(phrase), phrase)
        self.assertTrue(life.wants_invite("내일 학교 끝나고 같이 놀래?"))
        self.assertIsNone(life.invite_text("내일 학교 끝나고 같이 놀래?"))
        self.assertEqual(life.invite_text("수족관", "좋아! 어디서 만날까?"), "aquarium")
        for phrase in ("약속 취소하지 말자", "내일 약속 취소 안 해", "친구랑 게임 잘 안돼",
                       "안 돼", "친구랑 게임하다가 주문을 취소했어"):
            self.assertFalse(life.cancel_invite(phrase), phrase)
            self.assertIsNone(life.invite_text(phrase), phrase)
        for phrase in ("약속 취소하자", "취소", "내일은 못 가", "내일 공원에 못 가", "내일 만나지 말자",
                       "내일 서울숲역에서 만나지 마", "내일 약속을 미루자"):
            self.assertTrue(life.cancel_invite(phrase), phrase)
            self.assertFalse(life.wants_invite(phrase), phrase)
            self.assertIsNone(life.invite_text(phrase), phrase)

    def test_destination_requirements(self):
        # Minimum bond, study, fitness and cash. Satisfy all requirements at once.
        required = {
            "library": (3,10,0,50000), "pool": (3,0,10,50000), "arcade": (3,0,0,50000),
            "botanical": (4,20,0,100000), "cinema": (3,0,0,50000), "stadium": (4,0,20,100000),
            "museum": (4,20,0,100000), "aquarium": (4,0,0,100000),
            "fun": (5,0,30,250000), "beach": (5,30,30,250000),
        }
        self.assertEqual(set(required), set(extra.PLACES))
        for spot in life.SPOTS:
            self.assertTrue(extra.eligible(spot, 1, 0, 0, 0))
            self.assertEqual(extra.hint(spot), "")
        for spot, values in required.items():
            with self.subTest(spot=spot):
                self.assertTrue(extra.eligible(spot, 1, *values[1:], values[0]))
                self.assertFalse(extra.eligible(spot, 100, 100, 100, 1000000))
                for index, value in enumerate(values):
                    if value:
                        short = list(values)
                        short[index] -= 1
                        self.assertFalse(extra.eligible(spot, 100, *short[1:], short[0]))
                hint = extra.hint(spot)
                self.assertIn(f"호감도 {values[0]}", hint)
                self.assertIn(f"{values[3]//10000}만 원", hint)
                for label, value in zip(("공부","체력"), values[1:3]):
                    self.assertEqual(label in hint, bool(value))
                    if value:
                        self.assertIn(f"{label} {value}", hint)
                self.assertLessEqual(len(hint.splitlines()), 2)
                self.assertLessEqual(max(map(len, hint.splitlines())), 13)
                for new in (True, False):
                    variants = [extra.outing(spot, "서지우", "오X워치", i, new) for i in range(2)]
                    self.assertNotEqual(*variants)
                    for rows in variants:
                        self.assertTrue(all(p==spot and body for p, actor, body in rows))
                        if new:
                            self.assertTrue(rows[0][1].startswith("F"))

    def test_days_and_plans(self):
        self.assertEqual(life.invite_text('내일 수목공원에서 만날래?'),'park')
        self.assertEqual(life.invite_text('우리 내일 서울숲역 앞에서 보자'),'station')
        self.assertIsNone(life.invite_text('내일 공원에서 못 만나'))
        self.assertIsNone(life.invite_text('오늘 강변에서 만나자'))
        self.assertEqual(life.invite_text('내일 수족관 갈래?'), 'aquarium')
        self.assertEqual(life.invite_text('수족관?', '우리 내일 어디서 만날까?'), 'aquarium')
        self.assertEqual(life.invite_text('내일 롯데월드 가자'), 'fun')
        self.assertEqual(life.invite_text('내일 놀이공원 어때?'), 'fun')
        for loc in life.DATES:
            self.assertEqual(life.invite_text('내일 '+rw.PLACES[loc]+'에서 만나자'),loc)
        for loc in life.SPOTS:
            for i in range(3):
                self.assertTrue(days.outing(loc,'서지우','게임',i,True))

    def test_school_calendar(self):
        start = date(2026, 3, 3)
        self.assertFalse(days.school(1, "찬", "", "", "", 0))
        for day in range(2, 38):
            current = start + timedelta(days=day-1)
            weekend = current.weekday() >= 5
            with self.subTest(day=day, date=current):
                for index in range(8):
                    lesson = days.school(day, "찬", "서지우", "수국공원", "공부", index)
                    self.assertEqual(bool(lesson), not weekend)
                morning = days.morning(day, "찬", "", "", "")
                self.assertTrue(morning)
                self.assertEqual(any("주말" in line for _, _, line in morning), weekend)
                if current.weekday() != 2:
                    self.assertFalse(any("수요일" in line for _, _, line in morning))
        self.assertIn("수요일", life.greeting(life.jiwoo(), 2))
        self.assertNotIn("수요일", life.greeting(life.jiwoo(), 3))

    def test_roster_snapshots(self):
        people = roster()
        people[2] = life.message(people[2], 1, True, "비공개 원문")
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            cast = root / "RealWorldCast"
            for size in (1, 2, 3):
                rw.sync(root, people[:size], "첫날")
                self.assertEqual(len(list(cast.glob("*/profile.json"))), size)
            unrelated = cast / "slot3" / "notes.txt"
            unrelated.write_text("keep", encoding="utf-8")
            for file in unrelated.parent.glob("*.json"):
                self.assertNotIn("비공개 원문", file.read_text(encoding="utf-8"))
            rw.sync(root, people[:1], "다시 시작")
            self.assertEqual(len(list(cast.glob("*/profile.json"))), 1)
            self.assertEqual(len(list(cast.glob("*/memory.json"))), 1)
            self.assertEqual(unrelated.read_text(encoding="utf-8"), "keep")
            self.assertEqual((root / "Story/timeline.txt").read_text(encoding="utf-8"), "다시 시작")
            rw.sync(root, [], "")
            self.assertFalse(list(cast.glob("*/*.json")))
            self.assertEqual(unrelated.read_text(encoding="utf-8"), "keep")
            self.assertEqual((root / "Story/timeline.txt").read_text(encoding="utf-8"), "")
            self.assertRaises(ValueError, rw.sync, root, people + [people[0]], "")

    def test_message_and_context_limits(self):
        p = life.jiwoo()
        story = rw.advance("", 1, "시작", "전체", "서울 자취")
        for day in range(1, 301):
            p = rw.remember(p, day, "함께 공부" * 45)
            story = rw.advance(story, day, "약속", p["name"], "강변으로" * 20)
            p = life.message(p, day, day % 2 == 1, "문자" * 100)
            self.assertLessEqual(len(rw.memory(p)), 1000)
            self.assertLessEqual(len(story), 2000)
            self.assertEqual(p["unread"], day % 2 == 0)
        self.assertEqual(len(p["messages"]), 300)
        self.assertEqual(life.message(p,300,True,"잘 자",(301,"00:01"))["messages"][-1][3],(301,"00:01"))
        self.assertEqual(rw.filtered("스타벅스 닌텐도 Xbox"),"스X벅스 닌X도 엑X박스")
        self.assertLessEqual(len(p["messages"][-1][2]), 140)
        plan = {"day": 301, "spot": "river"}
        for phone in (True, False):
            req = life.short_request(p, "한결", day, "서울", "장면"*200, "잘 자!", story, phone, plan)
            data = json.loads(req.splitlines()[-1])
            self.assertEqual(data["마지막말"], "잘 자!")
            self.assertEqual(data["확정약속"], plan)
            self.assertEqual(len(data["문자"]), 4 if phone else 0)
            self.assertIn("서울 자취", data["공통"])
            self.assertLessEqual(len(data["공통"]), 550)
            self.assertLessEqual(len(data["직전"]), 140)
            self.assertIn("서지우", data["친구"])

    def test_profile_validation(self):
        a, b, seed = roster()
        others = [a, b]
        request = life.profile_request(others, "강변", seed)
        self.assertIn("강변", request)
        for p in others:
            self.assertIn(p["name"], request)
        valid = dict(name="손유리", age=15, trait="밝음", bio="라인으로 인사한다",
                     hobby="Overwatch", detail="안녕!", bond=99, dating=True, jiwoo=True)
        out = life.apply_profile(seed, others, json.dumps(valid))
        self.assertEqual(out["bio"], "RINE으로 인사한다")
        self.assertEqual(out["hobby"], "오X워치")
        for key in ("bond", "dating", "jiwoo", "color", "kit"):
            self.assertEqual(out.get(key), seed.get(key))
        for key, value in (("age", 14), ("age", 18), ("age", "16"), ("age", True),
                           ("name", "서지우"), ("name", b["name"]), ("name", "A{b}"),
                           ("trait", ""), ("detail", []), ("hobby", 1)):
            bad = json.dumps(dict(valid, **{key: value}))
            self.assertRaises(ValueError, life.apply_profile, seed, others, bad)
        for bad in (None, "[]", "{}", "not JSON", '{"name":', "x" * 5000):
            self.assertRaises(ValueError, life.apply_profile, seed, others, bad)

    def test_reply_validation(self):
        self.assertEqual(rw.filtered("라인은 온라인, LINE도 offline"), "RINE은 온라인, RINE도 offline")
        text, note = life.short_result("서지우：기억나? 오버 워치 하던 날!\n기억： 라인도 같이 쓴다")
        self.assertEqual(text, "기억나? 오X워치 하던 날!")
        self.assertEqual(note, "RINE도 같이 쓴다")
        self.assertEqual(life.short_result("기억나?"), ("기억나?", ""))
        for bad in ("", None, {}, "   ", "친구:", "기억: 비밀", "기억：비밀", '{"error":"no"}', "x" * 5000):
            self.assertRaises(ValueError, life.short_result, bad)


if __name__ == "__main__":
    unittest.main(verbosity=2)
