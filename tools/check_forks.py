"""Offline checks for the playable, player-written ending and its fallback."""
from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "game/python-packages"))
import rw
import rw_forks as forks
import rw_forks_local as local
import rw_life as life
import rw_persona as persona


WORDS = "마지막 한 장은 어떻게 할까?"
MAIN = """친구: 나는 마지막 한 장을 그냥 비워 두는 것도 좋을 것 같아. 저기 아직도 사진 찍는 사람들 봐.
묘사: 가게 앞에 걸린 사진들이 바람을 타고 천천히 돌아갔다. 유리창에 비친 우리 얼굴이 사진 틈에서 보였다.
나: 그럼 이건 어떨까? 지금까지 찍은 사진을 전부 꺼내서 여기다 나란히 놓고 보는 거야.
친구: 아까 네가 눈 감은 것도 넣어야 돼. 그 사진 없으면 내가 왜 갑자기 웃기 시작했는지 기억 안 날걸.
묘사: 사진을 시간 순서로 늘어놓았다. 첫 번째 사진에는 햇빛이 너무 밝아서 하얗게 날아간 하늘만 나왔다.
나: 우리 이걸 다 들고 찍을까? 아니면 마지막 한 장은 네가 말한 대로 남겨 둘까?
"""
FIRST = """선택1: 우리 사진을 들고 찍자.
친구: 좋아. 그러면 네가 이쪽을 들어 줘. 내가 사진 두 장을 겹쳐서 반대쪽에 들고 있을게.
묘사: 셔터 소리가 들리는 순간 바람이 불어왔다. 내 손에 들고 있던 사진 두 장이 동시에 뒤집혔다.
나: 어차피 사진 뒷면에 날짜가 적혀 있으니까 나중에 우리가 언제 찍었는지 바로 알 수 있겠다.
기억1: 바람에 뒤집힌 사진을 들고 같이 웃었다.
"""
SECOND = """선택 2： 한 장은 남겨 두자.
친구：응. 지금 다 써 버리면 나중에 정말 찍고 싶은 게 생겼을 때 조금 아쉬울 것 같아.
묘사: 그 애가 카메라를 조심스럽게 가방에 넣었다. 나는 사진을 다시 꺼내 순서대로 정리했다.
나: 맨 앞에 있는 하늘 사진은 네가 가져가. 다음에 또 찍게 되면 그날 하늘이랑 비교해 보자.
기억 2： 마지막 한 장을 아껴 두기로 했다.
"""


