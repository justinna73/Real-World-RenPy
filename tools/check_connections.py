"""Regression tests across RINE, school and the map. No API or saves needed."""
from pathlib import Path
import sys
import unittest

GAME = Path(__file__).resolve().parents[1] / "game"
sys.path.insert(0, str(GAME / "python-packages"))
import rw_acting as acting
import rw_classroom as classroom
import rw_clock as clock
import rw_date_intent as purpose
import rw_extra as extra
import rw_life as life
import rw_plans as plans
import rw_presence as presence
import rw_school_meet as school
import rw_scenery as scenery


class Connections(unittest.TestCase):
    def test_guest_label_is_not_dialogue(self):
        spoken = "나도 그건 빼고 싶어."
        for tag in ("민도윤, 미소 ", "민도윤 미소 ", "친구 A: 민도윤: [미소] ",
                    "[민도윤] [미소] ", "[민도윤, 미소] ", "[미소] 민도윤: "):
            self.assertEqual(acting.split("Mboy", tag + spoken), ("Mboy", spoken))
        for text in ("지우야, 뭐 해?", "미소가 좀 어색한데?", "나도 그건 빼고 싶어."):
            self.assertEqual(acting.extra_line(text), text)
        self.assertEqual(presence.school([("classroom","N","창가에는 지우가 있다.")],
                                         0, [0], [life.jiwoo()]), ([0],[0]))

    def test_all_cards_and_legacy_notices(self):
        self.assertTrue((GAME / "gui/phone/gift_card.svg").is_file())
        for i, (name, *_) in enumerate(life.GIFTS):
            with self.subTest(name=name):
                old = life.rw.filtered(name+" 선물을 보냈어!")
                p = {"messages":[(1,True,old)]}
                p = life.message(p,1,True,old,stamp=(1,"22:40"))
                p = life.message(p,1,True,old,stamp=(1,"22:41"),gift=i)
                p = life.message(p,1,False,old)
                page,_,_ = clock.page(life.thread(p),0,life.sent_gift)
                self.assertEqual([row[4] for row in page], [i,None,i,None])
                self.assertEqual(page[2][3], "22:41")

    def test_study_and_location_can_arrive_separately(self):
        p = life.jiwoo()
        first = "내일 수학 공부할래?"
        guess = plans.invitation(p,first,1,False,"",life.invite_text(first))
        self.assertEqual(guess,(None,"수학 공부",False))
        response = "내일 " + plans.proposed_activity(guess[1])
        p = life.message(life.message(p,1,True,first),1,False,response)
        pin = plans.pin_text(False,response,"별빛 도서관")
        self.assertIn("내일",pin)
        for text in ("도서관",pin):
            spot = life.invite_text(text,response)
            result = plans.invitation(p,text,1,False,response,spot,pin=text==pin)
            self.assertEqual(result,("library","수학 공부",False))
        self.assertEqual(plans.invitation(life.jiwoo(),pin,1,False,"","library",True),
                         ("library","",False))
        self.assertFalse(plans.invitation(p,"어제 공부했어?",1,True,response,None)[1])
        self.assertFalse(plans.invitation(p,"오늘은 공부하지 말자",1,False,response,None)[1])
        self.assertEqual(plans.invitation(p,"역에서 책 사자",1,True,"",None)[1],"책 사기")
        self.assertIn("수학",purpose.direction("library","수학 공부"))
        old = life.message(p,1,True,"내일 도서관에서 수학 공부할래?")
        self.assertEqual(plans.meeting_purpose(dict(day=2,place="library"),old),"수학 공부")
        self.assertEqual(plans.meeting_purpose(dict(day=2,place="park"),old),"")

    def test_morning_study_is_not_an_afternoon_date(self):
        words = "내일 학교 점심시간에 수학 문제 같이 풀자"
        p = life.jiwoo()
        self.assertEqual(plans.invitation(p,words,1,True,"",life.invite_text(words)),(None,"",True))
        p = life.message(p,1,True,words)
        reply = school.answer(p,2)
        self.assertIn("풀어",reply)
        p = life.message(p,1,False,reply)
        self.assertEqual(school.due([p],2),[0])
        self.assertEqual(classroom.hook_for([p],[0],2)["when"],"점심시간")
        prompt = classroom.request(2,"재성",[p],[0],0,"","","",1200,None)
        self.assertIn(words,prompt)
        self.assertFalse(school.due([school.fulfill(p,2)],2))

    def test_purpose_cut_on_entering_before_activity(self):
        for place, label, first in (("cinema","영화 관람","스크린"),("library","수학 공부","문제집"),
                                    ("pool","수영","미끄럼틀"),("arcade","게임","리듬 게임기")):
            self.assertEqual(scenery.local_cut(place,label,0), (1,""))
            self.assertEqual(scenery.local_cut(place,label,1)[0],2)
            self.assertIn(first,scenery.local_cut(place,label,1)[1])
        self.assertIsNone(scenery.local_cut("cinema","",1))

    def test_home_study(self):
        person = dict(life.jiwoo(),dating=True,bond=5,dates=1)
        msg = "우리 집에 와서 수학 공부할래?"
        spot, label, topic = plans.invitation(person,msg,1,True,"",life.invite_text(msg))
        self.assertEqual((spot,label,topic),("living","수학 공부",False))
        self.assertEqual(life.invitation(person,msg,spot,1,True,0,None),"now")
        self.assertIn("수학",life.visit_reply(person,"어서 와!",1,intent=label)[1])

    def test_outing_light(self):
        for hour in ("오후 4시","오전 11시","오후 12시","오후 6시 반",""):
            self.assertFalse(plans.evening({"time":hour}))
        for hour in ("오후 7시","오후 8시 반","20:00"):
            self.assertTrue(plans.evening({"time":hour}))

    def test_backgrounds_are_packaged(self):
        count = 0
        for place in extra.PLACES:
            last = 3 if place in ("botanical","stadium","museum","aquarium","fun","beach") else 2
            for n in range(2,last+1):
                suffixes = ("",) if place in ("aquarium","arcade","cinema") else ("_morning","_night")
                for suffix in suffixes:
                    view = GAME / "images/bg" / f"{place}_{n}{suffix}.jpg"
                    self.assertTrue(view.is_file(),view)
                    count += 1
        self.assertEqual(count,28)


if __name__ == "__main__":
    unittest.main()
