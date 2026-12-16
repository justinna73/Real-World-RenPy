"""Offline first meetings, their choices and the matching prompt seed."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "game" / "python-packages"))
import rw
import rw_arrival as arrival
import rw_choices
import rw_extra
import rw_life


class FirstMeetings(unittest.TestCase):
    def test_replay_and_local_continuity(self):
        for place in (*rw_life.SPOTS, *rw_extra.PLACES):
            for index in range(4):
                for fitness in (0, 20):
                    with self.subTest(place=place, index=index, fitness=fitness):
                        friend = {"name": "김유나"}
                        hero = "한" * 10
                        key = place, index, fitness
                        rows = arrival.encounter(place, hero, friend, index, fitness)
                        self.assertEqual(rows, arrival.encounter(place, hero, friend, index, fitness))
                        self.assertLessEqual(len(rows), 80)
                        self.assertLessEqual(abs(sum(rw.count(r[2]) for r in rows) - rw.STORY_LENGTH), 100)
                        for spot, actor, line in rows:
                            self.assertEqual(spot, place)
                            role, _, mood = actor.partition(":")
                            self.assertIn(role, ("P", "N", "D", "F"))
                            if mood:
                                self.assertIn(mood, rw.FACES)
                            self.assertTrue(0 < len(line) <= 86)
                            self.assertNotRegex(line, r"[{}@]|전광판|공지문|안내판|전단지|설문|호감도")
                        text = "\n".join(r[2] for r in rows)
                        self.assertLess(text.index(hero), text.index("RINE"))
                        self.assertLess(text.index(friend["name"]), text.index("RINE"))
                        note = arrival.first_note(*key)
                        self.assertIn("RINE", note)
                        self.assertLessEqual(len(note), 70)
                        prepared = arrival.first_endings(*key)
                        self.assertEqual([b[1] for b in prepared], list(arrival.TONES))
                        endings = rw_choices.endings(place, rows, friend, 3, first=True, generated=prepared)
                        self.assertCountEqual(endings, prepared)
                        for caption, tone, lines, memory in endings:
                            self.assertTrue(0 < len(caption) <= 32)
                            self.assertTrue(0 < len(memory) <= 70)
                            self.assertEqual(len(lines), 3)
                            self.assertEqual([who.split(":")[0] for who, _ in lines], ["F", "N", "F"])
                            self.assertLessEqual(rw.count(caption) + sum(rw.count(t) for _, t in lines), 110)

    def test_place_and_fitness_seed_both_local_and_ai(self):
        for place, index, fitness, prompt_word, local_word, ending_word in (
            ("market", 0, 0, "서점", "살래요", "옥상"),
            ("library", 0, 0, "빌릴", "빌려 갈래요", "옥상"),
            ("river", 0, 0, "강변", "산책로", "같이"),
            ("park", 1, 0, "풍경", "사진", "표정"),
            ("station", 0, 19, "서점", "달걀", "옥상"),
            ("station", 0, 20, "원치 않는", "역무실", "버스")):
            key = place, index, fitness
            prompt = arrival.encounter_prompt(*key)
            rows = arrival.encounter(place, "준", {"name": "김유나"}, index, fitness)
            self.assertIn(prompt_word, prompt)
            self.assertIn("RINE", prompt)
            self.assertIn(local_word, " ".join(text for _, _, text in rows))
            self.assertIn(ending_word, str(arrival.first_endings(*key)))
            self.assertNotIn("체력", prompt)
            self.assertNotIn("호감도", prompt)

    def test_help_is_voluntary_and_unrelated_to_contact_exchange(self):
        rows = arrival.encounter("station", "준", {"name": "김유나"}, 0, 100)
        self.assertTrue(rows[1][1].startswith("F"))
        text = "\n".join(t for _, _, t in rows)
        self.assertLess(text.index("같이 가 주실"), text.index("직원"))
        self.assertLess(text.index("이제 괜찮아요"), text.index("RINE"))
        self.assertLess(text.index("이제 괜찮아요"), text.index("같은 정류장"))
        self.assertTrue(next(actor for _, actor, line in rows if "RINE" in line).startswith("F"))
        self.assertNotRegex(text, "싸움|대가로|때리|쫓아가|번호를 줘")
        self.assertNotIn("원치 않는", arrival.encounter_prompt("station", 1, 100))

    def test_walk_and_support_have_independent_stories(self):
        stories = []
        for place, fitness, subject in (("river", 0, "산책"), ("station", 20, "버스")):
            key = place, 0, fitness
            rows = arrival.encounter(place, "준", {"name": "김유나"}, 0, fitness)
            stories.append({line for _, _, line in rows})
            for part in ("\n".join(stories[-1]), arrival.first_note(*key),
                         arrival.encounter_prompt(*key), str(arrival.first_endings(*key))):
                self.assertIn(subject, part)
                self.assertNotRegex(part, "지퍼|녹음|선풍기")
        self.assertFalse(stories[0] & stories[1])
        self.assertTrue(any("제천" in line for line in stories[0]))
        self.assertFalse(any("제천" in line for line in stories[1]))


if __name__ == "__main__":
    unittest.main()