class StreamedForkTests(unittest.TestCase):
    def test_request_uses_limited_context(self):
        p = life.jiwoo()
        tail = "먼 옛날" + "봄"*442 + "노란 봉투를 펼쳤다."
        request = forks.request(WORDS,"market",p,3,tail,"찬","말수가 적다","")
        packet = json.loads(request.rsplit("\n자료 ",1)[1])
        self.assertEqual(packet["방금나눈말"],tail[-450:])
        self.assertEqual(packet["직접쓴말"],WORDS)
        self.assertEqual(packet["장소"],rw.PLACES["market"])
        self.assertIn(p["name"],packet["친구"])
        self.assertNotIn("오X워치",packet["친구"])

    def test_incremental_complete_lines_do_not_leak_endings(self):
        self.assertEqual(forks.parse("",WORDS),([],[]))
        self.assertEqual(forks.parse(MAIN.splitlines()[0],WORDS),([],[]))
        self.assertEqual(forks.parse(MAIN.replace("친구:","나:"),WORDS),([],[]))
        base,options = forks.parse(MAIN,WORDS)
        self.assertEqual([a for a,_ in base],list("FNPFNP"))
        self.assertEqual(options,[])
        partial = MAIN
        for line in (FIRST+SECOND).splitlines()[:-2]:
            partial += line+"\n"
            self.assertEqual(forks.parse(partial,WORDS),(base,[]))
        main,branches = forks.parse(MAIN+FIRST+SECOND,WORDS)
        self.assertEqual(main,base)
        self.assertEqual([c for c,_,_ in branches],["우리 사진을 들고 찍자.","한 장은 남겨 두자."])
        self.assertIn("셔터",branches[0][1][1][1])
        self.assertNotIn("셔터",str(branches[1]))
        self.assertEqual([memory for _,_,memory in branches],
                         ["바람에 뒤집힌 사진을 들고 같이 웃었다.","마지막 한 장을 아껴 두기로 했다."])

    def test_missing_and_duplicate_outcomes(self):
        for second in (SECOND.replace("한 장은 남겨 두자.","우리 사진을 들고 찍자."),
                       FIRST.replace("선택1","선택2").replace("우리 사진을 들고 찍자.","찍을까?"),
                       SECOND.replace("친구：","묘사："),SECOND.replace("한 장은 남겨 두자.","가"*43),
                       SECOND.replace("선택 2：","선택 세 번째:")):
            main,options = forks.parse(MAIN+FIRST+second,WORDS)
            self.assertEqual(main,forks.parse(MAIN,WORDS)[0])
            self.assertEqual(options,[])

    def test_memory_fallback_and_length(self):
        raw = MAIN+FIRST.replace("기억1:","기억2:")+SECOND.replace("마지막 한 장을 아껴 두기로 했다.","꿈"*90)
        _,branches = forks.parse(raw,WORDS)
        self.assertEqual(branches[0][2],branches[0][1][-1][1][:70])
        self.assertEqual(branches[1][2],"꿈"*70)

    def test_filtering_and_display_limits(self):
        duplicate = "**친구: [봄] 스타벅스 핫초코를 마셨다.**\n"
        raw = (MAIN+duplicate*2+"친구: 오버워치 한 판 할래?\n친구: 약속 시간은 게임에서 정하자.\n"
               +"묘사: "+"벚꽃"*50+"\n결말 미리 보기\n나: 선택 전에는 숨겨야 해.\n"+FIRST+SECOND)
        rows,branches = forks.parse(raw,WORDS)
        self.assertEqual(len(branches),2)
        self.assertEqual(rows.count(("F","봄 스X벅스 핫초코를 마셨다.")),1)
        self.assertTrue(all(len(t)<=86 for _,t in rows))
        for token in ("약속 시간","한 판","선택 전","스타벅스","[봄]"):
            self.assertNotIn(token," ".join(t for _,t in rows))
        invited,_ = forks.parse(raw,"게임 할까?")
        self.assertIn(("F","오X워치 한 판 할래?"),invited)
        self.assertNotIn("약속 시간",str(invited))


class LocalForkTests(unittest.TestCase):
    def test_playable_choice_pairs_and_no_side_effects(self):
        topics = ("고마워","요즘 좀 힘들어","농담이지?","내일 같이 산책할래?","무슨 색일까?")
        for name in persona.TYPES:
            friend = dict(name="송다은",persona=name,bond=4,events=["산책을 했다."])
            original = deepcopy(friend)
            labels = set()
            for words in topics:
                main,options = local.build(words,"market",friend,2,"")
                self.assertEqual(main[0][0],"F")
                self.assertTrue(280<=sum(rw.count(t) for _,t in main)<=420)
                self.assertEqual(len(options),2)
                self.assertEqual(len(set(c for c,_,_ in options)),2)
                self.assertNotEqual(options[0][1:],options[1][1:])
                labels.add(tuple(c for c,_,_ in options))
                for caption,ending,note in options:
                    self.assertTrue(0<len(caption)<=42 and 0<len(note)<=70)
                    self.assertTrue(140<=sum(rw.count(t) for _,t in ending)<=230)
                    self.assertTrue(all(a in ("P","N","F") and 0<len(t)<=83 for a,t in main+ending))
                self.assertEqual(local.build(words,"market",friend,2,""),(main,options))
            self.assertEqual(len(labels),len(topics))
            self.assertEqual(friend,original)

    def test_first_meeting_callbacks_and_location(self):
        for words,place,tail,keyword in (
                ("사진이 참 잘 나왔네","park","이게 진짜 정답 사진이야.","리본"),
                ("과자 통은?","school","파란 기린","단추"),
                ("신문에 넣을 거야?","school","이거까지 기사에 넣을 거야?","말풍선"),
                ("잠깐 맡아둘게요!","park","오늘 고마웠어. 요!","존댓말"),
                ("안녕","market","","빵 냄새"),("안녕","river","","강바람"),
                ("내일 만나자","station","","내일?")):
            with self.subTest(words=words,place=place):
                rows,_ = local.build(words,place,life.jiwoo(),1,tail)
                self.assertIn(keyword," ".join(t for _,t in rows))


if __name__=="__main__":
    unittest.main()
