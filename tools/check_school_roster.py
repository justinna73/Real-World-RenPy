"""Cross-grade attendance, old saves, scheduled greetings and streamed lessons."""
import json
from pathlib import Path
import random
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "game" / "python-packages"))
import rw_classroom as school
import rw_days as days
import rw_life as life
import rw_presence as presence
import rw_school_beats as beats
import rw_storybook as book


class SchoolRoster(unittest.TestCase):
    def setUp(self):
        self.hero="나대성"
        jiwoo=life.jiwoo()
        other=life.newcomer(random.Random(5), [jiwoo], 1)
        self.senior=dict(other,name="신봄",same_school=True,age=17,homeroom="2학년 5반",
                         club="사진부",bio="하늘고 2학년 5반 사진부원이다.")
        self.cast=[jiwoo,self.senior,dict(self.senior,name="최유정",same_school=False,bio="다른 학교 학생이다.")]

    def prompt(self, day=3, slots=(0,1)):
        return school.request(day,self.hero,self.cast,slots,3,"","","",850,None)

    def test_migration_and_new_students(self):
        old=dict(self.senior,homeroom=book.ROOM,bio="하늘고 1학년 3반 짝. 주인공과 같은 반 친구.")
        fixed=life.migrate(old)
        self.assertEqual(fixed["homeroom"],"2학년 3반")
        self.assertNotIn("같은 반",fixed["bio"])
        self.assertNotIn("짝",fixed["bio"])
        self.assertEqual(life.migrate(fixed)["homeroom"],fixed["homeroom"])
        self.assertEqual(old["homeroom"],book.ROOM)
        self.assertTrue(book.visit(old))
        self.assertEqual(book.room(dict(self.senior,age=16)),"2학년 5반")
        self.assertEqual(book.room(dict(name="신봄",bio="하늘고 2학년 6반 사진부")),"2학년 6반")
        self.assertEqual(book.room(dict(self.cast[0],age=17,homeroom="2학년 3반")),book.ROOM)
        for seed in range(70):
            p=life.newcomer(random.Random(seed),self.cast[:1],1)
            self.assertEqual(book.grade(p),2 if p["age"]==17 else 1)
            self.assertEqual(book.room(p),p["homeroom"])
            self.assertEqual(book.room(life.migrate(p)),p["homeroom"])
        for bad in ("하늘고 1학년 3반", "난 1학년이야.", "같은 반 짝꿍", "하늘고 남학생"):
            self.assertFalse(book.compatible(bad,self.senior))
        self.assertFalse(book.conflict(self.senior,"나는 1학년 3반 앞 복도에서 기다릴게."))
        self.assertFalse(book.conflict(self.senior,"너랑 같은 반이 아니잖아."))

    def test_visit_not_lesson(self):
        prompt=self.prompt()
        self.assertIn("주인공은 하늘고 1학년 3반 남학생",prompt)
        self.assertNotIn("내 옆에 앉았다",prompt)
        data=json.loads(prompt.split("\n자료 ")[-1])
        self.assertEqual(data["학적"],{"학생0":"1학년 3반 같은 반","학생1":"2학년 5반 방문"})
        self.assertIn("복도",data["오늘소재"])
        self.assertIn("학생1",data["방문 이유"])
        self.assertIn("2학년 5반",school.arrival(self.cast,[1],3,generated=True)[0][2])
        for day in (2,3,4,7,8,9,141):
            rows=days.school_event(day,self.hero,self.cast,[0,1,2],3)
            text=" ".join(r[2] for r in rows)
            self.assertIn("2학년 5반 신봄",text)
            self.assertIn("자기 반으로 돌아갔다",text)
            self.assertNotIn("우리 반 창문",text)
            self.assertNotIn("최유정",text)
            now,heard=presence.school(rows,len(rows)-1,[0,1,2],self.cast)
            self.assertEqual(heard,[0,1])
            self.assertNotIn(1,now)

    def test_saved_appointment_and_private_meeting(self):
        self.senior["school_meet_day"]=3
        self.assertEqual(school.sessions(self.cast,3),[[1]])
        greeting=school.arrival(self.cast,[1],3)
        self.assertIn("복도",greeting[0][2])
        self.assertIn("조회 전 약속",self.prompt(slots=(1,)))
        rows=days.school_event(3,self.hero,self.cast,[1],3)
        self.assertFalse(any(loc=="school" for loc,_,_ in rows))
        self.assertIn("조회 전에",rows[-1][2])
        for kind in ("talk","walk","study","item","public","confession"):
            hook=dict(kind=kind,when="첫 수업 직후",private=True,lines=[])
            scene=beats.opening(self.senior,hook,3)+beats.offline(self.senior,hook,3)
            words=" ".join(t for _,_,t in scene)
            self.assertIn("자기 반에서 돌아온 신봄",words)
            self.assertNotRegex(words,"문턱을 넘|책상|칠판|같은 반")

    def test_reject_bad_generation_and_note_across_chunks(self):
        opts=dict(cast=self.cast,hero=self.hero,aliases={})
        invalid=("학생1: 나도 1학년이야.\n학생1: 우리는 같은 반이잖아.\n"
                 "묘사: 1학년 3반 신봄이 손을 흔들었다.\n나: 나는 2학년 5반이야.\n"
                 "묘사: 신봄이 내 옆자리에 앉았다.\n학생2: 거기서 만나.\n"
                 "기억: 발견|신봄과 나대성은 같은 반 친구가 됐다.")
        rows,_,note=school.parse(invalid,[1,2],**opts)
        self.assertEqual((rows,note),([],""))
        rows,_,_=school.parse("묘사: 수학 수업이 시작됐다.\n학생1: 자, 한 문제 더 풀어 봐.",[1],**opts)
        self.assertFalse(rows)
        self.assertFalse(school.parse("학생1: 다음 문제로 넘어가자.",[1],**opts)[0])
        rows,_,note=school.parse("묘사: 수업이 끝났다. 복도에서 신봄이 손을 흔들었다.\n"
                                 "학생1: [미소] 잠깐 얘기할까?\n기억: 발견|복도에서 신봄을 만났다.",[1],**opts)
        self.assertEqual([row[1] for row in rows],["N","1:미소"])
        self.assertIn("신봄",note)

    def test_class_bell_removes_only_visitors(self):
        def lines(*rows):
            return [("classroom",actor,text) for actor,text in rows]
        prior=lines(("0","어서 와."),("1","얘기 다 했어."),("N","수업이 시작됐다."),("1","다시 왔어."))
        self.assertEqual(presence.school(prior,3,[0,1],self.cast),([0],[0,1]))
        self.assertEqual(presence.school(prior[2:],1,[0,1],self.cast),([],[]))
        later=prior+lines(("N","쉬는 시간, 신봄이 문 앞에서 나를 불렀다."))
        self.assertEqual(presence.school(later,4,[0,1],self.cast),([0,1],[0,1]))


if __name__=="__main__":
    unittest.main()
