"""Exercise the Ren'Py early init block with pre-upgrade Python modules."""
import importlib
from pathlib import Path
import random
import sys
from textwrap import dedent
from types import SimpleNamespace
import unittest

GAME = Path(__file__).resolve().parents[1] / "game"
sys.path.insert(0, str(GAME / "python-packages"))
import rw


class Reload(unittest.TestCase):
    def test_recover_stale_classroom_while_preserving_client(self):
        source = (GAME / "00_rw_reload.rpy").read_text(encoding="utf-8-sig")
        code = compile(dedent(source.split("init -900 python hide:", 1)[1]), "00_rw_reload.rpy", "exec")
        config = SimpleNamespace(reload_modules=["other_game_helper"])
        meter = rw.meter
        old_days = importlib.import_module("rw_days")
        old_school = importlib.import_module("rw_classroom")
        del old_school.goal
        del rw.STORY_LENGTH
        del rw.SHORT_LESSON
        for attempt in range(2):
            exec(code, {"config": config})
            school = importlib.import_module("rw_classroom")
            self.assertIsNot(old_school, school)
            self.assertIsNot(old_days, school.days)
            self.assertIs(school.days, importlib.import_module("rw_days"))
            self.assertIs(school.rw, rw)
            self.assertIs(rw.meter, meter)
            self.assertTrue(rw.SHORT_LESSON)
            self.assertIn("other_game_helper", config.reload_modules)
            self.assertEqual(1, config.reload_modules.count("rw_classroom"))
            for slots in ([], [0], [0, 1]):
                target = school.goal(random.Random(51), slots)
                self.assertLessEqual(school.minimum(slots), target)
                self.assertLessEqual(target, school.maximum(slots))
            old_school, old_days = school, school.days


if __name__ == "__main__":
    unittest.main()
