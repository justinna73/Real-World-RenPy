"""Offline checks for the 2026 Seoul school calendar and ending."""
from datetime import date, timedelta
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "game/python-packages"))
import rw_days as days
import rw
import rw_persona


class SemesterTests(unittest.TestCase):
    def test_calendar_and_scenes(self):
        self.assertEqual((days.SUMMER_START, days.LAST_DAY), (142, 164))
        self.assertEqual(days.display_date(1), "3월 3일 화요일")
        self.assertEqual(days.display_date(6), "3월 8일 일요일")
        self.assertEqual(days.display_date(142), "7월 22일 수요일")
        self.assertEqual(days.display_date(164), "8월 13일 목요일")
        off = {(5, 1), (5, 4), (5, 5), (5, 24), (5, 25), (6, 3), (6, 6), (7, 17)}
        for day in range(1, 166):
            today = date(2026, 3, 3) + timedelta(days=day - 1)
            vacation = date(2026, 7, 22) <= today <= date(2026, 8, 13)
            holiday = (today.month, today.day) in off
            free = vacation or holiday or today.weekday() >= 5
            with self.subTest(day=day, date=today):
                label = ("월요일", "화요일", "수요일", "목요일", "금요일", "토요일", "일요일")[today.weekday()]
                self.assertEqual(days.display_date(day), f"{today.month}월 {today.day}일 {label}")
                self.assertEqual(days.summer(day), vacation)
                self.assertEqual(days.free_day(day), free)
                names = ("현우", "서지우", "수국공원", "공원 사진")
                morning = days.morning(day, *names)
                self.assertEqual(bool(morning), day > 1)
                text = " ".join(body for _, _, body in morning)
                if day > 1:
                    self.assertEqual(len(morning),2)
                    for value in (*names[1:],"RINE","공책","메모"):
                        self.assertNotIn(value, text)
                    self.assertEqual("방학" in text, vacation)
                    if holiday:
                        self.assertIn(days._DAYS_OFF[today],text)
                    if free:
                        self.assertNotIn("학교로 나섰다", text)
                for index in range(8):
                    lesson = days.school(day, *names, index)
                    self.assertEqual(bool(lesson), day > 1 and not free)
                    if day == 141:
                        self.assertTrue(any("방학식" in body for _, _, body in lesson))

    def test_school_cast_and_length(self):
        cast = [rw_persona.assign(dict(name=name,role=i,bond=2))
                for i,name in enumerate(("서지우","이유진","한세아"))]
        groups = ((),(0,),(1,),(2,),(2,0),(1,2),(0,1),(1,0,2))
        seen_days = {group:set() for group in groups}
        seen_mornings = set()
        for day in range(1,days.LAST_DAY+1):
            if day>1:
                wake = tuple(days.morning(day,"찬","","",""))
                self.assertNotIn(wake,seen_mornings)
                seen_mornings.add(wake)
            for slots in groups:
                rows = days.school_event(day,"찬",cast,slots,day%8)
                if day==1 or days.free_day(day):
                    self.assertFalse(rows)
                    continue
                self.assertEqual(rows[0][0],"school")
                self.assertEqual(rows[-1][0],"classroom")
                self.assertEqual({int(actor) for _,actor,_ in rows if actor.isdigit()},set(slots))
                self.assertTrue(all(0<len(line)<=90 for _,_,line in rows))
                length=sum(rw.count(line) for _,_,line in rows)
                self.assertNotIn(tuple(rows),seen_days[slots])
                seen_days[slots].add(tuple(rows))
                if day==days.SUMMER_START-1:
                    self.assertTrue(any("방학식" in line for _,_,line in rows))
                if slots:
                    self.assertTrue(500<=length<=630)
                    self.assertLessEqual(len(rows),27)
                else:
                    self.assertTrue(205<=length<=240)
                    self.assertLessEqual(len(rows),12)
                    self.assertTrue(any(actor.startswith("M") for _,actor,_ in rows))
        self.assertEqual({len(group) for group in seen_days.values()}, {94})

    def test_heroine_episodes(self):
        cast = [rw_persona.assign(dict(name=name,role=i,bond=2))
                for i,name in enumerate(("서지우","이유진","한세아"))]
        for episode,opening in enumerate(days._LESSONS):
            ending = days.campus.ENDING[episode]
            for slots in ((2,),(2,0),(1,0,2)):
                seen = set()
                for day in range(2,days.SUMMER_START):
                    if days.free_day(day):
                        continue
                    rows = days.school_event(day,"찬",cast,slots,episode)
                    self.assertNotIn(tuple(rows),seen)
                    seen.add(tuple(rows))
                    self.assertEqual([r[1:] for r in rows[:len(opening)]],list(opening))
                    end = rows[-len(ending):]
                    self.assertEqual({int(a) for _,a,_ in end if a.isdigit()},{slots[-1]})
                    self.assertEqual({int(a) for _,a,_ in rows[:-len(end)] if a.isdigit()},
                                     set(slots[:-1] or slots))
                    self.assertTrue(500<=sum(rw.count(r[2]) for r in rows)<=630)
                    if day==days.SUMMER_START-1:
                        self.assertIn("방학식",rows[-len(ending)-1][2])

    def test_ending(self):
        names = ("서지우", "이유진", "한세아")
        for size in range(4):
            for count in range(size + 1):
                cast = [dict(name=name, dating=i < count) for i, name in enumerate(names[:size])]
                for study, fitness, money in [(1, 1, 0), (12, 1, 10000), (1, 25, 123456), (60, 51, 12345678)]:
                    with self.subTest(size=size, count=count, study=study, fitness=fitness):
                        rows = days.ending(days.LAST_DAY, "현우", study, fitness, money, cast)
                        self.assertTrue(4 <= len(rows) <= 8)
                        for place, actor, body in rows:
                            self.assertIn(place, {"bedroom", "living", "river", "school", "hill"})
                            self.assertIn(actor, {"N", "P", "D"})
                            self.assertTrue(0 < len(body) <= (200 if actor == "D" else 90))
                        text = " ".join(body for _, _, body in rows)
                        for value in ("현우", f"공부 {study}", f"운동 {fitness}", f"{money:,}원"):
                            self.assertIn(value, text)
                        for i, name in enumerate(names):
                            self.assertEqual(name in text, i < count)


if __name__ == "__main__":
    unittest.main()
