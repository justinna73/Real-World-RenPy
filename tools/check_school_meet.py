"""School promises use actual calendar days and survive roster changes."""
from pathlib import Path
import pickle
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "game/python-packages"))
import rw_days as days
import rw_life as life
import rw_plans as plans
import rw_school_meet as meet


class SchoolMeetTests(unittest.TestCase):
    def setUp(self):
        self.p=life.jiwoo()

    def decision(self,words,day=1,night=True):
        invite=words if night else words.replace("오늘","내일").replace("지금","내일")
        return meet.target(self.p,words,day,night,life.invite_text(invite))

    def test_greetings(self):
        for words in ("학교에서 보자!", "내일 학교에서 만나자", "내일 아침에 보자",
                      "내일 아침", "교실", "내일 아침 교실에서 만나", "학교에서 봐~",
                      "교문에서 만날까?", "하늘고에서 보자 ㅋㅋ", "우리 내일 같이 등교하자",
                      "내일 학교 후문에서 보자", "내일 수업 전에 만나자"):
            for night in (False,True):
                with self.subTest(words=words,night=night):
                    self.assertEqual(self.decision(words,night=night),2)
        self.assertEqual(meet.target(dict(bio="하늘고 도서부"),"학교에서 보자",1,True),2)
        for p in (None,dict(name="연우",same_school=False),dict(bio="다른 학교에 다닌다")):
            self.assertIsNone(meet.target(p,"학교에서 보자!",1,True,"school"))

    def test_not_a_morning_meeting(self):
        for words in ("오늘 학교에서 보자", "지금 교문에서 봐", "내일 학교에서 오후 4시에 만나자",
                      "내일 아침 8시에 학교에서 보자", "학교에서 네 시 반에 보자", "학교에서 16:30에 봐",
                      "수업 후에 학교에서 보자", "학교 끝나고 교문에서 보자", "학교에서 방과 후에 만나자",
                      "학교에서 오후에 봐", "학교에서 데이트할래?", "학교에서 보지 말자",
                      "학교에서 못 만나", "내일 학교에서 만나지 마", "학교에서 보자던 약속 취소",
                      "내일 학교에서 뭐 해?", "학교에서 봤어", "내일 아침에 공원에서 봐",
                      "내일 학교 말고 한강에서 보자", "내일 하늘고등학교에서 만날래?", "오늘 하늘고등학교에서 만날래?"):
            for night in (False,True):
                with self.subTest(words=words,night=night):
                    self.assertIsNone(self.decision(words,night=night))
        self.assertIsNone(meet.target(self.p,"학교에서 보자",1,True,"school",pin=True))
        for pin,expected in ((None,None),(True,None),(False,2)):
            self.assertEqual(meet.target(self.p,"내일 하늘고등학교에서 만날래?",1,True,"school",pin=pin),expected)
        self.assertIsNone(meet.target(self.p,"내일 아침 보자",1,True,"park"))

    def test_every_playable_day(self):
        for day in range(1,days.LAST_DAY+1):
            next_class=next((n for n in range(day+1,days.LAST_DAY+1) if not days.free_day(n)),None)
            self.assertEqual(self.decision("학교에서 보자!",day),next_class)
            self.assertEqual(self.decision("내일 학교에서 보자!",day),day+1 if next_class==day+1 else None)
        self.assertEqual(self.decision("학교에서 보자!",4),7)  # Fri → Mon
        self.assertEqual(days.display_date(self.decision("학교에서 보자!",59)),"5월 6일 수요일")

    def test_slots_and_fulfillment(self):
        first=meet.schedule(self.p,2)
        second=meet.schedule(dict(name="이슬",same_school=True),2)
        outside=meet.schedule(dict(name="도연",same_school=False),2)
        self.assertNotIn("school_meet_day",self.p)
        roster=pickle.loads(pickle.dumps([outside,second,life.migrate(first)]))
        self.assertEqual(meet.due(roster,2),[1,2])
        self.assertEqual(meet.due(roster[1:],2),[0,1])
        self.assertEqual(meet.due(roster,3),[])
        self.assertEqual(meet.due([meet.schedule(self.p,5)],5),[])
        self.assertEqual(meet.fulfill(first,1),first)
        self.assertEqual(meet.fulfill(first,2),self.p)
        self.assertEqual(meet.fulfill(self.p,2),self.p)

    def conversation(self,*messages,day=1):
        p=self.p
        for i,text in enumerate(messages):
            p=life.message(p,day,i%2==0,text,(day+1,"00:10"))
        return p

    def test_private_response_to_public_confession(self):
        messages=(
            "내일 학교에서 공개 프로포즈 하고싶어 모두 앞ㅇ",
            "공개는 조금 부끄러운데… 우리끼리 먼저 얘기해보자.",
            "싫어 내일 할 거니까 마음 단단히 먹고 학교에 오렴… 오전 수업시간 끝나자마자 바로 고백할거야",
            "야 공개는 진짜 부끄럽다니까… 그래도 네 마음은 고마워.",
        )
        p=self.conversation("오늘 뭐 했어?","집에 있었어.",*messages,"잘 자","좋은 꿈 꿔!")
        original=pickle.dumps(p)
        result=meet.thread(p,2)
        self.assertEqual(result,dict(kind="public",when="오전 수업 직후",private=True,
                                     lines=list(zip("PFPF",messages))))
        self.assertEqual(meet.due([dict(name="외부",same_school=False),p],2),[1])
        self.assertEqual(meet.thread(p,3),{})
        self.assertEqual(meet.thread(dict(p,jiwoo=False,name="연우",same_school=False),2),{})
        resolved=meet.fulfill(p,2)
        self.assertFalse(resolved["dating"])
        self.assertEqual(resolved["messages"],p["messages"])
        self.assertEqual(pickle.dumps(p),original)
        saved=life.migrate(pickle.loads(pickle.dumps(resolved)))
        self.assertEqual(meet.thread(saved,2),{})
        self.assertEqual(meet.due([saved],2),[])
        self.assertEqual(meet.fulfill(saved,2),saved)

    def test_topics_and_old_messages(self):
        for text,kind,when in (
                ("내일 1교시 끝나고 너한테 고백할 거야","confession","첫 수업 직후"),
                ("내일 학교에서 공개 고백하고 싶어","public","등교 직후"),
                ("내일 학교에서 다른 애들 앞에서 프러포즈 해보고 싶어","public","등교 직후"),
                ("내일 오전 수업이 다 끝나면 고백하려고","confession","오전 수업 직후"),
                ("학교에서 너한테 할 말 있어","talk","등교 직후"),
                ("내일 아침에 같이 등교하자!","walk","등굣길"),
                ("내일 학교 점심시간에 수학 문제 같이 풀자","study","점심시간"),
                ("내일 쉬는 시간에 네 우산 돌려줄게","item","쉬는 시간"),
                ("내일 교실에서 줄 게 있어","item","등교 직후")):
            with self.subTest(text=text):
                p=dict(self.p,messages=[(1,True,text),(1,False,"응, 알겠어.")])
                self.assertEqual(meet.thread(p,2),dict(kind=kind,when=when,private=False,
                    lines=[("P",text),("F","응, 알겠어.")]))
        implicit=self.conversation("학교에서 할 말 있어","알겠어.",day=4)
        self.assertEqual(meet.thread(implicit,5),{})
        self.assertEqual(meet.thread(implicit,7)["kind"],"talk")
        self.assertEqual(meet.thread(self.conversation("내일 학교에서 고백할게","응",day=4),7),{})
        self.assertEqual(meet.thread(self.conversation("학교에서 보자","그래","할 얘기가 있어","뭔데?"),2)["kind"],"talk")

    def test_changes_and_cancellation(self):
        opening=("내일 학교에서 고백할게","응, 알겠어.")
        for change in ("아까 얘기는 없던 일로 하자","고백은 안 할게","내일 못 가","우리 약속 취소하자",
                       "아니, 내일 오후에 하자","그럼 학교 끝나고 보자","시간은 오후 4시로 바꿔서 보자"):
            with self.subTest(change=change):
                p=self.conversation(*opening,change,"알았어.")
                self.assertEqual(meet.due([p],2),[])
        for refusal in ("고백은 하지 마.", "내일 학교 못 가.", "내일은 안 되겠다. 다음에 하자."):
            self.assertEqual(meet.thread(self.conversation(opening[0],refusal),2),{})
        p=self.conversation(*opening,"그럼 오전 수업 끝나고 하자","응.","그럼 지금 뭐 해?","책 봐.")
        self.assertEqual(meet.thread(p,2)["when"],"오전 수업 직후")
        private=self.conversation("내일 학교에서 공개 고백할게","우리끼리 먼저 얘기하자.",
                                  "그래 그럼 우리끼리 얘기하자","좋아!")
        self.assertEqual(meet.thread(private,2)["kind"],"talk")
        self.assertTrue(meet.thread(private,2)["private"])

    def test_no_inferred_promise_from_casual_chat(self):
        for text in ("학교에서 보자!", "내일 학교에서 뭐 해?", "내일 학교에서 시험 보는데 무서워",
                     "내일 학교에서 친구가 공개 고백한대", "어제 학교에서 고백했어", "내일 학교에서 게임 같이 하자", "학교에서 우산 빌려줘서 고마워",
                     "공개 프로포즈 하고 싶어", "내일 공원에서 고백할게", "내일 방과 후 학교에서 고백할게",
                     "내일 오후 4시에 학교에서 고백할게", "내일 학교 끝나고 공부 같이 하자",
                     "모레 학교에서 네 책 돌려줄게", "금요일 교실에서 선물 줄게", "다른 학교에서 공부하자"):
            with self.subTest(text=text):
                p=self.conversation(text,"고마워. 내일 학교에서 얘기하자.")
                self.assertEqual(meet.thread(p,2),{})
                self.assertEqual(meet.due([p],2),[])
        old=self.conversation("내일 학교에서 수학 문제 같이 풀자","응!",*(["응","응"]*25))
        self.assertEqual(meet.thread(old,2),{})

    def booking(self,words,day=1,booked=2):
        when=plans.default(days.free_day(booked))
        p=life.message(self.p,day,True,words,(day+1,"00:15"))
        p=life.message(p,day,False,"좋아! 내일 "+when+"에 하늘고등학교에서 보자!")
        return [p],dict(place="school",day=booked,slot=0,time=when,date=True)

    def test_old_greeting_conversion(self):
        for words,day,booked,expected in (
                ("학교에서 보자!",1,2,2), ("내일 학교에서 만나자",1,2,2),
                ("학교에서 보자!",4,5,7), ("학교에서 보자!",1,1,2)):
            original,plan=self.booking(words,day,booked)
            original[0]=life.message(original[0],day,True,"응 잘 자!")
            cast,new_plan=meet.migrate(original,plan,day,booked>day)
            self.assertIsNone(new_plan)
            self.assertNotIn("school_meet_day",original[0])
            self.assertEqual(meet.due(cast,expected),[0])
            self.assertEqual(cast[0]["messages"],original[0]["messages"])
            self.assertEqual(meet.migrate(cast,new_plan,day,True),(cast,None))
        cast,plan=self.booking("학교에서 보자!")
        self.assertIsNone(meet.migrate(cast,plan,2,False,before_class=True)[1])

    def test_afternoon_map_old_plan(self):
        cast,plan=self.booking("학교에서 보자!")
        before=pickle.dumps(cast)
        updated,remaining=meet.migrate(cast,plan,2,False,before_class=False)
        self.assertIsNone(remaining)
        self.assertEqual(pickle.dumps(updated),before)
        self.assertNotIn("school_meet_day",updated[0])
        for explicit in ("내일 학교에서 오후 4시에 보자!", "내일 하늘고등학교에서 만날래?", "잘 자"):
            cast,plan=self.booking(explicit)
            self.assertEqual(meet.migrate(cast,plan,2,False,before_class=False),(cast,plan))

    def test_preserve_explicit_or_ambiguous_plans(self):
        for words,day in (("내일 학교에서 만날래?",4), ("내일 하늘고등학교에서 만날래?",1),
                          ("내일 학교에서 4시에 보자",1), ("방과 후에 학교에서 보자",1),
                          ("내일 교문에서 데이트하자",1), ("잘 자",1)):
            cast,plan=self.booking(words,day,day+1)
            self.assertEqual(meet.migrate(cast,plan,day,True),(cast,plan))
        cast,plan=self.booking("학교에서 보자!")
        for changed in (dict(time="오후 5시"),dict(place="park"),dict(slot=1),dict(day=4)):
            old=dict(plan,**changed)
            self.assertEqual(meet.migrate(cast,old,1,True),(cast,old))
        for update in ("오후 4시로 바꿔 줘", "내일 공원에서 보자", "약속 취소하자"):
            newer=[life.message(cast[0],1,True,update)]
            self.assertEqual(meet.migrate(newer,plan,1,True),(newer,plan))
        for prior in ("내일 4시에 학교에서 만나자", "내일 하늘고등학교에서 만날래?"):
            original,plan=self.booking(prior)
            repeated=[life.message(original[0],1,True,"학교에서 보자!")]
            self.assertEqual(meet.migrate(repeated,plan,1,True),(repeated,plan))


if __name__=="__main__":
    unittest.main()
