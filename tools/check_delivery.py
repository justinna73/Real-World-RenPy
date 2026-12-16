"""Exercise the game's real worker threads against local, pausable HTTP fixtures."""
import io
import json
from pathlib import Path
import sys
import threading
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch, sentinel

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "game/python-packages"))
import rw
import rw_life as life


KEY = "sk-" + "fake_delivery_key_" * 2
USAGE = {"input_tokens": 1000, "input_tokens_details": {"cached_tokens": 500},
         "output_tokens": 50}
SCREEN = "아니, 그냥 친해지고 싶어서 물어본 거야. 위치는 오X워치에서 정하자."
FIXED = SCREEN.replace("오X워치", "RINE")


def encode(data):
    return json.dumps(data, ensure_ascii=False).encode()


def event(kind, **details):
    return b"event: " + kind.encode() + b"\ndata: " + encode(dict(details, type=kind)) + b"\n\n"


def delta(text):
    return event("response.output_text.delta", delta=text, output_index=0, content_index=0)


def answer(text):
    return {"status": "completed", "usage": USAGE, "output": [
        {"type": "message", "content": [{"type": "output_text", "text": text}]}]}


def done(text):
    return event("response.completed", response=answer(text))


class Response:
    """Pause between SSE segments only when the test controls delivery."""
    def __init__(self, *segments, status=200, stream=True, retry=None):
        self.status = status
        self.headers = {"Content-Type": "text/event-stream; charset=utf-8" if stream else "application/json",
                        "Retry-After": retry}
        self.segments = segments
        self.pauses = [(threading.Event(), threading.Event()) for _ in segments[1:]]

    def getheader(self, name, default=None):
        return self.headers.get(name, default)

    def read(self):
        return b"".join(self.segments)

    def __iter__(self):
        for i, segment in enumerate(self.segments):
            if i:
                reached, proceed = self.pauses[i-1]
                reached.set()
                if not proceed.wait(5):
                    raise TimeoutError("fixture not released")
            yield from io.BytesIO(segment)

    def wait(self, index=0):
        if index:
            self.pauses[index-1][1].set()
        if not self.pauses[index][0].wait(5):
            raise AssertionError("worker did not reach expected stream boundary")

    def release(self):
        for _, proceed in self.pauses:
            proceed.set()


