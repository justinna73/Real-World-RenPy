"""Local API limit notices and cost estimates for Real World."""
import math
import re
import threading


_LIMITS = {
    "credit_balance_exhausted": "API 잔액이 없어요(429). 크레딧 잔액을 확인하세요.",
    "organization_spend_limit_exceeded": "조직의 결제 한도에 도달했어요(429). 관리자에게 문의하세요.",
    "project_spend_limit_exceeded": "프로젝트 결제 한도에 도달했어요(429). 설정을 확인하세요.",
    "api_key_spend_limit_exceeded": "API 키의 결제 한도에 도달했어요(429). 키 설정을 확인하세요.",
    "organization_usage_limit_exceeded": "조직의 사용 한도에 도달했어요(429). 관리자에게 문의하세요.",
    "insufficient_quota": "API 할당량이 부족해요(429). 잔액과 사용 한도를 확인하세요.",
    "billing_hard_limit_reached": "API 결제 한도에 도달했어요(429). 결제 설정을 확인하세요.",
}
_TEMPORARY = ("rate_limit_exceeded", "rate_limit_error", "slow_down")
_UNKNOWN = "API 요청이 제한됐어요(429). 사용량과 잔액을 확인하세요."


def _seconds(value):
    """Accept numeric delays only. Never display text from a response header."""
    if isinstance(value, str):
        value = value.strip()
        if not re.fullmatch(r"[0-9]{1,8}(?:\.[0-9]{1,9})?", value):
            return None
        value = float(value)
    if type(value) in (int, float) and 0 < value <= 31536000:
        return math.ceil(value)
    return None


def diagnose_429(problem, retry_after=None):
    """Use a known code first, falling back to the older error type field."""
    if not isinstance(problem, dict):
        return _UNKNOWN
    for key in ("code", "type"):
        code = problem.get(key)
        if not isinstance(code, str):
            continue
        if code in _LIMITS:
            return _LIMITS[code]
        if code in _TEMPORARY:
            seconds = _seconds(retry_after)
            when = f"{seconds}초 후" if seconds else "잠시 후"
            return f"일시적인 요청 제한이에요(429). {when} 다시 시도하세요."
    return _UNKNOWN


# Standard USD per million input, cached, written and output tokens.
# Approximate exchange rate for the local estimate, not an account balance.
KRW_PER_USD = 1330
PRICES = {
    "gpt-5.4-mini": (.75, .075, .75, 4.5),
    "gpt-5.6-luna": (.20, .02, .25, 1.2),
    "gpt-6.1-terra": (1., .05, 1.25, 5.),
}


def rates(model):
    inp, _, _, out = PRICES[model]
    return f"100만 토큰당 입력 ${inp:.2f}  ·  출력 ${out:.2f}"


class Meter:
    """Session totals of reported usage. Never store prompts, responses or keys."""
    def __init__(self):
        self.totals = (0, 0, 0, 0.)
        self.lock = threading.Lock()

    def record(self, model, usage):
        if not isinstance(usage, dict) or model not in PRICES:
            return
        inp, out = usage.get("input_tokens"), usage.get("output_tokens")
        details = usage.get("input_tokens_details") or {}
        if not isinstance(details, dict):
            return
        cached = details.get("cached_tokens", 0)
        written = details.get("cache_write_tokens", 0)
        if not all(type(t) is int and 0 <= t <= 10**9 for t in (inp, out, cached, written)):
            return
        if cached + written > inp:
            return
        counts = (inp - cached - written, cached, written, out)
        usd = sum(n * r for n, r in zip(counts, PRICES[model])) / 1_000_000
        with self.lock:
            n, i, o, cost = self.totals
            self.totals = n + 1, i + inp, o + out, cost + usd

    def display(self):
        n, i, o, cost = self.totals
        if not n:
            return "이번 실행에서 아직 사용량이 보고된 응답이 없어요."
        return f"이번 실행 {n:,}회   ·   입력 {i:,} 토큰   ·   출력 {o:,} 토큰   ·   약 {cost*KRW_PER_USD:,.2f}원"
