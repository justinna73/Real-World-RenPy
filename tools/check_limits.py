"""Offline regression checks for RINE's HTTP 429 notices."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "game" / "python-packages"))
from rw_limits import diagnose_429


class LimitTests(unittest.TestCase):
    def check_message(self, error, delay=None):
        result = diagnose_429(error, delay)
        self.assertIn("(429)", result)
        self.assertLess(len(result), 50)
        self.assertNotIn("private-value", result)
        self.assertNotIn("{", result)
        self.assertNotIn("[", result)
        return result

    def test_specific_limits(self):
        for code, expected in (
            ("credit_balance_exhausted", "잔액"),
            ("organization_spend_limit_exceeded", "조직의 결제"),
            ("project_spend_limit_exceeded", "프로젝트"),
            ("api_key_spend_limit_exceeded", "API 키"),
            ("organization_usage_limit_exceeded", "조직의 사용"),
            ("insufficient_quota", "잔액과 사용 한도"),
            ("billing_hard_limit_reached", "결제 한도"),
        ):
            with self.subTest(code=code):
                result = self.check_message(
                    {"code": code, "type": "rate_limit_error", "message": "private-value"}, "123")
                self.assertIn(expected, result)
                self.assertNotIn("123", result)
                self.assertNotIn("다시 시도", result)
                self.assertEqual(result, self.check_message({"type": code}))

    def test_temporary_rate_limit(self):
        for source in ({"code": "rate_limit_exceeded", "type": "insufficient_quota"},
                       {"type": "rate_limit_error"}, {"code": None, "type": "rate_limit_exceeded"}):
            self.assertIn("잠시 후", self.check_message(source))
            for header, seconds in ((" 12 ", 12), ("0.2", 1), (30, 30), (4.5, 5), ("120", 120)):
                self.assertIn(f"{seconds}초 후", self.check_message(source, header))

    def test_malformed_retry_header(self):
        for delay in (True, {}, [], "", "1 private-value", "-1", -5, float("nan"),
                      float("inf"), "1e999", "9"*5000, 10**500):
            self.assertIn("잠시 후", self.check_message({"code": "rate_limit_exceeded"}, delay))

    def test_unknown_and_malformed_errors(self):
        for error in (None, 429, "private-value", [], {}, {"code": [], "type": {}},
                      {"code": "private-value", "message": "private-value [x] {x}"},
                      {"message": "rate_limit_exceeded private-value"}):
            result = self.check_message(error, "17")
            self.assertNotIn("17초", result)
            self.assertNotIn("다시 시도", result)
            self.assertIn("확인", result)


if __name__ == "__main__":
    unittest.main()
