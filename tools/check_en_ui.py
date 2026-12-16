"""Check the English UI catalog without a renderer, credentials or API calls."""
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "game" / "python-packages"))

import rw_arcade
import rw_en_ui
import rw_extra
import rw_life
import rw_limits
import rw_ox
import rw_voice


class EnglishUI(unittest.TestCase):
    def check(self, source):
        result = rw_en_ui.translate(source)
        self.assertNotRegex(result, "[가-힣]", source)
        self.assertEqual(result, rw_en_ui.translate(result))

    def test_literal_ui(self):
        for filename in ("bag", "student", "city", "difficulty", "rewards",
                         "reading", "interface", "phone_apps", "screens", "ox", "arcade"):
            body = (ROOT / "game" / (filename + ".rpy")).read_text(encoding="utf-8-sig")
            for text in re.findall(r'^\s*(?:textbutton|label|text)\s+(?:_\()?"([^"]*[가-힣][^"]*)"', body, re.M):
                self.check(text.replace("\\n", "\n"))
        for key in rw_en_ui._TEXT:
            self.check(key)

    def test_compound_stats(self):
        for key in rw_extra.PLACES:
            self.check(rw_extra.hint(key).replace("\n", "  ·  "))
        for ID in range(len(rw_life.GIFTS)):
            self.check(rw_life.gift_condition(ID))
            for amount in (0, 12_000_000):
                for field in rw_life.gift_offer(ID, amount, 25, 83)[1:]:
                    self.check(field)
        for row in rw_voice._BALANCED + tuple(s for rows in rw_voice._STYLES.values() for s in rows):
            self.check(row[0])
            self.check(row[1])
        for score, mood in enumerate(rw_life.MOODS):
            self.check(f"{score}점    {mood}")
        self.check("Jiwoo Seo    16세    /    연인")
        self.check("Jiwoo Seo   ·   새 메시지")

    def test_games(self):
        for kind in rw_life.ACTIVITIES:
            for lv in range(1, 5):
                self.check(rw_arcade.clock_hint(kind, lv))
        for n, level in enumerate(rw_ox.LEVELS):
            self.check(f"{level}   {rw_ox.TIMES[n]}초\n{rw_ox.HINTS[n]}")
        for label in ("버거 알바  ·  중급  ·  S 등급    /    급여 +18,750원\n수학 공부  ·  고급  ·  A 등급    /    공부 +5",
                      "오X워치  ·  15 대 20  패배", "실력 15    /    잠재력 62", "파트너 실력   19 / 81    (+4)",
                      "나   50점     ·     Jiwoo Seo   31점", "체력 50부터 도전할 수 있어요.",
                      "공부 보너스 +5% 포함   ·   소지금 68,000원", "7전  3승   ·   함께 플레이하면 실력이 올라요"):
            self.check(label)

    def test_errors_and_billing(self):
        for value in rw_limits._LIMITS.values():
            self.check(value)
        self.check("일시적인 요청 제한이에요(429). 10초 후 다시 시도하세요.")
        self.check("일시적인 요청 제한이에요(429). 잠시 후 다시 시도하세요.")
        meter = rw_limits.Meter()
        self.check(meter.display())
        for model in rw_limits.PRICES:
            self.check(rw_limits.rates(model))
            meter.record(model, {"input_tokens": 2000, "output_tokens": 400})
            self.check(meter.display())

    def test_calendar_and_unknown_text(self):
        self.assertIn("4:30 PM", rw_en_ui.translate("Jiwoo Seo / Sunset Lookout  오후 4시 반"))
        self.assertIn("9:05 AM", rw_en_ui.translate("오전 9시 5분"))
        self.check("데이트    ·    Tue, Mar 3 방과 후")
        for text in ("새로 시작하자", "서지우", "Is that 5?", "", "친구 A가 들어왔다."):
            self.assertEqual(rw_en_ui.translate(text), text)


if __name__ == "__main__":
    unittest.main()
