"""Offline fixtures for the writing guide, school roster and private memories."""
import json
import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"game/python-packages"))
import rw
import rw_classroom as school
import rw_club_scene as club
import rw_contacts as contacts
import rw_days as days
import rw_forks as forks
import rw_life as life


class Continuity(unittest.TestCase):
    def setUp(self):
        self.rng=random.Random(99)
        self.cast=[life.jiwoo()]
        for index,name in enumerate(("민소희","김민지"),1):
            p=life.newcomer(self.rng,self.cast,index)
            self.cast.append(dict(p,name=name,bio="서울에서 통학한다.",club="방송부",homeroom="1학년 2반",
                                  same_school=index==1,met_day=2,met_place="빵집 거리"))

    def test_cookbook_is_executable_but_examples_are_local(self):
        p=self.cast[1]
        examples={
            "인물":life.profile_request(self.cast[:1],"공원",p),
            "RINE":life.short_request(p,"찬",4,"집","","안녕","",True,None),
            "직접":life.short_request(p,"찬",4,"집","","안녕","",False,None),
            "분기":forks.request("도와줄까?","park",p,4,"","찬","",""),
            "학교":school.request(4,"찬",self.cast,[1],5,"","","",600,None)}
        for k in ("외출","첫만남","데이트"):
            examples[k]=rw.prompt(p,"찬",4,"공원","","","",900,"","",k)
        self.assertEqual(set(examples),set(rw.book.KINDS)-{"공통"})
        for key,text in examples.items():
            self.assertIn(rw.book.direction(key),text)
            self.assertTrue(rw.book._rules[key])
            self.assertLessEqual(len(rw.book.direction(key)),281)
            self.assertNotIn("수아",text)
            self.assertIn("방송부",text)

    def test_profile_fact_survives_conflicting_generation_and_migration(self):
        p=self.cast[1]
        raw=json.dumps(dict(name=p["name"],trait="꼼꼼하다",bio="다른 학교 3학년 7반 미술부",age=15,
                            hobby="라디오",detail="알겠어"))
        out=life.apply_profile(p,self.cast[:1],raw)
        self.assertEqual(out["bio"],p["bio"])
        self.assertEqual(out["age"],p["age"])
        self.assertEqual(rw.book.facts(out),rw.book.facts(life.migrate(out)))
        self.assertIn("빵집 거리",rw.memory(out))
        self.assertIn("방송부",life.offline(out,"무슨 동아리야?",True,4))
        old=rw.book.enroll(dict(name="김주희",bio="하늘고 1학년 7반 도서부에서 일한다."))
        self.assertEqual((old["same_school"],old["club"],old["homeroom"]),(True,"도서부","1학년 7반"))
        self.assertFalse(school.eligible(dict(bio="하늘고 근처에 산다.")))

    def test_new_classmate_and_first_spoken_line(self):
        self.cast[1]["campus_pending"]=True
        for _ in range(100):
            slots=school.draw(self.rng,self.cast,[0])
            self.assertIn(1,slots)
            self.assertNotIn(2,slots)
        rows=[("classroom","0:놀람","뭐?"),("classroom","N","문이 열렸다."),("classroom","1:화남","알아?")]
        self.assertEqual(school.entered(rows,1,[0,1]),[0])
        self.assertEqual(school.entered(rows,2,[0,1]),[0,1])

    def test_school_does_not_leak_private_chats(self):
        a,b,c=self.cast
        a.update(messages=[(2,False,"비밀대화")],events=["2일: 비밀데이트"],dating=True)
        story=rw.advance("",2,"약속",a["name"],"둘만의 약속")
        story=rw.advance(story,2,"발견",rw.book.audience(self.cast,[0,1]),"교내 방송을 녹음했다.")
        story=rw.advance(story,2,"관계",c["name"],"남의 편지")
        prompt=school.request(3,"찬",self.cast,[0,1,2],0,story,"","",700,dict(slot=0,day=3,time="17시"))
        for private in ("비밀대화","비밀데이트","둘만의 약속","17시",c["name"],"남의 편지"):
            self.assertNotIn(private,prompt)
        for token in ("방문 이유","방송부","교내 방송","점심시간"):
            self.assertIn(token,prompt)
        self.assertNotIn("남의 편지",rw.relevant(story,b["name"]))
        self.assertNotIn("교내 방송",rw.relevant(story,c["name"]))
        self.assertIn("교내 방송",rw.relevant(story,b["name"]))
        _,story,_=contacts.remove(self.cast,story,None,1)
        self.assertNotIn("교내 방송",story)

    def test_club_visits_and_only_same_day_greeting(self):
        for key in rw.book.CLUBS:
            self.cast[1]["club"]=key
            outcomes=set()
            for day in (2,3,4,8,9,10,141):
                for slots in ([1],[0,1]):
                    rows=days.school_event(day,"찬",self.cast,slots,0)
                    fact=club.fact(day,self.cast,slots,0)
                    self.assertIn(key,fact)
                    self.assertIn(key," ".join(r[2] for r in rows))
                    self.assertEqual(school.entered(rows,len(rows),slots),slots)
                    self.assertGreaterEqual(sum(rw.count(x[2]) for x in rows),500)
                    p=rw.remember(self.cast[1],day,"교내·"+fact)
                    self.assertTrue(club.followup(p,day))
                    self.assertFalse(club.followup(p,day+1))
                    outcomes.add(fact)
            self.assertEqual(len(outcomes),2)

    def test_open_thread_outlasts_minor_events(self):
        p=rw.remember(self.cast[1],2,"사연 당사자의 답을 기다린다.",key="미해결")
        for day in range(3,65):
            p=rw.remember(p,day,"학급 신문 이야기 "*7)
            self.assertLessEqual(len(rw.memory(p)),1000)
        self.assertIn("당사자의 답",rw.memory(p))
        p=rw.remember(p,66,"당사자가 동의했다.",key="해결")
        self.assertNotIn("미해결·",rw.memory(p))
        story=rw.advance("",1,"약속",p["name"],"4일 저녁 산책")
        story=rw.advance(story,2,"미해결",p["name"],"기다린다.",True)
        story=rw.advance(story,3,"해결",p["name"],"동의했다.",True)
        self.assertIn("1|약속|",story)
        self.assertNotIn("|미해결|",story)


if __name__=="__main__":
    unittest.main()
