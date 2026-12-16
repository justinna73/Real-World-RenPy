"""Offline tests of Real World's API path. No real vault or network calls."""
import importlib.util
import json
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch, sentinel


APP = Path(__file__).resolve().parents[1] / "game/python-packages/rw.py"
sys.path.insert(0, str(APP.parent))
KEY = "sk-" + "offline_dummy_one_" * 2
NEW = "sk-" + "offline_dummy_two_" * 2


def reply(text="안녕"):
    return {"output": [{"type":"message","content":[{"type":"output_text","text":text}]}]}


class OfflineAPI(unittest.TestCase):
    def setUp(self):
        self.vault = Mock(spec=["load", "save", "forget"])
        self.vault.load.return_value = ""
        self.guard(patch.dict(sys.modules, {"rw_vault":self.vault}))
        self.guard(patch("socket.getaddrinfo", side_effect=AssertionError("DNS disabled")))
        self.guard(patch("socket.socket.connect", side_effect=AssertionError("Network disabled")))
        self.guard(patch("ssl.create_default_context", return_value=sentinel.tls))
        self.https = self.guard(patch("http.client.HTTPSConnection"))
        self.conn = self.https.return_value
        spec = importlib.util.spec_from_file_location("offline_rw", APP)
        self.rw = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.rw)
        # Run the genuine verify/start_job callbacks under deterministic scheduling.
        self.pending = []
        def thread(target, args=(), daemon=False):
            return SimpleNamespace(start=lambda: self.pending.append(lambda:target(*args)))
        self.rw.threading = SimpleNamespace(Thread=thread)

    def guard(self, mocker):
        value = mocker.start()
        self.addCleanup(mocker.stop)
        return value

    def response(self,status,data):
        response = self.conn.getresponse.return_value
        response.status = status
        response.read.return_value = (data if isinstance(data,bytes)
                                      else json.dumps(data,ensure_ascii=False).encode("utf-8"))

    def finish(self):
        self.assertEqual(len(self.pending),1)
        self.pending.pop()()

    def public(self,*texts):
        for message in (*texts,self.rw.feedback(),self.rw.preview(False)):
            for secret in (KEY,NEW):
                self.assertNotIn(secret,str(message))

    def sent(self,secret,model,limit):
        self.https.assert_called_with("api.openai.com",timeout=25 if limit==64 else 165,context=sentinel.tls)
        verb,path,body,headers = self.conn.request.call_args.args
        self.assertEqual((verb,path),("POST","/v1/responses"))
        self.assertEqual(headers["Authorization"],"Bearer "+secret)
        self.assertEqual(headers["Content-Type"],"application/json")
        parsed = json.loads(body)
        self.public(parsed,path)
        self.assertIs(parsed["store"],False)
        self.assertEqual(parsed["model"],model)
        self.assertEqual(parsed["max_output_tokens"],limit)
        self.assertEqual(self.conn.close.call_count,self.https.call_count)
        return parsed["input"]

    def test_vault_lifecycle(self):
        r = self.rw
        self.vault.load.return_value = KEY
        r.restore(r.MODELS[1])
        self.assertTrue(r.connected() and r.saved)
        self.assertEqual(r.model,r.MODELS[1])
        r.restore(r.MODELS[0])
        self.vault.load.assert_called_once_with()
        self.assertFalse(r.paste("invalid"))
        r.register()
        self.vault.save.assert_not_called()
        self.assertTrue(r.paste("  "+NEW+"\r\n"))
        self.public()
        self.assertEqual(r.preview(True),NEW)
        r.register()
        self.assertFalse(r.has_draft())
        self.vault.save.assert_called_once_with(NEW)
        self.response(200,reply())
        self.assertTrue(r.request("한 줄 답장 테스트")[0])
        self.sent(NEW,r.MODELS[1],1400)
        r.disconnect()
        self.vault.forget.assert_called_once_with()
        self.assertFalse(r.saved or r.connected() or r.has_draft())
        self.assertFalse(r.request("테스트")[0])
        r.verify()
        self.assertFalse(self.pending)
        self.assertEqual(self.https.call_count,1)
        self.public()

    def test_no_vault_and_invalid_model(self):
        r = self.rw
        r.restore("unknown",allow_vault=False)
        self.assertEqual(r.model,r.MODELS[0])
        r.paste(KEY)
        r.register()
        self.assertTrue(r.connected())
        self.assertFalse(r.saved)
        r.disconnect()
        self.assertFalse(self.vault.mock_calls)
        self.https.assert_not_called()

    def test_vault_errors_redacted(self):
        r = self.rw
        for method in (self.vault.load,self.vault.save,self.vault.forget):
            method.side_effect = OSError(KEY)
        r.restore()
        self.public()
        self.assertFalse(r.connected())
        r.paste(KEY)
        r.register()
        self.assertTrue(r.connected())
        self.assertFalse(r.saved)
        self.public()
        r.disconnect()
        self.assertFalse(r.connected())
        self.public()

    def test_responses_and_model_switch(self):
        r = self.rw
        r.set_key(KEY)
        data = reply("  친구: 반가워!")
        data["output"].insert(0,{"type":"reasoning","summary":[]})
        data["output"][1]["content"].append({"type":"refusal","refusal":"ignored"})
        data["output"].extend(reply("기억: 관계|첫 만남  ")["output"])
        self.response(200,data)
        for model in r.MODELS:
            r.choose_model(model)
            r.choose_model("unsupported")
            for prompt,limit in (("한 줄 답장 부탁해",1400),("한국 학원물 인물",1400),
                                 (r.SHORT_LESSON+"학교 일상",3200),("긴 장면을 써 줘",8000)):
                ok,text = r.request(prompt)
                self.assertTrue(ok)
                self.assertEqual(text,"친구: 반가워!\n기억: 관계|첫 만남")
                self.assertEqual(self.sent(KEY,model,limit),prompt)

    def test_verification_and_errors(self):
        r = self.rw
        r.set_key(KEY)
        for status,code,expected in ((404,"model_not_found","404"),(401,"invalid_api_key","401"),
                                     (429,"rate_limit_exceeded","429"),(429,"insufficient_quota","잔액")):
            self.response(status,{"error":{"message":KEY,"code":code}})
            r.verify()
            r.verify()
            self.assertTrue(r.checking())
            self.finish()
            self.assertFalse(r.checking())
            self.assertIn(expected,r.feedback())
            self.public()
            self.sent(KEY,r.model,64)
        self.response(200,reply())
        r.choose_model(r.MODELS[1])
        r.verify()
        self.finish()
        self.assertIn("확인 완료",r.feedback())
        self.assertIn(r.model,r.feedback())
        self.sent(KEY,r.MODELS[1],64)

    def test_usage_and_rate_limits(self):
        r = self.rw
        r.set_key(KEY)
        self.response(429,{"error":{"code":"project_spend_limit_exceeded","type":"insufficient_quota"}})
        r.request("한 줄 답장")
        self.assertIn("프로젝트",r.feedback())
        self.assertEqual(r.meter.totals[0],0)
        self.conn.getresponse.return_value.getheader.return_value="12"
        self.response(429,{"error":{"code":"rate_limit_exceeded"}})
        r.verify()
        self.finish()
        self.assertIn("12초",r.feedback())
        self.assertEqual(r.meter.totals[0],0)
        data=reply()
        data["usage"]={"input_tokens":1000,"input_tokens_details":{"cached_tokens":500},"output_tokens":50}
        self.response(200,data)
        self.assertTrue(r.request("짧은 테스트")[0])
        self.assertEqual(r.meter.totals[:3],(1,1000,50))
        self.assertAlmostEqual(r.meter.totals[3],0.0006375)
        r.choose_model("gpt-5.6-luna")
        data["usage"]["input_tokens_details"]["cache_write_tokens"]=200
        self.response(200,data)
        r.check_access(KEY)
        self.assertEqual(r.meter.totals[:3],(2,2000,100))
        self.assertAlmostEqual(r.meter.totals[3],0.0008175)
        self.assertIn("1.09원",r.meter.display())
        self.public(r.meter.display())
        self.assertTrue(r.set_key(NEW))
        self.assertEqual(r.meter.totals[0],0)
        self.assertTrue(r.request("한 줄 답장")[0])
        r.disconnect()
        self.assertEqual(r.meter.totals[0],0)

    def test_empty_and_non_json(self):
        r = self.rw
        r.set_key(KEY)
        for status,data in ((200,{}),(200,reply("  ")),(502,KEY.encode()),(200,[])):
            self.response(status,data)
            ok,msg = r.request("테스트")
            self.assertFalse(ok)
            self.public(msg)
            self.sent(KEY,r.model,8000)

    def test_transport_failure_and_stale_completion(self):
        r = self.rw
        r.set_key(KEY)
        self.conn.request.side_effect = TimeoutError(KEY)
        r.verify()
        self.finish()
        self.public()
        self.assertFalse(r.checking())
        r.start_job("테스트")
        self.assertFalse(r.ready())
        self.finish()
        self.assertTrue(r.ready())
        ok,msg = r.take()
        self.assertFalse(ok)
        self.public(msg)
        self.assertEqual(self.conn.close.call_count,2)
        self.conn.request.side_effect = None
        self.response(200,reply())
        r.verify()
        r.choose_model(r.MODELS[1])
        status = r.feedback()
        self.finish()
        self.assertEqual(r.feedback(),status)
        r.start_job("한 줄 답장")
        r.disconnect()
        self.finish()
        self.assertFalse(r.ready())
        self.assertIsNone(r.take())


if __name__=="__main__":
    unittest.main()
