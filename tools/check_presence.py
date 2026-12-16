"""Run offline with python -B tools/check_presence.py."""
from pathlib import Path
import sys
from textwrap import dedent
from types import SimpleNamespace
import unittest

GAME = Path(__file__).resolve().parents[1] / "game"
sys.path.insert(0, str(GAME / "python-packages"))
import rw_classroom as classroom
import rw_presence as presence

CAST = [{"name": "서지우"}, {"name": "배다솔"}, {"name": "최시은"}]
SLOTS = [0, 1, 2]


def line(actor, text, place="classroom"):
    return place, actor, text


class Presence(unittest.TestCase):
    def test_early_entrances_and_exits(self):
        rows = [line("N", "누군가 교실 뒷문을 열었다."),
                line("N", "서지우가 내 옆에 앉았다."),
                line("Mboy", "어, 둘이 벌써 왔어?"),
                line("P", "다솔아, 이거 잠깐 봐 줄래?"),
                line("N", "연필 두 자루가 바닥에 떨어졌다."),
                line("1:당황", "앗, 내 거야!"),
                line("0:장난", "어쩐지 본 것 같더라."),
                line("N", "다솔이가 자기 반으로 돌아갔다."),
                line("Mboy", "잘 가!"),
                line("P", "다솔이가 두고 간 연필인데 어쩌지?"),
                line("N", "지우도 교실을 나갔다."),
                line("N", "지우가 다시 들어왔다."),
                line("N", "내려오니 벌써 해가 졌다.", "school"),
                line("N", "지우가 문을 열고 들어왔다.", "living")]
        expected = [[], [0], [0], [0,1], [0,1], [0,1], [0,1], [0], [0], [0], [], [0], [], []]
        for pos, seats in enumerate(expected):
            with self.subTest(pos=pos):
                self.assertEqual(presence.school(rows, pos, SLOTS, CAST)[0], seats)
        self.assertEqual(classroom.witnessed(rows, SLOTS, CAST), [0, 1])
        self.assertEqual(classroom.witnessed(rows[:3], SLOTS, CAST), [0])
        self.assertEqual(classroom.witnessed(rows, [], CAST), [])

    def test_physical_cues_and_boundaries(self):
        for actor, text, expected in (
            ("N", "지우는 내 쪽을 보고 웃었다.", [0]),
            ("N", "옆 반 배다솔이 들어왔다.", [1]),
            ("N", "내 앞에 서 있는 건 최시은.", [2]),
            ("N", "지우와 다솔이가 나란히 다가왔다.", [0,1]),
            ("N", "내가 지우에게 연필을 건넸다.", [0]),
            ("N", "교실 뒷문에서 누가 나를 불렀다. 4반 배다솔. 눈이 마주치자 내 쪽으로 곧장 걸어왔다.", [1]),
            ("P", "지우야, 도와줄래?", [0]),
            ("P", "지우야, 내일도 같이 올래?", [0]),
            ("P", "어? 지우도 여기 있었네!", [0]),
            ("P", "다솔이도 같이 해 볼래?", [1]),
            ("Mboy", "시은아, 잠깐!", [2]),
            ("2:미소", "오래 기다렸어?", [2]),
            ("P", "지우가 어디 있어?", []),
            ("P", "지우한테 문자 왔어?", []),
            ("P", "지우가 내일도 올까?", []),
            ("N", "지우가 보낸 메시지를 보고 웃었다.", []),
            ("N", "지우한테 온 RINE 알림을 바라봤다.", []),
            ("N", "지우가 어제 손을 흔들던 게 떠올랐다.", []),
            ("N", "지우는 아직 오지 않았다.", []),
            ("N", "지우가 준 연필을 꺼냈다.", []),
            ("N", "지우의 빈자리를 바라봤다.", []),
            ("N", "칠판에 남은 글자를 지우는 중에 누가 손을 들었다.", []),
            ("N", "지우개를 들어 올렸다.", []),
            ("D", "지우가 옆에 있으면 좋겠다.", []),
            ("N", "김지우가 손을 흔들었다.", []),
        ):
            with self.subTest(text=text):
                self.assertEqual(presence.step(CAST, SLOTS, [], actor, text), expected)
        self.assertEqual(presence.step(CAST, [1], [], "N", "지우가 내 옆에 앉았다."), [])
        self.assertEqual(presence.step(CAST, [1], [], "N", "여자애가 내 앞에 섰다.", anonymous=True), [1])
        twins = [CAST[0], {"name": "김지우"}]
        self.assertEqual(presence.step(twins, [0,1], [], "N", "지우가 손을 흔들었다."), [])
        self.assertEqual(presence.step(twins, [0,1], [], "N", "김지우가 내 옆에 앉았다."), [1])

    def test_stream_and_seating(self):
        transcript = ("묘사: 지우가 팔꿈치로 나를 툭 쳤다.\n친구A: 나도 보여 줘.\n"
                      "나: 다솔아, 네 것도 좀 보자.\n학생2: [장난] 내 거는?\n친구A: 다 여기 있었네!")
        rows = []
        for number, row in enumerate(transcript.splitlines()):
            rows, _, _ = classroom.parse(row, SLOTS, rows)
            seats, heard = presence.school(rows, len(rows)-1, SLOTS, CAST)
            self.assertEqual(seats, [[0], [0], [0,1], SLOTS, SLOTS][number])
            self.assertEqual(seats, heard)
            count = len(seats) + int(rows[-1][1].startswith("M"))
            xs = [presence.position(i,count) for i in range(count)]
            self.assertEqual(xs, sorted(set(xs)))
            self.assertTrue(all(.12 <= x <= .88 for x in xs))

    def test_actual_stage_helper(self):
        # Small store stand-in, no Ren'Py installation or graphical session.
        stage = (GAME / "cast.rpy").read_text(encoding="utf-8-sig")
        ns = dict(scene_type="intro", actor="N", visible_cast=[], friends=CAST,
                  rw_class_slots=SLOTS, body="지우가 앞에 서 있다.", partner=1,
                  male="", rw_mood="", rw=SimpleNamespace(FACES=()), place="classroom",
                  night=False, rw_evening_out=False, rw_backdrop=("classroom",False), previous="classroom",
                  rw_first_meet=False, rw_onstage=())
        exec(dedent(stage.split("init python:",1)[1].split("label rw_exit_cast:",1)[0]), ns)
        stage_presence = ns["rw_stage_presence"]
        stage_presence()
        self.assertEqual(ns["visible_cast"], [])
        rows = [line("N", ns["body"]), line("Mboy","뭐 해?"), line("P","연필을 찾고 있어.")]
        ns.update(scene_type="school", rows=rows, pos=1, actor="Mboy", male="boy")
        stage_presence()
        self.assertEqual((ns["visible_cast"], ns["male"], ns["partner"]), ([0],"boy",0))
        ns.update(pos=2, actor="P")
        stage_presence()
        self.assertEqual((ns["visible_cast"], ns["male"]), ([0],""))
        ns.update(scene_type="out", actor="Mboy2", male="boy2", rw_onstage=(0,), visible_cast=[])
        stage_presence()
        self.assertEqual((ns["visible_cast"], ns["male"]), ([0],"boy2"))
        ns.update(place="bedroom", actor="N", male="", body="공책을 꺼냈다.")
        stage_presence()
        self.assertEqual(ns["visible_cast"], [])
        ns.update(scene_type="end", pos=0, actor="P", partner=2, rw_onstage=(), previous="", body="나는 이게 좋아.")
        stage_presence()
        self.assertEqual(ns["visible_cast"], [2])


if __name__ == "__main__":
    unittest.main()
