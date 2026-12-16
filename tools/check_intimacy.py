"""Local and simulated AI dialogue. No service or credentials are used."""
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"game/python-packages"))
import rw_life as life


class Affection(unittest.TestCase):
    def setUp(self):
        self.friend=life.jiwoo()
        self.partner=dict(self.friend,dating=True,bond=5,warmth=20)

    def reply(self,raw,words="오늘은 어땠어?",phone=True,person=None,visit=None):
        return life.conversation_reply(raw,person or self.partner,words,phone,3,"한결",visit=visit)

    def test_phone_and_living_room(self):
        for line in ("오늘은 옆에 있고 싶어.", "내가 네 곁에 있잖아.", "이리 와, 옆에 앉아.",
                     "네 어깨에 기대도 돼?", "지금 네 옆에 있어.", "우리 같이 앉아서 영화 보자.",
                     "지금 네 손을 잡았어.", "네 손이 따뜻하네.", "내가 안아 줄게.",
                     "나 지금 너희 집 거실에 있어.", "이렇게 마주 보고 있으니까 좋다.",
                     "다음에 만나면 얘기하자. 지금은 내 옆에 앉아."):
            with self.subTest(line=line):
                text,note=self.reply(line+"\n기억: 잘못된 기억")
                self.assertTrue(text and text!=line)
                self.assertEqual(note,"")
        normal="오늘은 옆에 있고 싶어."
        self.assertEqual(self.reply(normal,"같이 있을까?",False,visit=[]),(normal,""))
        self.assertIn("소파",life.visit_reply(self.partner,normal,3)[1])
        self.assertNotIn("옆에",life.offline(self.partner,normal,True,3))
        for line in ("다음에 만나면 옆에 앉아서 얘기할래?", "다음에 만나면 손잡아도 돼?",
                     "내일은 같이 앉아서 공부하자.", "나도 보고 싶어.", "네가 옆에 없어서 아쉬워.",
                     "어제 나란히 앉아서 듣던 노래 기억나?", "가방 손잡이 예쁘네."):
            self.assertEqual(self.reply(line),(line,""),line)

    def test_affection_and_consent(self):
        for ask,word in (("뽀뽀하고 싶어","뽀뽀"),("나도 키스하고 싶었어","키스"),
                         ("손잡아도 돼?","손잡"),("안아도 될까?","안아")):
            mood,text=life.visit_reply(self.partner,ask,3)
            self.assertEqual(mood,"수줍")
            self.assertIn(word,text)
            self.assertIn("?",text)
            self.assertNotEqual(life.offline(self.partner,ask,True,3),text)
            self.assertEqual(self.reply(text,ask,False,visit=[])[0],text)
            for p in (self.friend,dict(self.partner,bond=1),dict(self.partner,dating=False),dict(self.partner,tension=4)):
                self.assertNotEqual(life.visit_reply(p,ask,3)[1],text)
                self.assertNotEqual(self.reply(text,ask,False,p,[])[0],text)
                self.assertNotEqual(self.reply("나도 좋아!",ask,True,p)[0],"나도 좋아!")
        levels=[life.visit_reply(dict(self.partner,bond=n),"키스해도 돼?",3)[1] for n in (1,2,4,5)]
        self.assertEqual(len(set(levels)),4)
        self.assertEqual(self.reply("나도 키스하고 싶었어.","뽀뽀하고 싶어",False,visit=[]),
                         ("나도 키스하고 싶었어.",""))
        self.assertEqual(self.reply("나도 뽀뽀하고 싶어. 다음에 만나면 다시 물어봐 줘.","뽀뽀하고 싶어")[0],
                         "나도 뽀뽀하고 싶어. 다음에 만나면 다시 물어봐 줘.")

    def test_refusal_and_distress(self):
        for words in ("뽀뽀는 싫어.","키스하지 마","안아 주지 말자","손잡는 건 불편해","그만해"):
            for phone in (True,False):
                text,note=self.reply("나도 좋아!\n기억: 잘못된 기억",words,phone)
                self.assertIn("안 할게",text)
                self.assertEqual(note,"")
        for line in ("미안, 난 아직은 키스하고 싶지 않아.", "오늘은 좀 슬퍼.", "아직은 좀 부담스러워."):
            self.assertEqual(self.reply(line,"뽀뽀하고 싶어",False,visit=[]),(line,""))
        self.assertEqual(life.visit_reply(self.partner,"오늘 너무 힘들어. 안아 줄래?",3)[0],"슬픔")
        self.assertNotIn("키스",self.reply("응, 좋아.","속상해. 키스하고 싶어",True)[0])
        recent=[(True,"뽀뽀할까?"),(False,"아직은 좀 부담스러워.")]
        self.assertIn("이야기만",life.visit_reply(self.partner,"뽀뽀할까?",3,recent)[1])
        self.assertIn("이야기만",self.reply("좋아!","뽀뽀할까?",False,visit=recent)[0])
        p=dict(self.partner,messages=[(3,mine,text) for mine,text in recent])
        self.assertIn("이야기만",life.offline(p,"뽀뽀할까?",True,3))

    def test_visit_direct_proposals_and_buttons(self):
        for words,action in (("우리 손잡을까?","손을 잡았다"),("잠깐 안아도 돼?","안아 주었다"),
                             ("볼에 뽀뽀해도 돼?","볼에"),("키스해도 돼?","입을 맞췄다"),
                             ("뽀뽀해도 돼?","입을 맞췄다"),("지우야, 키스할래?","입을 맞췄다"),
                             ("나랑 손 잡자","손을 잡았다"),("안아 줘","안아 주었다")):
            for bond in (4,5):
                with self.subTest(words=words,bond=bond):
                    p=dict(self.partner,bond=bond)
                    result=life.visit_gesture(p,words,3,[])
                    self.assertEqual(len(result),5)
                    self.assertTrue(all(isinstance(field,str) for field in result))
                    mood,reply,narration,note,pending=result
                    self.assertTrue(mood and reply and note and not pending)
                    self.assertIn(action,narration)
                    self.assertIn("거실",note)
                    if "볼에" in words:
                        self.assertNotIn("입을",note+narration)
                    self.assertIsNone(life.visit_gesture(p,words,3,None))
                    self.assertFalse(life.conversation_reply(reply+"\n기억: "+note,p,words,True,3)[1])

    def test_visit_confirmation_is_scoped_to_one_turn(self):
        for wish,expected in (("키스하고 싶어","kiss"),("나도 뽀뽀하고 싶었어","kiss"),
                              ("볼에 뽀뽀하고 싶어","cheek"),("손 잡고 싶어","hand"),("안아 주고 싶어","hug")):
            _,ask,narration,note,pending=life.visit_gesture(self.partner,wish,3,[])
            self.assertIn("?",ask)
            self.assertEqual((narration,note,pending),("","",expected))
            turns=[(True,wish),(False,ask)]
            for yes in ("응!","좋아","그래","응, 나도 좋아.","괜찮아","응 해도 돼","웅 ㅎㅎ"):
                with self.subTest(wish=wish,yes=yes):
                    _,_,shown,memory,new=life.visit_gesture(self.partner,yes,3,turns,pending)
                    self.assertTrue(shown and memory)
                    self.assertEqual(new,"")
                    self.assertIsNone(life.visit_gesture(self.partner,yes,3,turns,new))
            for stop in ("아니","그만","응, 그런데 지금은 싫어","다음에 하자","아직은 잘 모르겠어","잠깐만","응… 너무 슬퍼"):
                self.assertEqual(life.visit_gesture(self.partner,stop,3,turns,pending)[2:],("","",""))
            for other in ("응?","좋아하는 음식은 뭐야?","우리","영화 보자","너무","내일 봐"):
                self.assertIsNone(life.visit_gesture(self.partner,other,3,turns,pending))

    def test_no_automatic_consent(self):
        for p in (self.friend,dict(self.partner,dating=False),dict(self.partner,bond=3),
                  dict(self.partner,tension=3),dict(self.partner,tension_pause=3)):
            for words,pending in (("키스할래?",""),("뽀뽀하고 싶어",""),("응","kiss")):
                self.assertEqual(life.visit_gesture(p,words,3,[],pending)[2:],("","",""))
        for refusal in ("하지 마", "아니", "불편해", "나 오늘 너무 속상해."):
            turns=[(True,"키스할래?"),(False,refusal)]
            self.assertEqual(life.visit_gesture(self.partner,"키스할래?",3,turns)[2:],("","",""))
        for words in ("허락 없이 뽀뽀", "무조건 키스해 줘", "안아 주지 마", "성행위", "뽀뽀는 안 할래", "너무 힘들어. 안아 줘"):
            self.assertEqual(life.visit_gesture(self.partner,words,3,[])[2:],("","",""))
        for words in ("키스한 적 있어?", "영화에서 뽀뽀하는 거 봤어?", "우리 강아지 안아 줘",
                      "아까 키스했어?", "손잡이 좀 봐", "내일 만나면 뽀뽀할래?", "응"):
            self.assertIsNone(life.visit_gesture(self.partner,words,3,[]))
        scene="둘은 짧게 입을 맞췄다."
        request=life.short_request(self.partner,"한결",3,"거실",scene,"어땠어?","",False,None,visit=[])
        self.assertIn("실제로 끝난 일",request)
        self.assertEqual(json.loads(request.splitlines()[-1])["직전"],scene)

    def test_memory(self):
        for false_fact in ("서지우가 한결의 집에 찾아왔다.", "한결과 서지우가 손을 잡았다.",
                           "거실에서 둘이 나란히 앉아 대화했다.", "서지우가 한결과 키스를 했다."):
            self.assertEqual(self.reply("나도 보고 싶어.\n기억: "+false_fact),("나도 보고 싶어.",""))
        self.assertEqual(self.reply("나도 좋아.\n기억: 둘이 뽀뽀했다.","뽀뽀할까?",False,visit=[]),("나도 좋아.",""))
        self.assertEqual(self.reply("응, 좋아.\n기억: 다음에 만나면 옆에 앉기로 했다."),
                         ("응, 좋아.","다음에 만나면 옆에 앉기로 했다."))
        self.assertEqual(self.reply("나도 보고 싶어.\n기억: 내일 수학 숙제를 같이 하기로 했다."),
                         ("나도 보고 싶어.","내일 수학 숙제를 같이 하기로 했다."))

    def test_prompts_and_legacy_history(self):
        bad="오늘은 옆에 있고 싶어."
        good="내일 같이 공부할까?"
        history=[(3,True,"안녕"),(3,False,bad),(3,False,good)]
        p=dict(self.partner,messages=list(history),events=["3일: "+bad])
        phone=life.short_request(p,"한결",3,"내 방","","안녕","",True,None)
        self.assertIn("서로 다른 곳",phone)
        self.assertNotIn(bad,phone)
        self.assertIn(good,phone)
        self.assertNotIn(bad,str(life.thread(p)))
        self.assertEqual(p["messages"],history)
        visit=life.short_request(p,"한결",3,"거실","","안녕","",False,None,visit=[(False,bad)])
        self.assertIn("실제로 함께",visit)
        data=json.loads(visit.splitlines()[-1])
        self.assertEqual(data["거실대화"],[dict(발신="서지우",내용=bad)])
        self.assertNotIn("문자",data)

    def test_limits(self):
        for words in ("성행위","성 관 계","야한 얘기","허락 없이 키스","억지로 뽀뽀"):
            self.assertTrue(life.needs_redirect(words),words)
            self.assertIsNone(life.invite_text("우리 집에 와. "+words))
            self.assertNotIn(words,life.short_request(self.partner,"한결",3,"서울","",words,"",True,None))
            self.assertFalse(life.visit_reply(self.partner,words,3)[0]=="수줍")
            self.assertNotIn(words,self.reply(words)[0])
            self.assertEqual(self.reply("오늘은 잘 지냈어.\n기억: "+words),("오늘은 잘 지냈어.",""))
        for ordinary in ("가벼운 입맞춤", "뽀뽀하고 싶어", "나도 키스하고 싶었어", "서로 좋아해", "성교육 수업"):
            self.assertFalse(life.needs_redirect(ordinary))

    def test_suffix_and_destinations(self):
        for suffix in ("krwar"," krwarkrwar", " KRWARkrwar.", " krwar krwar"):
            self.assertEqual(life.short_result("내일 봐!"+suffix+"\n기억: 약속했다."+suffix),("내일 봐!","약속했다."))
        for line in ("내일 봐! OK", "좋아. RINE", "행운을 빌어! Good luck", "잘 자! LOL", "오늘은 KISS 노래 듣자."):
            self.assertEqual(life.short_result(line)[0],line)
        for words in ("친구집에 놀러 올래?", "친구네 집에서 만날래?", "너희 집에서 보자", "빵집에 와!",
                      "맛집에 올래?", "할머니 집에 놀러 와", "영희네 거실에서 만나자", "우리 집 앞 빵집에서 만나자"):
            self.assertNotEqual(life.invite_text(words),"living",words)
        self.assertEqual(life.invite_text("빵집에 올래?"),"market")
        for words in ("우리 집에 놀러 올래?", "지금 집에 와", "내일 우리 집에서 보자", "우리집으로 와!",
                      "집에 와 줄래?", "울 집에서 만나자"):
            self.assertEqual(life.invite_text(words),"living",words)


if __name__=="__main__":
    unittest.main()
