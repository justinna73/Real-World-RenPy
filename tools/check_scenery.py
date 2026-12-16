"""Run with python -B tools/check_scenery.py. No Ren'Py or image files needed."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "game" / "python-packages"))
import rw_choices
import rw_extra
import rw_life
import rw_scenery as scenery


STOPS = {
    "library": ("독서",), "pool": ("물미끄럼틀",),
    "arcade": ("북",), "cinema": ("스크린",),
    "aquarium": ("펭귄", "해파리"), "fun": ("회전목마", "대관람차"),
    "stadium": ("간식", "상단"), "botanical": ("연못", "공중 산책로"),
    "museum": ("액자", "옥상 정원"), "beach": ("물웅덩이", "빨간 등대"),
}


def visit(place, before, after, streamed=False, first=False):
    stages = []
    stage = 1
    for phase, lines in (("out", before), ("end", after)):
        for pos, body in enumerate(lines):
            total = pos + 1 if streamed else len(lines)
            stage = scenery.step(place, phase, pos, total, body, stage, first)
            stages.append(stage)
    return stages


class Scenery(unittest.TestCase):
    def test_routes_and_early_arrivals(self):
        self.assertEqual(set(STOPS), set(rw_extra.PLACES))
        for place, stops in STOPS.items():
            prompt = scenery.direction(place)
            self.assertLess(len(prompt), 220)
            self.assertTrue(prompt.startswith("\n"))
            self.assertEqual(scenery.transition(place, 1), "")
            self.assertEqual(scenery.transition(place, len(stops)+2), "")
            for stage, word in enumerate(stops, 2):
                with self.subTest(place=place, stage=stage):
                    self.assertIn(word, prompt)
                    text = scenery.transition(place, stage)
                    self.assertTrue(0 < len(text) <= 80)
                    phase = "out" if stage == 2 else "end"
                    self.assertEqual(scenery.step(place, phase, 1, 40, text, stage-1), stage)
                    self.assertEqual(scenery.step(place, phase, 1, 40, text, stage), stage)

    def test_all_local_date_branches_and_confessions(self):
        person = rw_life.jiwoo()
        for place, (_, opening, action, closing) in rw_extra.DATES.items():
            rows = [(place, "F", opening), (place, "P", "기다렸어?"),
                    (place, "N", action), (place, "F", closing),
                    (place, "D", "휴대폰 화면에서 보던 약속이 나란히 걷는 두 사람의 시간이 됐다.")]
            before = [text for _, _, text in rows]
            ends = [[caption] + [text for _, text in beats]
                    for caption, _, beats, _ in rw_choices.endings(place, rows, person, 7, date=True)]
            ends.append([text for _, text in rw_choices.confession(person)])
            for after in ends:
                with self.subTest(place=place, caption=after[0]):
                    self.assert_complete(place, before, after)

    def assert_complete(self, place, before, after, **kwargs):
        stages = visit(place, before, after, **kwargs)
        self.assertEqual(stages, sorted(stages))
        self.assertEqual(set(stages), set(range(1, len(STOPS[place])+2)))
        self.assertEqual(stages[0], 1)
        self.assertEqual(stages[len(before)-1], 2)

    def test_buffered_and_incremental_fallbacks(self):
        for place in STOPS:
            for streamed in (True, False):
                for first in (True, False):
                    before = ["그래?"] * 32
                    after = ["나도."] * 18
                    self.assert_complete(place, before, after, streamed=streamed, first=first)
                    self.assert_complete(place, before[:4], after[:3], streamed=streamed, first=first)
        stages = visit("fun", ["저기."]*12, ["응."]*8)
        self.assertEqual(stages, [1]*6 + [2]*10 + [3]*4)

    def test_plans_and_previous_landmarks_do_not_force_a_move(self):
        for place, text, stage in (
                ("cinema", "매표소에서 표 두 장을 받았다.", 1),
                ("fun", "목마르지 않아?", 1),
                ("beach", "소라야, 안녕.", 1),
                ("aquarium", "가오리가 바로 눈앞에 보였다.", 1),
                ("aquarium", "펭귄은 이따 보러 갈까?", 1),
                ("fun", "다음에 대관람차도 같이 타자.", 2),
                ("museum", "아직도 액자를 들여다보고 있네.", 2)):
            pos = 1 if "목마르지" in text or "소라야" in text else 7
            phase = "out" if stage == 1 else "end"
            with self.subTest(place=place, text=text):
                self.assertEqual(scenery.step(place, phase, pos, 12, text, stage), stage)

    def test_stage_order_and_recovery(self):
        self.assertEqual(scenery.step("beach", "out", 0, 30, "조개껍데기다.", 1), 1)
        self.assertEqual(scenery.step("beach", "out", 14, 18, "등대가 보였다.", 2), 2)
        self.assertEqual(scenery.step("beach", "end", 1, 34, "모래성을 쌓았다.", 3), 3)
        self.assertEqual(visit("beach", ["여기야!"], ["응.", "기다렸어?"]), [1, 2, 3])
        self.assertEqual(scenery.step("pool", "end", 1, 8, "", 3), 2)
        self.assertEqual(scenery.step("pool", "home", 5, 8, "워터슬라이드", 1), 1)
        self.assertEqual(scenery.direction("park"), "")
        self.assertEqual(scenery.transition("park", 2), "")
        self.assertEqual(scenery.step("park", "end", 8, 9, "등대", 2), 1)


if __name__ == "__main__":
    unittest.main()
