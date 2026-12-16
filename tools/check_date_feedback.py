"""Run with python -B tools/check_date_feedback.py. No SDK or API needed."""
from pathlib import Path
from textwrap import dedent
from unittest.mock import Mock
import math
import struct
import sys
import unittest
import wave

GAME = Path(__file__).resolve().parents[1] / "game"
sys.path.insert(0, str(GAME / "python-packages"))
import rw_choices as choices
import rw_life
import rw_tension


class DateFeedback(unittest.TestCase):
    def setUp(self):
        events = (GAME / "events.rpy").read_text(encoding="utf-8")
        feedback = (GAME / "date_feedback.rpy").read_text(encoding="utf-8")
        ns = self.ns = dict(
            date_event=True, partner=0, day=5, place="park", friends=[rw_life.jiwoo()],
            tension=rw_tension, rw_bond=Mock(), rw_location_bonus=lambda place: 3,
            rw_ready=lambda *args: True, renpy=Mock(), rw_reading_fast=False,
            rw_finish_line=Mock(), rw_say_line=Mock(), rw_can_skip=Mock(return_value=False),
        )
        # Execute the actual choice functions with a simulated store and reader.
        exec(dedent(events[events.index("    def rw_finish_outing"):events.index("    def rw_insert_lines")]), ns)
        functions, closing = feedback.split("label rw_date_closing:")
        exec("if True:" + functions.split("init python:")[1], ns)
        exec("def close():\n    global actor, body, rows, pos, rw_reading_fast, rw_date_result\n"
             + closing.replace("$ ", ""), ns)

    def test_reward_and_final_line_are_separate(self):
        ns = self.ns
        expected = [
            (6, "왠지 좋은 느낌이다.", "audio/date_good.wav"),
            (0, "음… 이게 아닌가?", ""),
            (-2, "왠지 잘못 선택한 것 같다.", "audio/date_bad.wav"),
        ]
        seen = set()
        for day in range(1, 7):
            ns["rw_pairs"] = choices.endings("park", [], ns["friends"][0], day, date=True)
            for idx, (_, tone, lines, memory) in enumerate(ns["rw_pairs"]):
                seen.add((idx, tone))
                gain, text, sound = expected[choices.TONES.index(tone)]
                ns["rw_bond"].reset_mock()
                ns["rw_say_line"].reset_mock()
                ns["renpy"].reset_mock()
                rows = ns["rw_finish_outing"](str(idx))
                self.assertEqual(rows[1:], [("park", a, b) for a, b in lines])
                self.assertEqual(ns["rw_date_result"], gain)
                ns["rw_say_line"].assert_not_called()
                play = ns["renpy"].music.play
                play.assert_not_called()
                ns["close"]()
                ns["rw_bond"].assert_called_once_with(0, memory, gain)
                ns["rw_say_line"].assert_called_once_with()
                self.assertEqual((ns["actor"], ns["body"]), ("N", text))
                self.assertIsNone(ns["rw_date_result"])
                if sound:
                    play.assert_called_once_with(sound, channel="sound", loop=False, relative_volume=.92)
                else:
                    play.assert_not_called()
        self.assertEqual(len(seen), 9)

    def test_other_outings_confession_and_legacy(self):
        ns = self.ns
        ns["rw_pairs"] = [("잘 가.", "너도!")]
        ns["rw_finish_outing"]("obsolete")
        self.assertEqual(ns["rw_date_result"], 0)
        ns["rw_finish_outing"]("love")
        self.assertTrue(ns["friends"][0]["dating"])
        self.assertEqual(ns["rw_date_result"], 3)
        ns["date_event"] = False
        ns["rw_pairs"] = choices.endings("park", [], ns["friends"][0], 4)
        for choice in ("0", "1", "2", "love"):
            ns["rw_finish_outing"](choice)
            self.assertIsNone(ns["rw_date_result"])

    def test_skipping(self):
        ns = self.ns
        for mode, seen in (("all", False), ("seen", True), ("seen", False)):
            ns["rw_date_result"] = -2
            ns["rw_reading_fast"] = mode
            ns["rw_can_skip"].return_value = seen
            ns["close"]()
            self.assertIsNone(ns["rw_date_result"])
            audible = mode == "seen" and not seen
            self.assertEqual(ns["rw_say_line"].called, audible)
            self.assertEqual(ns["renpy"].music.play.called, audible)
        ns["rw_bond"].assert_not_called()

    def test_sound_direction_and_headroom(self):
        for stem in ("good", "bad"):
            with wave.open(str(GAME / "audio" / ("date_" + stem + ".wav")), "rb") as f:
                self.assertEqual(f.getparams()[:3], (2, 2, 48000))
                stereo = list(struct.iter_unpack("<hh", f.readframes(f.getnframes())))
            self.assertEqual(stereo[0] + stereo[-1], (0,) * 4)
            self.assertLess(max(abs(s) for frame in stereo for s in frame), .85 * 32768)
            power = sum(l*l + r*r for l, r in stereo) / (2 * len(stereo) * 32768**2)
            self.assertAlmostEqual(10 * math.log10(power), -17., places=1)

            def crossings(at):
                # Compare rising zero crossings in two equally long windows.
                i = int(at * 48000)
                mono = [l+r for l, r in stereo[i:i + 3840]]
                return sum(a < 0 <= b for a, b in zip(mono, mono[1:]))

            ratio = crossings(.51) / crossings(.01)
            self.assertTrue(ratio > 1.6 if stem == "good" else ratio < .6)


if __name__ == "__main__":
    unittest.main()
