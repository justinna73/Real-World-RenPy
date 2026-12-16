"""Offline checks for speaker grounding, audience windows and the home visit."""
import json
from pathlib import Path
import random
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"game"/"python-packages"))
import rw
import rw_life as life
import rw_forks as forks
import rw_classroom as school
import rw_contacts as contacts


class Agents(unittest.TestCase):
    def setUp(self):
        self.a=life.jiwoo()
        self.b=dict(life.newcomer(random.Random(5),[self.a],1),name="최유정",same_school=True,
                    hometown="강릉",club="신문부",bio="동생이 한 명 있다.")
        self.c=dict(life.newcomer(random.Random(4),[self.a,self.b],2),name="배다솔",same_school=True)
        self.cast=[self.a,self.b,self.c]
        self.hero="나재성"
        self.story=rw.advance("",1,"시작","전체","나재성은 제천에서 서울로 왔다. 부모님은 안경점을 한다.")
        self.story=rw.advance(self.story,2,"발견",rw.book.audience(self.cast,[0,1]),"지우와 유정이 학교 신문을 만들었다.")
        self.story=rw.advance(self.story,2,"약속","서지우","다솔에게는 비밀인 생일 선물")
        self.story=rw.advance(self.story,2,"관계","배다솔","사적인 안부")
        self.q="유정이는 어디 출신이야? 서울 아니지?"
        self.bad="나는 제천 출신이고, 유정이는 어디 출신인데?"

    def prompt(self,p,words,story=None,group=()):
        return life.short_request(p,self.hero,4,"집","",words,self.story if story is None else story,True,
                                  {"day":5,"time":"18시"},group)

    def test_aliases_and_turns(self):
        p=life.message(self.b,3,False,"어제는 재밌었어.")
        p=life.message(p,3,True,"나도!")
        p=life.message(p,3,False,self.bad)
        p=life.message(p,4,True,self.q)
        req=self.prompt(p,self.q)
        d=json.loads(req.splitlines()[-1])
        self.assertEqual(d["답장화자"],"최유정")
        self.assertEqual(d["마지막말발신자"],self.hero)
        self.assertIn("유정이",d["본인호칭"])
        self.assertEqual([m['발신'] for m in d["문자"]],["최유정",self.hero])
        self.assertNotIn("제천",req)
        self.assertIn("강릉",req)
        self.assertEqual(req.count(self.q),1)
        self.assertIn("지우야",rw.agents.CharacterAgent(self.a,self.hero).aliases)
        corrected=life.message(p,4,True,"엥 제천 출신은 난데")
        self.assertIn("제천",self.prompt(corrected,"처음엔?"))
        self.assertNotIn("제천",self.prompt(self.c,"처음엔?"))
        self.assertIn("제천",self.prompt(self.a,"처음엔?"))

    def test_output_guard(self):
        for raw in (self.bad,"아 맞다, 내가 헷갈렸네 ㅋㅋ 유정이는 어디 출신인데?",
                    "나재성: 나는 제천 출신이야.","유정아, 뭐해?","난 부산 출신이야. 너는?"):
            line,note=life.conversation_reply(raw+"\n기억: 엉뚱한 사실",self.b,self.q,True,4,self.hero)
            self.assertIn("강릉",line)
            self.assertFalse(note)
        for text in ("아 네가 제천에서 왔구나!", "난 최유정이야.", "나도 제천에 여행 가고 싶어."):
            self.assertEqual(life.conversation_reply(text,self.b,"안녕",True,3,self.hero),(text,""))
        self.assertEqual(life.conversation_reply("난 강릉 출신이야.\n기억: 최유정은 제천 출신",self.b,self.q,False,4,self.hero),("난 강릉 출신이야.",""))
        self.assertIn("네 고향",life.offline(self.b,"엥 제천 출신은 난데",True,3))

    def test_legacy(self):
        p=dict(self.b,events=["1일: 유정이는 제천 출신"],messages=[(2,False,self.bad),(3,True,"나는 제천 출신")])
        del p["hometown"]
        out=life.migrate(p)
        self.assertEqual(life.migrate(out),out)
        self.assertTrue(out["knows_origin"])
        self.assertNotEqual(out["hometown"],"제천")
        self.assertNotIn("유정이는 제천",self.prompt(out,self.q))
        self.assertEqual(p["messages"],out["messages"])
        self.assertEqual(life.migrate(dict(p,bio="춘천 출신이다."))["hometown"],"춘천")

    def test_visibility(self):
        for p in (self.a,self.b):
            self.assertIn("학교 신문",self.prompt(p,"그날 지우랑 있었지?"))
        self.assertNotIn("학교 신문",self.prompt(self.c,"유정이랑 지우는?"))
        self.assertNotIn("생일 선물",self.prompt(self.c,"서지우"))
        self.a.update(dating=True,events=["2일: 비밀 일기"],messages=[(3,False,"개인 문자")])
        for text in (self.prompt(self.a,"응",group=["서지우","최유정"]),
                     school.request(4,self.hero,self.cast,[0,1],1,self.story,"","",800,None)):
            self.assertIn("학교 신문",text)
            for phrase in ("비밀 일기","개인 문자","사적인 안부","생일 선물","18시","제천","연인"):
                self.assertNotIn(phrase,text)
        for p in (self.b,self.c):
            p.update(events=[])
        story=self.story
        for n in range(10):
            story=rw.advance(story,n+5,"관계",self.b["name"],"기록"*40)
        visible=rw.agents.CharacterAgent(self.b,self.hero).shared(story,"지우랑?")
        self.assertLessEqual(len(visible),550)
        self.assertIn("학교 신문",visible)

    def test_active_save_only(self):
        with tempfile.TemporaryDirectory() as root:
            read=lambda s:rw.agents.read_shared(root,s)
            self.assertEqual(read(self.story),self.story)
            rw.sync(root,self.cast,self.story)
            self.assertEqual(read(self.story),self.story)
            self.assertEqual(read("새 게임"),"새 게임")
            (Path(root)/"Story/timeline.txt").write_bytes(b"\xff")
            self.assertEqual(read(self.story),self.story)
            cast,story,_=contacts.remove(self.cast,self.story,None,1)
            rw.sync(root,cast,story)
            self.assertNotIn("학교 신문",read(story))
            self.assertNotIn("최유정",self.prompt(cast[1],"안녕",read(story)))

    def test_no_mechanics(self):
        bad="그건 호감도라 그런가 봐ㅋㅋ 네가 편하고 같이 있으면 재밌거든."
        rule="연락은 우리가 정한 대로 라인에서만 할게."
        q="나 아무것도 안 했는데 왜 좋아한다고 뜨지"
        p=dict(self.a,bond=4,events=["3일: 호감도 4점",rule],messages=[(3,False,bad),(3,True,"호감도 몇 점이야?")])
        story=rw.advance(self.story,4,"발견","서지우",bad)
        for req in (self.prompt(p,q,story),rw.prompt(p,self.hero,4,"강변",rule,q,bad,1200,story),
                    forks.request(q,"park",p,4,bad,self.hero,"",story),
                    school.request(4,self.hero,[p],[0],1,story,"","",600,None)):
            for taboo in ("호감도","4점","5점 만점","RINE에서만","라인에서만","좋아한다고 뜨지"):
                self.assertNotIn(taboo,req)
        self.assertEqual(life.conversation_reply(bad+"\n기억: 호감도 4점",p,q,True,4),("네가 편하고 같이 있으면 재밌거든.",""))
        self.assertNotIn("라인",life.conversation_reply(rule,p,"그렇구나",True,4)[0])
        for phrase in (bad,rule,"친밀도 5점","하트 네 개","우리 사이가 4점"):
            self.assertFalse(life.story_line_ok(phrase,""))
        self.assertTrue(life.story_line_ok("시험에서 94점 받았어!",""))
        self.assertNotEqual(rw.identity(dict(p,bond=1)),rw.identity(p))

    def test_visits(self):
        p=rw.remember(self.a,4,"선물",100)
        self.assertEqual(p["bond"],4)
        self.assertEqual(life.migrate(dict(p,bond=5,warmth=20))["bond"],4)
        p=rw.remember(dict(p,dates=1),4,"첫 데이트",1)
        self.assertTrue(life.eligible(p,True))
        for text in ("지금 우리 집에 놀러 올래?","우리집에 와","내일 우리집에서 만날래?"):
            spot=life.invite_text(text)
            self.assertEqual(spot,"living")
            self.assertEqual(life.invitation(p,text,spot,4,False,0,None),"decline")
            self.assertEqual(life.invitation(dict(p,dating=True),text,spot,4,False,0,None),"later" if "내일" in text else "now")
        self.assertIsNone(life.invite_text("우리 집에 오지 마"))
        self.assertEqual(life.invitation(dict(p,dating=True),"우리 집에 와","living",4,False,0,dict(day=4,slot=1)),"busy")

    def test_two_parts(self):
        self.assertEqual(rw.OUTING_HALF*2,rw.STORY_LENGTH)
        rows=[("park","P","족제비를 봤어."),("park","F:놀람","정말?")]
        text=rw.continuation(self.b,self.hero,4,"공원",self.story,"","골목길",rows,[("park","N","고양이를 발견했다.")])
        self.assertIn("족제비",text)
        self.assertIn("고양이",text)
        self.assertNotIn("생일 선물",text)
        self.assertEqual(rw.parse("유정: [미소] 어서 와!", "park",speaker=self.b["name"])[0][0][1],"F:미소")
        self.assertEqual(school.parse("지우: 안녕!",[0],cast=self.cast)[0][0][1],"0")


if __name__=="__main__":
    unittest.main()