class Delivery(unittest.TestCase):
    def guard(self, mocker):
        result = mocker.start()
        self.addCleanup(mocker.stop)
        return result

    def setUp(self):
        self.guard(patch("socket.getaddrinfo", side_effect=AssertionError("no DNS")))
        self.guard(patch("socket.socket.connect", side_effect=AssertionError("no connections")))
        self.guard(patch("ssl.create_default_context", return_value=sentinel.tls))
        self.https = self.guard(patch("http.client.HTTPSConnection"))
        self.guard(patch.object(rw, "_vault", None))
        self.threads = []
        self.connections = []

        def track(**kwargs):
            worker = threading.Thread(**kwargs)
            self.threads.append(worker)
            return worker

        self.guard(patch.object(rw, "threading", SimpleNamespace(Thread=track)))
        self.addCleanup(self.cleanup_workers)
        rw.disconnect()
        rw.choose_model("gpt-5.4-mini")
        self.assertTrue(rw.set_key(KEY))
        self.story = rw.prompt(life.jiwoo(), "한결", 3, "교실", "수업 후", "어디서 볼까?", "", rw.STORY_LENGTH, "")
        self.chat = life.short_request(life.jiwoo(), "한결", 3, "집", "", "어디서 볼까?", "", True, None)

    def cleanup_workers(self):
        rw.stop_story()
        rw.take()
        self.finish()
        rw.disconnect()

    def serve(self, *segments, **opts):
        response = Response(*segments, **opts)
        connection = Mock()
        connection.getresponse.return_value = response
        self.https.return_value = connection
        self.connections.append((response, connection))
        return response

    def finish(self):
        for response, _ in self.connections:
            response.release()
        for worker in self.threads:
            worker.join(5)
            self.assertFalse(worker.is_alive())
        for _, conn in self.connections:
            conn.close.assert_called_once_with()

    def check_request(self, prompt, limit, stream=True, index=-1):
        _, conn = self.connections[index]
        method, path, body, headers = conn.request.call_args.args
        self.assertEqual((method, path), ("POST", "/v1/responses"))
        self.assertEqual(headers["Authorization"], "Bearer " + KEY)
        self.assertNotIn(KEY.encode(), body)
        payload = json.loads(body)
        self.assertIs(payload["store"], False)
        self.assertIs(payload.get("stream", False), stream)
        self.assertEqual((payload["input"], payload["max_output_tokens"]), (prompt, limit))

    def test_live_story_cursor_and_korean_target(self):
        intro = "묘사: 창밖이 환했다.\n"
        first = "친구: " + SCREEN + "\n"
        # Generate 100 distinct long lines and a final memory without a newline.
        rest = "나: 좋아!\n" + "".join("친구: %d %s\n" % (i, "한글" * 25) for i in range(100))
        full = intro + first + rest + "기억: 약속|공원에서 만나기"
        wire = self.serve(delta(intro + first[:8]), delta(first[8:] + "나: 좋"),
                          delta(full[len(intro + first + "나: 좋"):]) + done(full))
        token = rw.start_story(self.story)
        wire.wait()
        self.assertTrue(rw.story_alive(token))
        self.assertEqual(rw.story_chunk(token, 0), (True, intro, len(intro), False))
        wire.wait(1)
        cursor = len(intro + first)
        self.assertEqual(rw.story_chunk(token, 0), (True, intro + first, cursor, False))
        self.assertIsNone(rw.story_chunk(token, cursor))
        rows, _, _ = rw.parse(intro + first, "school")
        self.assertEqual(rows[-1], ("school", "F", FIXED))
        self.finish()
        packet = rw.story_chunk(token, cursor)
        self.assertEqual(packet, (True, full[cursor:], len(full), True))
        rows, total, memory = rw.parse(packet[1], "school", rows)
        self.assertEqual(total, sum(rw.count(row[2]) for row in rows))
        self.assertLess(total - rw.count(rows[-1][2]), rw.STORY_LENGTH)
        self.assertGreaterEqual(total, rw.STORY_LENGTH)
        self.assertEqual(memory, "약속|공원에서 만나기")
        self.check_request(self.story, 8000)
        self.assertEqual(rw.meter.totals[:3], (1, 1000, 50))
        self.assertAlmostEqual(rw.meter.totals[3], 0.0006375)

    def test_authoritative_tail_without_duplicate_lines(self):
        first = "친구: 안녕!\n"
        final = first + "나: 반가워.\n기억: 관계|첫 인사"
        wire = self.serve(delta(first + "나: 반"),
                          event("response.output_text.done", text=final) + done(final))
        token = rw.start_story(self.story)
        wire.wait()
        self.assertEqual(rw.story_chunk(token, 0), (True, first, len(first), False))
        self.finish()
        self.assertEqual(rw.story_chunk(token, len(first)), (True, final[len(first):], len(final), True))

    def test_explicit_token_limit_keeps_the_partial_and_its_usage(self):
        fragment = "친구: 어느 쪽으로 갈까?\n나: 왼쪽!"
        capped = {"status": "incomplete", "usage": USAGE, "output": [],
                  "incomplete_details": {"reason": "max_output_tokens"}}
        self.serve(delta(fragment) + event("response.incomplete", response=capped))
        token = rw.start_story(self.story)
        self.finish()
        packet = (True, fragment, len(fragment), True)
        self.assertEqual(rw.story_chunk(token, 0), packet)
        self.assertEqual(rw.story_chunk(token, 0), packet)
        self.assertEqual(rw.story_chunk(token, len(fragment)), (True, "", len(fragment), True))
        self.assertEqual(rw.meter.totals[:3], (1, 1000, 50))
        self.assertLess(rw.parse(fragment, "park")[1], rw.STORY_LENGTH)

    def test_overlapping_rine_and_story_use_separate_streams(self):
        line = "친구: 오X워치에서 만나자."
        scene = self.serve(delta(line), done(line))
        token = rw.start_story(self.story)
        scene.wait()
        text = "친구: " + SCREEN + "\n기억: 공원 약속"
        chat = self.serve(delta(text), done(text))
        rw.start_job(self.chat)
        chat.wait()
        self.assertIsNone(rw.ready())
        self.assertEqual(rw.preview_reply(), FIXED)
        self.assertIsNone(rw.story_chunk(token, 0))
        self.finish()
        self.assertTrue(rw.ready())
        self.assertEqual(life.short_result(rw.take()[1]), (FIXED, "공원 약속"))
        self.assertEqual(rw.preview_reply(), "")
        self.assertIsNone(rw.take())
        self.assertEqual(rw.story_chunk(token, 0), (True, line, len(line), True))
        self.check_request(self.story, 8000, index=0)
        self.check_request(self.chat, 1400)
        self.assertEqual(rw.meter.totals[:3], (2, 2000, 100))

    def test_cancel_and_replace_in_flight(self):
        old = self.serve(delta("친구: 예전 장면"), delta("이야.") + done("친구: 예전 장면이야."))
        token = rw.start_story(self.story)
        old.wait()
        rw.stop_story()
        self.assertFalse(rw.story_alive(token))
        text = "친구: 새 장면이야."
        self.serve(delta(text) + done(text))
        fresh = rw.start_story(self.story)
        chat = self.serve(delta("이전 답장"), delta("이야.") + done("이전 답장이야."))
        rw.start_job(self.chat)
        chat.wait()
        self.assertEqual(rw.preview_reply(), "이전 답장")
        self.assertIsNone(rw.take())
        self.assertEqual(rw.preview_reply(), "")
        self.finish()
        self.assertFalse(rw.story_chunk(token, 0)[0])
        self.assertEqual(rw.story_chunk(fresh, 0), (True, text, len(text), True))
        self.assertIsNone(rw.ready())
        self.assertEqual(rw.meter.totals[0], 1)

    def test_json_fallback_and_nonstreamed_profile(self):
        line = "친구: 오늘도 잘 부탁해!"
        self.serve(encode(answer(line)), stream=False)
        token = rw.start_story(self.story)
        self.finish()
        self.assertEqual(rw.story_chunk(token, 0), (True, line, len(line), True))
        self.check_request(self.story, 8000)
        for prompt, streamed in ((self.chat, True), ("한국 학원물 프로필", False)):
            self.serve(encode(answer(line)), stream=False)
            rw.start_job(prompt)
            self.finish()
            self.assertEqual(rw.take(), (True, line))
            self.check_request(prompt, 1400, stream=streamed)
        self.assertEqual(rw.meter.totals[0], 3)

    def test_errors_do_not_echo_or_record_secret(self):
        error = {"code": "rate_limit_exceeded", "message": "Authorization: Bearer " + KEY}
        for wire, options in (
                (encode({"error": error}), dict(stream=False, status=429, retry="8")),
                (KEY.encode(), dict(stream=False, status=502)),
                (event("response.failed", response={"error": error}), {}),
                (delta("친구: 끊긴 이야기"), {})):
            self.serve(wire, **options)
            token = rw.start_story(self.story)
            self.finish()
            ok, message, cursor, terminal = rw.story_chunk(token, 0)
            self.assertEqual((ok, cursor, terminal), (False, 0, True))
            self.assertNotIn(KEY, message + rw.feedback())
            if options.get("status") == 429:
                self.assertIn("8초", message)
        self.assertEqual(rw.meter.totals[0], 0)

    def test_hidden_memory_and_failed_short_reply(self):
        error = {"code": "insufficient_quota", "message": KEY}
        wire = self.serve(delta("기억: 어제 같이 걸었다."), event("error", **error))
        rw.start_job(self.chat)
        wire.wait()
        self.assertEqual(rw.preview_reply(), "")
        self.finish()
        ok, reason = rw.take()
        self.assertFalse(ok)
        self.assertNotIn(KEY, reason + rw.feedback())
        self.assertIn("잔액", reason)
        self.assertEqual(rw.meter.totals[0], 0)

    def test_chat_and_game_are_distinct(self):
        for prompt in (self.story, self.chat):
            self.assertNotIn("RINE에서만", prompt)
            self.assertNotIn("RINE으로만", prompt)
            self.assertNotIn("오X워치", prompt)
            self.assertIn("게임 권유는 하지 않는다", prompt)
        for original, expected in (
                (SCREEN, FIXED),
                ("오X워치로 위치를 보내 줄래?", "RINE으로 위치를 보내 줄래?"),
                ("위치는 오버워치로 알려 줘.", "위치는 RINE으로 알려 줘."),
                ("오X워치에서 만나자.", "오X워치에서 만나자."),
                ("오늘 온라인으로 오버워치 할래?", "오늘 온라인으로 오X워치 할래?"),
                ("오프라인으로 보자. 라인으로 연락해.", "오프라인으로 보자. RINE으로 연락해.")):
            with self.subTest(original=original):
                self.assertEqual(rw.filtered(original), expected)
                self.assertEqual(life.short_result("친구: " + original)[0], expected)
                self.assertEqual(rw.parse("친구: " + original, "park")[0][0][2], expected)
        self.https.assert_not_called()


if __name__ == "__main__":
    unittest.main()
