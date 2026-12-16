"""Run with python -B tools/check_tension.py. No game or network required."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "game" / "python-packages"))
import rw
import rw_days
import rw_life
import rw_persona
import rw_tension as tension


class Tension(unittest.TestCase):
    def setUp(self):
        self.p = rw_life.jiwoo()

    def test_missing_and_read_receipt(self):
        for unread in (True, False):
            p, text = tension.greet(self.p, 1, "집엔 잘 들어갔어?")
            p = rw_life.message(p, 1, False, text)
            p = dict(p, unread=unread)
            saved = dict(p)
            done = tension.finish(p, 1)
            self.assertEqual(done["tension"], 1)
            self.assertEqual(p, saved)
            self.assertEqual(tension.finish(done, 1), done)
            self.assertEqual(tension.finish(done, 2), done)
            self.assertEqual(tension.finish(tension.greet(done,1,text)[0],1)["tension"], 1)

    def test_only_pending_invitation_counts(self):
        for text in ("잘 자!", "밤이 늦었네. 답 안 해도 돼.", "오늘 수고했어!",
                     "피곤해? 쉬고 있으면 나중에 얘기해도 돼.", "나 잔다. 좋은 꿈 꿔!"):
            p, _ = tension.greet(self.p, 1, text)
            self.assertFalse(tension.cue(tension.finish(p, 1)))
        # A legacy message or a game result has no pending nightly invitation.
        old = rw_life.message(self.p, 1, False, "오늘 수고했어. 점수 봤지?")
        self.assertEqual(tension.finish(old, 1), old)
        p, _ = tension.greet(self.p, 1, "오늘 하루 어땠어?")
        p = tension.reply(p, 1, "재밌었어!")
        p = rw_life.message(p, 1, False, "그랬구나.")
        self.assertFalse(tension.cue(tension.finish(p, 1)))

    def test_warmth_and_boundaries(self):
        p = tension.choice(self.p, 1, "밀어내기")
        self.assertEqual(tension.choice(p, 1, "밀어내기"), p)
        self.assertEqual(tension.choice(p, 2, "이어가기"), p)
        self.assertIn("가볍게",tension.cue(p))
        self.assertFalse(tension.cue(tension.choice(p, 2, "다가가기")))
        self.assertFalse(tension.cue(tension.choice(p, 2, "love")))
        p = tension.choice(p, 2, "밀어내기")
        for text in ("꺼져", "안 미안한데", "네가 나한테 미안해야지", "ㅋㅋ"):
            self.assertFalse(tension.apology_answer(p, text))
            self.assertEqual(tension.reply(p, 2, text)["tension"], p["tension"])
        normal = tension.reply(p, 2, "그때 얘기 좀 더 해줄래?")
        self.assertEqual(normal["tension"], 3)
        self.assertEqual(tension.reply(normal, 2, "응"), normal)
        self.assertTrue(tension.apology_answer(normal, "미안해."))
        self.assertFalse(tension.cue(tension.reply(normal, 2, "미안해.")))
        self.assertEqual(p["bond"],self.p["bond"])
        self.assertEqual(p["warmth"],self.p["warmth"])

    def test_sdk_reproduction_and_resolution(self):
        for kind in ("silence", "cold"):
            preset = dict(self.p, tension=5, tension_kind=kind)
            p, body = tension.greet(preset, 2, "안녕!")
            self.assertNotEqual(body,"안녕!")
            self.assertEqual((p,body),tension.greet(preset, 2, "안녕!"))
            p = tension.finish(p, 2)
            self.assertEqual(p["tension"],6)
            self.assertEqual(tension.school([p],3),0)
            self.assertEqual(tension.school([self.p,self.p,p],3),2)
            rows, options = tension.encounter(p,3)
            self.assertEqual(set(dict(options)),{"sorry","listen","space"})
            for key, caption in options:
                after, outcome, fact = tension.resolve(p,3,key)
                self.assertEqual(outcome[0],("classroom","P",caption))
                self.assertEqual(after["tension"],{"sorry":0,"listen":3,"space":6}[key])
                self.assertLessEqual(len(fact),65)
                self.assertIsNone(tension.school([after],4))
                self.assertEqual(after["bond"],p["bond"])
                self.assertEqual(after["events"],p["events"])
                if key=="space":
                    quiet, msg=tension.greet(after,3,"지금 뭐 해?")
                    self.assertNotIn("?",msg)
                    self.assertFalse(quiet["tension_wait"])
                for place, actor, line in rows+outcome:
                    self.assertEqual(place,"classroom")
                    if actor not in ("N","P"):
                        self.assertTrue(actor.startswith("F:"))
                        self.assertIn(actor.split(":")[1],rw.FACES)
                    self.assertFalse(rw.agents.mechanics(line))
                    self.assertTrue(0<len(line)<=80)

    def test_chances_calendar_persona(self):
        self.assertIsNone(tension.school([], 3))
        counts = []
        for n in range(7):
            p = dict(self.p,tension=n)
            counts.append(sum(tension.greet(p, day, "인사")[1]!="인사" for day in range(1,101)))
        self.assertEqual(counts,sorted(set(counts)))
        self.assertLess(counts[-1],100)
        outsider=dict(name="김연서",same_school=False,tension=6,homeroom="1학년 2반")
        for day in range(1,166):
            self.assertIsNone(tension.school([outsider],day))
            if day==1 or rw_days.free_day(day) or day>=rw_days.SUMMER_START:
                self.assertIsNone(tension.school([dict(self.p,tension=6)],day))
        openers=set()
        for kind in rw_persona.TYPES:
            p=dict(outsider,same_school=True,persona=kind)
            scene,_=tension.encounter(p,4)
            openers.add(scene[1][2])
            self.assertIn("김연서",scene[0][2])
            self.assertNotIn("서지우","".join(x[2] for x in scene))
            self.assertFalse(rw.agents.mechanics(tension.cue(p)))
        self.assertEqual(len(openers),len(rw_persona.TYPES))


if __name__ == "__main__":
    unittest.main()
