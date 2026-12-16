"""Check the English display layer against real data without using the network."""
import random
import sys
import unittest

sys.path.insert(0, "game/python-packages")
import rw
import rw_en_chat as chat
import rw_en_display as display
import rw_extra as extra
import rw_hobbies
import rw_life as life
import rw_locale as language


class LanguageChecks(unittest.TestCase):
    def setUp(self):
        self.addCleanup(language.set_english, language.english())
        language.set_english(True)
        self.jiwoo = life.jiwoo()

    def assertEnglish(self, value, person=None):
        text = display.render(value, [person or self.jiwoo], "Alex")
        self.assertTrue(text.strip(), value)
        self.assertFalse(display.korean(text), (value, text))

    def test_catalog(self):
        self.assertEqual(len(rw_hobbies.ALL), 100)
        for hobby in rw_hobbies.ALL:
            self.assertEnglish(hobby)
        for i, item in enumerate(life.GIFTS):
            self.assertEnglish(item[0])
            self.assertEnglish(life.GIFT_INFO[i])
            self.assertEnglish(item[0] + " 한 개를 가방에 담았어요.")
        for label in {**rw.PLACES, **extra.PLACES}.values():
            self.assertEnglish(label)

    def test_friends(self):
        for i in range(100):
            person = rw.generate(random.Random(i), [], 0, i % 2)
            for field in ("name", "trait", "bio", "hobby", "detail"):
                if person[field]:
                    self.assertEnglish(person[field], person)
            if rw.book.affiliation(person):
                self.assertEnglish(rw.book.affiliation(person), person)
            self.assertEnglish(life.greeting(person, i + 1), person)
        self.assertEnglish(life.greeting(self.jiwoo, 1))
        self.assertEnglish(life.greeting(self.jiwoo, 2))

    def test_time_and_messages(self):
        self.assertEqual(display.render("3월 3일 화요일"), "Tue, Mar 3")
        self.assertEqual(language.dates("오후 4시 반"), "4:30 PM")
        self.assertEqual(chat.confirm("station", "오후 4시", "tomorrow"),
                         "See you at Seoul Forest Station tomorrow at 4 PM!")
        partner = dict(self.jiwoo, dating=True, bond=5, warmth=20, dates=1)
        result = chat.visit_gesture(partner, "Can we hold hands?", 5, [])
        self.assertEnglish(result[1])
        self.assertEnglish(result[2])

    def test_preference_keeps_identity(self):
        original = self.jiwoo.copy()
        self.assertEqual(display.render(self.jiwoo["name"]), "Jiwoo Seo")
        self.assertEqual(display.render("한국어"), "한국어")
        self.assertEqual(display.render("새로 시작"), "New Game")
        language.set_english(False)
        self.assertEqual(display.render(self.jiwoo["name"]), "서지우")
        self.assertEqual(display.render("새로 시작"), "새로 시작")
        self.assertEqual(original, self.jiwoo)


if __name__ == "__main__":
    unittest.main()
