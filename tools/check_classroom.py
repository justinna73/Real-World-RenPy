"""Run with python -B tools/check_classroom.py."""
from collections import Counter
import json
from pathlib import Path
import random
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "game" / "python-packages"))
import rw
import rw_classroom as school
import rw_life as life


class Classroom(unittest.TestCase):
    def setUp(self):
        self.cast = [life.jiwoo()]
        for i, name in enumerate(("손유리", "배다솔"), 1):
            self.cast.append(dict(rw.generate(random.Random(123 + i), self.cast, i, 0),
                                  name=name, same_school=True, events=["2일: " + name + "의 비밀"]))

    def test_school_flag(self):
        self.assertTrue(school.eligible({"name": "서지우"}))
        self.assertTrue(school.eligible({"jiwoo": True, "same_school": False}))
        self.assertTrue(school.eligible({"bio": "서울 하늘고 학생"}))
        self.assertFalse(school.eligible({"bio": "하늘고 출신", "same_school": False}))
        self.assertFalse(school.eligible({"bio": "서울의 고등학생"}))
        self.assertFalse(school.eligible(None))

    def test_cast(self):
        rng = random.Random(37)
        self.assertEqual([], school.draw(rng, [], None))
        self.assertEqual([], school.draw(rng, [{"same_school": False}], []))
        previous = None
        counts = Counter()
        for _ in range(10000):
            slots = school.draw(rng, self.cast, previous)
            self.assertEqual(slots, sorted(set(slots)))
            self.assertNotEqual(slots, previous)
            previous = slots
            counts[len(slots)] += 1
        self.assertTrue(counts[1] > counts[2] > counts[3] > 0)
        self.assertTrue(100 <= counts[0] <= 1200)
        self.cast[1]["same_school"] = False
        for _ in range(100):
            slots = school.draw(rng, self.cast, previous)
            self.assertNotIn(1, slots)
            self.assertNotEqual(previous, slots)
            previous = slots
        self.cast[0] = None
        rare = [school.draw(rng, self.cast, [2]) for _ in range(100)]
        self.assertTrue([] in rare and [2] in rare)
        self.assertTrue(all(slots in ([], [2]) for slots in rare))

    def prompt(self, slots, episode=1, part="", day=3):
        part_plan = dict(slot=2, day=day, place="river", date=True, time="16시")
        story = "1|시작|전체|서울 자취\n2|약속|손유리|유리의 약속\n2|발견|배다솔|책갈피를 봤다"
        return school.request(day, "경민", self.cast, slots, episode, story, "차분하게", part, 612, part_plan)

    def test_context(self):
        self.cast[2]["messages"] = [(1, True, "옛날 비밀"), (2, True, "필름 꺼냈어?"),
                                     (2, False, "사진은 내일 보여 줄게.", (3, "00:10"))]
        self.cast[1]["messages"] = [(2, True, "보내면 안 되는 내용")]
        text = self.prompt([2])
        data = json.loads(text.split("\n자료 ")[-1])
        self.assertEqual({"학생2": rw.memory(self.cast[2])}, data["학생"])
        self.assertIn("학생2: 배다솔", text)
        for phrase in ("학생0", "학생1", "서지우", "손유리", "옛날 비밀", "보내면 안 되는 내용"):
            self.assertNotIn(phrase, text)
        for phrase in ("강변 산책로", "16시", "한글 음절 612", "사진은 내일", "책갈피", "경민", "차분하게", "3월 5일"):
            self.assertIn(phrase, text)
        self.assertNotIn("배다솔", self.prompt([]))
        followup = self.prompt([2], part="아까 그 사진 어디 있어?")
        self.assertIn("아까 그 사진 어디 있어?", followup)
        self.assertNotIn("사진은 내일", followup)
        topic = lambda text: json.loads(text.split("\n자료 ")[-1])["오늘소재"]
        self.assertEqual(topic(text), topic(followup))
        self.assertEqual(len({topic(self.prompt([2], i)) for i in range(8)}), 8)
        self.assertGreater(len({topic(self.prompt([2], day=i)) for i in range(3, 21)}), 1)

    def test_stream(self):
        stream = ["묘사: 누군가 문을 두드렸다.", "학생2：누구야?", "학생0: 등장하지 않는다.",
                  "**학생 2:** 누구야! ", "친구 A: 나야.", "나: 문 좀 열어 줄래?",
                  "독백: 갑자기 낯선 기분이 들었다.", "기억: 발견|옆 반에서 온 친구였다."]
        rows = []
        for line in stream:
            rows, total, summary = school.parse(line, [2], rows)
            self.assertTrue(rows)
            self.assertEqual(total, sum(rw.count(body) for _, _, body in rows))
        self.assertEqual([r[1] for r in rows], ["N", "2", "Mboy", "P", "D"])
        self.assertTrue(all(r[0] == "classroom" for r in rows))
        self.assertEqual("발견|옆 반에서 온 친구였다.", summary)
        self.assertEqual((rows, total, summary), school.parse("\n".join(stream), [2]))
        self.assertEqual(([], 0, ""), school.parse("학생1: 안녕\n친구: 안녕", []))
        self.assertEqual("Mboy", school.parse("친구A: 반갑다.", [])[0][0][1])

    def test_budget(self):
        source = "\n".join("학생1: %d "%i + "아" * 39 for i in range(151))
        rows, total, _ = school.parse(source, [1], target=6000)
        self.assertEqual(total, rw.STORY_LENGTH)
        self.assertEqual(total, sum(rw.count(row[2]) for row in rows))
        self.assertEqual(school.parse("", [1], rows, target=15)[1], 15)
        self.assertEqual(school.parse("학생1: 오버워치 라인은 안 돼.", [1])[0][0][2], "오X워치 RINE은 안 돼.")
        with self.assertRaises(ValueError):
            school.parse("나" * 80001, [])

    def test_short_day(self):
        goals = set()
        for seed in range(60):
            enrolled = school.goal(random.Random(seed), [0])
            goals.add(enrolled)
            self.assertEqual(enrolled,school.goal(random.Random(seed), [1,2]))
            self.assertEqual(enrolled*2//5,school.goal(random.Random(seed), []))
        self.assertEqual(goals,{600,800,1100,1500,2000,2500})
        self.assertEqual(200,school.minimum([]))
        self.assertEqual(500,school.minimum([0]))
        self.assertEqual(1000,school.maximum([]))
        self.assertEqual(2500,school.maximum([0]))
        self.assertEqual(100,school.remaining([],240,185))
        self.assertEqual(250,school.remaining([0],600,475))
        self.assertEqual(275,school.remaining([0],1200,925))
        self.assertEqual(300,school.remaining([],1500,700))
        self.assertEqual(500,school.remaining([0],3000,2000))
        source = "\n".join("친구A: %d "%i + "아"*40 for i in range(130))
        self.assertEqual(1000,school.parse(source,[])[1])
        self.assertEqual(rw.STORY_LENGTH,school.parse(source,[0])[1])
        for slots,limit in (([],3200), ([0],8000)):
            prompt=self.prompt(slots)
            with patch.object(rw,"_generate",return_value=(True,"ok")) as generate:
                rw.request(prompt)
                self.assertEqual(generate.call_args.args[-1],limit)


if __name__ == "__main__":
    unittest.main()
