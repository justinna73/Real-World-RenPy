"""Run with python -B tools/check_choices.py."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "game" / "python-packages"))
import rw
import rw_arrival as arrival
import rw_choices as choices
import rw_days
import rw_extra
import rw_life


class Endings(unittest.TestCase):
    def branches(self, place, rows, first=False, date=False, expected=None, generated=()):
        p = rw_life.jiwoo()
        before = list(rows)
        args = (place, rows, p, 7, first, date, generated)
        branches = choices.endings(*args)
        self.assertEqual(branches, choices.endings(*args))
        self.assertEqual(before, rows)
        self.assertEqual(len(branches), 3)
        self.assertEqual({branch[1] for branch in branches},set(arrival.TONES))
        self.assertEqual(len({branch[0] for branch in branches}), 3)
        self.assertEqual(len({branch[-1] for branch in branches}), 3)
        for caption,tone,lines,note in branches:
            self.assertTrue(0 < len(caption) <= 32)
            self.assertTrue(0 < len(note) <= 70)
            self.assertGreaterEqual(len(lines), 3)
            self.assertIn("N",[actor for actor,_ in lines])
            self.assertTrue(lines[0][0].startswith("F:"))
            for actor,body in lines:
                if actor != "N":
                    self.assertIn(actor.partition(":")[2],rw.FACES)
                self.assertTrue(0 < len(body) <= 85)
                self.assertNotIn("직접 입력",body+caption+note)
                self.assertNotIn("호감도",body+caption+note)
            if expected is not None:
                self.assertIn(expected,note)
            gain = choices.gain(tone,date,2)
            self.assertEqual(gain, (4+int(date),0,-2)[arrival.TONES.index(tone)])
            outcome = rw.remember(p,7,note,gain)
            self.assertEqual(outcome["warmth"],p["warmth"]+gain)
            self.assertIn(note,rw.memory(outcome))
            self.assertNotIn(note,rw.memory(p))
        return branches

    def test_branch_coverage(self):
        self.assertEqual(set(choices._DETAILS),set(choices._PATHS))
        self.assertEqual(set(choices._FRAME),set(choices._PATHS))
        self.assertEqual(set(choices._LAST),set(choices._PATHS))
        for place, variants in choices._DETAILS.items():
            self.assertEqual(len(variants),len(choices._PATHS[place]))
            for entry in choices._PATHS[place]:
                self.assertEqual(len(entry.split("|")),5)
        for module in (rw_days,rw_extra):
            for place,variants in module._OUTINGS.items():
                for i in range(len(variants)):
                    rows=module.outing(place,"배다솔","사진",i,False)
                    self.branches(place,rows,expected=choices._PATHS[place][i].split("|")[0])
        for place,(_,first,scene,last) in rw_life.DATES.items():
            rows=[(place,"F",first),(place,"N",scene),(place,"F",last)]
            expected=choices._PATHS[place][0 if place=="living" else -1].split("|")[0]
            self.branches(place,rows,date=True,expected=expected)
        for book, keyword in (("one","사진"),("two","요")):
            source=(Path(__file__).resolve().parents[1]/"game"/("intro_"+book+".txt")).read_text(encoding="utf-8-sig")
            rows=arrival.first(source,"park","수국공원","현",{"name":"이서연"})
            branches=self.branches("park",rows,first=True)
            self.assertTrue(any(keyword in x[0] for x in branches))
            self.assertTrue(all(len(x[2])>=3 for x in branches))

    def test_streamed_branches(self):
        raw = (
            "선택: 다가가기|같이 종이를 펴 보자.|왼쪽 좀 잡아 줘.|그 애가 종이 끝을 폈다.|와, 글자가 보여!|둘이 쪽지를 폈다.\n"
            "선택: 이어가기|여기 날짜는 며칠이야?|잠깐만.|그 애가 종이를 뒤집었다.|어제네.|뒷면에서 날짜를 확인했다.\n"
            "선택: 밀어내기|종이 하나에 웬 유난이야?|그렇게 보여?|종이가 주머니로 사라졌다.|나중에 읽을게.|서운해하며 종이를 접었다.")
        generated=arrival.endings(raw,rw_life.jiwoo(),"현우")
        self.assertEqual(len(generated),3)
        full=self.branches("park",[],generated=generated)
        self.assertCountEqual(full,generated)
        partial=self.branches("park",[],generated=generated[:1])
        self.assertIn(generated[0],partial)
        self.assertFalse(arrival.endings(arrival.INSTRUCTIONS))
        for bad in ("선택: 다가가기|아직 미완성|대답", "선택: 999|고마워|아니야|손을 흔들었다|잘 가|손을 흔듦",
                    raw.splitlines()[0].replace("같이 종이를 펴 보자.","직접 입력하기"),
                    raw.splitlines()[0].replace("왼쪽 좀 잡아 줘.","나는 제천 출신이야."),
                    raw.splitlines()[0].replace("와, 글자가 보여!","내일부터 우리 사귀자.")):
            self.assertEqual(arrival.endings(bad,rw_life.jiwoo(),"현우"),[])

    def test_location_bonus_and_order(self):
        orders=set()
        for day in range(1,7):
            b=choices.endings("river",[],{},day)
            orders.add(tuple(row[1] for row in b))
        self.assertEqual(len(orders),6)
        for is_date in (True,False):
            for bonus in range(4):
                self.assertEqual([choices.gain(t,is_date,bonus) for t in arrival.TONES],
                                 [2+int(is_date)+bonus,0,-2])
        self.assertIn("사귀자","".join(t for _,t in choices.confession(rw_life.jiwoo())))

    def check(self, pairs):
        self.assertTrue(2 <= len(pairs) <= 4)
        self.assertEqual(len(pairs), len({p for p, _ in pairs}))
        self.assertEqual(len(pairs), len({r for _, r in pairs}))
        for line, reply in pairs:
            self.assertTrue(0 < rw.count(line) <= 36)
            self.assertGreater(rw.count(reply), 0)
            for phrase in ("다음에도 같이 오자", "조심히 들어가", "사 줄게", "약속하자"):
                self.assertNotIn(phrase, line + reply)

    def test_all_episodes(self):
        for module in (rw_days, rw_extra):
            for place, variants in module._OUTINGS.items():
                for i in range(len(variants)):
                    for new in (False, True):
                        rows = module.outing(place, "배다솔", "사진", i, new)
                        pairs = choices.suggestions(place, rows, {"name": "배다솔"}, 2, first=new)
                        self.check(pairs)
                        self.assertIn(pairs[0], [(p, r) for _, p, r in choices._DETAILS[place]], (place, i))
                        if new:
                            self.assertTrue(any(pair in choices._FIRST for pair in pairs))

    def test_all_dates(self):
        self.assertEqual(set(rw_life.DATES), set(choices._PLACES))
        self.assertEqual(18, len(choices._PLACES))
        for place, (_, first, scene, last) in rw_life.DATES.items():
            rows = [(place, "F", first), (place, "N", scene), (place, "F", last)]
            pairs = choices.suggestions(place, rows, {}, 12, date=True)
            self.check(pairs)
            self.assertTrue(any(pair in choices._CLOSE for pair in pairs))
            self.assertIn(pairs[0], [(p, r) for _, p, r in choices._DETAILS[place]], place)

    def test_no_context(self):
        for place in list(choices._PLACES) + ["school", "classroom", "unknown", None]:
            baseline = choices.suggestions(place, [], None, 8)
            self.check(baseline)
            self.assertEqual(baseline, choices.suggestions(place, [], None, 8))
            self.assertNotEqual(baseline, choices.suggestions(place, [], None, 9))

    def test_last_detail(self):
        rows = [("market", "F", "소보로가 좋지."), ("market", "F", "저건 고슴도치야.")]
        self.assertIn("토끼", choices.suggestions("market", rows, {}, 1)[0][0])
        self.assertEqual(len(rows), 2)


if __name__ == "__main__":
    unittest.main()
