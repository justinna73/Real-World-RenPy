"""Exercise the English offline routes using the same entry points as Ren'Py."""
from pathlib import Path
import sys
import unittest

GAME = Path(__file__).resolve().parents[1] / "game"
sys.path.insert(0, str(GAME / "python-packages"))
import rw
import rw_arrival as arrival
import rw_choices as choices
import rw_classroom as classroom
import rw_club_scene as clubs
import rw_date_intent as purpose
import rw_days as days
import rw_en_story as story
import rw_extra as extra
import rw_extras_story as local
import rw_forks_local as forks
import rw_life as life
import rw_locale as locale
import rw_scenery as scenery
import rw_school_beats as beats


class EnglishStory(unittest.TestCase):
    def setUp(self):
        self.addCleanup(locale.set_english, locale.english())
        locale.set_english(True)
        self.p = life.jiwoo()
        self.cast = [self.p, dict(self.p, name="신봄", jiwoo=False, age=17, same_school=True,
                                  homeroom="2학년 4반", club="방송부", bio="하늘고 방송부."),
                     dict(self.p, name="최유정", jiwoo=False, same_school=True,
                          homeroom="1학년 1반", club="사진부", bio="하늘고 사진부.")]

    def words(self, *strings):
        for text in strings:
            self.assertTrue(text.strip())
            self.assertNotRegex(text, r"[가-힣ㄱ-ㅎㅏ-ㅣ{}\[\]]")

    def rows(self, rows):
        self.assertTrue(rows)
        for loc, actor, text, *_ in rows:
            self.assertIn(loc, locale.PLACES)
            self.assertTrue(actor)
            self.words(text)

    def menu(self, options):
        self.assertEqual(len(options), 3)
        self.assertEqual({x[1] for x in options}, set(arrival.TONES))
        for caption, tone, ending, fact in options:
            self.words(caption, fact, *(body for _, body in ending))
            self.assertGreaterEqual(len(ending), 3)

    def test_intro_and_end(self):
        source = (GAME / "en_first_day.txt").read_text(encoding="utf-8-sig")
        rows = rw.opening(source, [self.p], "Alex")
        self.rows(rows)
        self.assertGreater(len(rows), 70)
        body = " ".join(row[2] for row in rows)
        for word in ("Alex", "Jiwoo", "RINE", "Jecheon", "OX Watch", "shoehorn"):
            self.assertIn(word, body)
        for agents in ([], self.cast, [dict(self.p, dating=True)], [dict(p, dating=True) for p in self.cast]):
            self.rows(days.ending(days.LAST_DAY, "Alex", 20, 8, 32000, agents))

    def test_saved_intro_can_switch_both_ways(self):
        ko = (GAME / "first_day.txt").read_text(encoding="utf-8-sig")
        en = (GAME / "en_first_day.txt").read_text(encoding="utf-8-sig")
        story.bind_opening(ko, en)
        locale.set_english(False)
        korean = rw.opening(ko, [self.p], "Alex")
        locale.set_english(True)
        english = rw.opening(en, [self.p], "Alex")
        self.assertEqual([story.translate_opening(row[2]) for row in korean],
                         [row[2] for row in english])
        locale.set_english(False)
        self.assertEqual([story.translate_opening(row[2]) for row in english],
                         [row[2] for row in korean])

    def test_days_classes_and_visitors(self):
        for day in range(2, days.LAST_DAY + 1):
            self.rows(days.morning(day, "Alex", "", "", ""))
            for slots in ([], [0], [1], [2, 0], [0, 1, 2]):
                rows = days.school_event(day, "Alex", self.cast, slots, day % 10)
                if days.free_day(day):
                    self.assertEqual(rows, [])
                else:
                    self.rows(rows)
                    visible, heard = classroom.rw_presence.school(rows, len(rows) - 1, slots, self.cast)
                    self.assertEqual(sorted(heard), sorted(slots))
                    self.assertFalse({1, 2}.intersection(visible))
                    if 1 in slots:
                        self.assertIn("Class 2-4", " ".join(r[2] for r in rows))
        self.words(clubs.fact(2, self.cast, [1], 0))
        self.rows(classroom.arrival(self.cast, [1], 2, generated=True))

    def test_school_threads(self):
        for kind in ("public", "confession", "study", "item", "walk", "talk"):
            hook = dict(kind=kind, when="첫 수업 직후", private=True)
            self.rows(beats.opening(self.cast[1], hook, 2))
            self.rows(beats.offline(self.cast[1], hook, 2))
            for option, caption in beats.choices(self.cast[1], hook):
                self.words(caption)
                rows, note, tone = beats.resolve(self.cast[1], hook, option)
                self.rows(rows)
                self.words(note)
                self.assertIn(tone, arrival.TONES)

    def test_appointments(self):
        for key in (*purpose._STUDY, *purpose._ACTIVITIES):
            rows = purpose.offline("library", key, self.p, 2)
            self.rows(rows)
            self.menu(choices.endings("library", rows, self.p, 2, date=True, intent=key))
        self.assertIn("math", str(purpose.offline("library", "수학 공부", self.p, 3)))
        self.words(*(line for _, line in choices.confession(self.p)))

    def test_destinations(self):
        for place in life.DATES:
            self.rows(story.date(place, self.p, 3))
            self.menu(choices.endings(place, story.date(place, self.p, 3), self.p, 3, date=True))
            if place == "living":
                continue
            for i in range(10):
                self.rows(local.scene(place, i, "Alex"))
            for i in range(4):
                rows = (days if place in days._OUTINGS else extra).outing(place, "서지우", "게임", i, False)
                self.rows(rows)
                self.menu(choices.endings(place, rows, self.p, i + 1))
                first = arrival.encounter(place, "Alex", self.cast[1], i, 50)
                self.assertGreater(len(first), 35)
                self.rows(first)
                self.words(arrival.first_note(place, i, 50))
                self.assertIn("Bom Shin", str(first))
                self.menu(arrival.first_endings(place, i, 50))
        for place, route in scenery._ROUTES.items():
            for stage in range(2, len(route) + 1):
                self.words(scenery.transition(place, stage))
        for place, key in scenery._LOCAL_CUTS:
            self.words(scenery.local_cut(place, key, 10)[1])

    def test_generated_and_backup_endings(self):
        raw = "choice: 다가가기|I'll wait here.|Thanks for waiting.|We share a smile.|Ready now?|We took a break."
        result = arrival.endings(raw, self.p, "Alex")
        self.assertEqual(len(result), 1)
        self.assertEqual(arrival.endings(raw.replace("Thanks for waiting.", "고마워.")), [])
        paired = choices.endings("river", [], self.p, 2, generated=result)
        self.menu(paired)
        self.assertIn(result[0], paired)
        main, branches = forks.build("Thanks", "river", self.p, 2, "")
        self.words(*(body for _, body in main))
        for label, lines, fact in branches:
            self.words(label, fact, *(body for _, body in lines))

    def test_switch_is_reversible(self):
        en = days.morning(2, "Alex", "", "", "")
        locale.set_english(False)
        self.assertRegex(str(days.morning(2, "Alex", "", "", "")), "[가-힣]")
        locale.set_english(True)
        self.assertEqual(en, days.morning(2, "Alex", "", "", ""))


if __name__ == "__main__":
    unittest.main()
