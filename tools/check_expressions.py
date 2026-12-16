"""Offline contract for AI expression tags in Ren'Py dialogue rows."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "game/python-packages"))
import rw
import rw_classroom as classroom
import rw_forks as forks


MOODS = ("기본", "미소", "기쁨", "놀람", "슬픔", "장난", "화남", "수줍", "웃음", "토라짐", "당황",
         "졸림", "활짝", "울상", "불평", "경악", "공포")


def fork_scene(tag):
    """The only friend in each section is tagged, including both endings."""
    return f"""친구: {tag}지금 네가 찍은 사진을 보니까 어제부터 무슨 말을 할지 혼자 고민하던 게 조금 우스워졌어.
묘사: 하얀 인화지 위에서 나란히 웃고 있는 두 사람 뒤로 아주 작은 종이비행기가 하나 보였다.
나: 아까 옆에서 종이비행기를 접던 애들 기억나지? 거기서 날아온 것 같은데 어떻게 이렇게 딱 찍혔지?
묘사: 사진을 뒤집어 보니 날짜를 적을 수 있는 조그만 빈칸이 있었다. 주머니에서 연필을 꺼내 건넸다.
나: 우리 사진 뒤에다 오늘 일을 한 줄씩 적어 볼까? 아니면 그냥 저 비행기만 하나 더 그려 줄까?
선택1: 한 줄씩 적어 보자.
친구: {tag}그러면 내가 먼저 시작할게. 네가 무슨 말을 쓸지 궁금해서 사실 나도 아까부터 한참 기다렸어.
묘사: 첫 줄에는 우리가 사진을 찍으려고 나란히 서 있을 때 누가 먼저 웃었는지 조그맣게 적혀 있었다.
나: 내가 먼저 웃은 건 인정하는데 그때 네가 짓고 있던 표정도 꼭 여기에 같이 적어 놓을 거야.
기억1: 사진 뒤에 한 줄씩 썼다.
선택2: 비행기를 그려 줄게.
친구: {tag}그럼 이번에는 반대쪽으로 날아가는 걸로 그려 줘. 두 대가 서로 마주 보면서 지나가는 게 좋겠어.
묘사: 종이비행기 한쪽 모서리를 조금 구부려 그렸더니 금방이라도 사진 밖으로 날아갈 것처럼 보였다.
나: 내 그림 솜씨로 이 정도면 제법 잘 그린 것 같아. 이번에는 네가 비행기 뒤에 구름을 그려 줄래?
기억2: 사진 뒤에 종이비행기를 그렸다."""


class ExpressionTests(unittest.TestCase):
    def test_situational_expressions_outside_school(self):
        resolve = rw.acting.resolve
        for scene in ("out", "home_visit", "RINE"):
            def face(turn, text="좋지. 한 번 더 해 볼래?", cue="미소", old=1):
                return resolve("F", text, cue, old, (5, scene, turn))[0]
            sample = [face(i) for i in range(100)]
            self.assertEqual(sample, [face(i) for i in range(100)])
            self.assertEqual(set(sample), {1, 2, 12})
            self.assertGreater(sum(f != 1 for f in sample), 65)
            self.assertEqual({face(i, "한 번 더 해 볼래? ㅋㅋ", old=5) for i in range(100)}, {5, 8, 12})
            self.assertEqual(face(1, "말 함부로 하지 마.", old=2), 6)
            self.assertEqual(face(2, "고마워!", "수줍"), 7)
            self.assertEqual(face(3, "진짜.", "불평"), 14)
            self.assertEqual(face(4, "오늘 어디 가?", "기본", 0), 0)
            self.assertEqual(face(5, "나도 보고 싶어."), 7)
            self.assertEqual(face(6, "나 그 영화 보고 싶어."), 1)
            self.assertEqual(face(7, "아, 잘못 보냈어!", "기쁨", 2), 10)
            self.assertEqual(face(8, "어제 기다리다 깜빡 잠들었어."), 11)
            self.assertEqual(face(9, "불 좀 켜 줘."), 16)
            self.assertEqual(face(10, "나 갑자기 울컥했어."), 13)

    def test_preview_hides_private_signals(self):
        previous = rw._preview
        try:
            for line in ("반응: 상처", "반응： 보통", "반응:", "[반응: 상처]", "반응"):
                rw._preview = line
                self.assertEqual(rw.preview_reply(), "")
            rw._preview = "친구: 그 말은 좀 심했어. 반응: 상처"
            self.assertEqual(rw.preview_reply(), "그 말은 좀 심했어.")
        finally:
            rw._preview = previous

    def test_outing_does_not_reintroduce_classmate_claim(self):
        p = dict(name="신봄", age=17, homeroom="2학년 4반", same_school=True)
        text = ("친구: [미소] 우리는 같은 반이잖아.\n나: 나는 1학년이야.\n"
                "친구: [기쁨] 다음 방송 때 신청곡 틀어 줄게!\n기억: 발견|신봄은 나와 같은 반이다.")
        rows, _, note = rw.parse(text, "park", speaker=p["name"], profile=p)
        self.assertEqual([line[2] for line in rows], ["나는 1학년이야.", "다음 방송 때 신청곡 틀어 줄게!"])
        self.assertFalse(note)

    def test_story_tags_are_metadata_only(self):
        raw = ("친구: [수줍] 고마워.\n나: [놀람] 같이 갈까?\n"
               "묘사: [장난] 지우가 윙크했다.\n기억: 관계|지우가 윙크했다.")
        rows,total,note = rw.parse(raw,"park")
        self.assertEqual(rows,[("park","F:수줍","고마워."),("park","P:놀람","같이 갈까?"),
                               ("park","N:장난","지우가 윙크했다.")])
        self.assertEqual(total,rw.count("고마워. 같이 갈까? 지우가 윙크했다."))
        self.assertEqual(note,"관계|지우가 윙크했다.")

    def test_all_friend_moods(self):
        self.assertEqual(tuple(rw.FACES), MOODS)
        for kit, size in enumerate((11,16)):
            self.assertEqual(set(rw.acting.LAYERS[kit]), set(range(size)))
        for mood in MOODS:
            with self.subTest(mood=mood):
                rows,total,_ = rw.parse(f"친구: [{mood}] 안녕!","park")
                self.assertEqual(rows,[("park","F:"+mood,"안녕!")])
                self.assertEqual(total,2)

    def test_listener_and_untagged_lines(self):
        act=rw.acting
        self.assertEqual(act.resolve("P","네가 정말 멋있어.","",0),(7,"수줍"))
        self.assertEqual(act.resolve("P","이 꽃이 예쁘네.","",0),(0,""))
        self.assertEqual(act.resolve("F","그만해!","",1),(6,"화남"))
        self.assertEqual(act.resolve("F","그만해!","미소",1),(6,"화남"))
        self.assertEqual(act.resolve("F","...","수줍",7),(7,""))
        cast=[{"name":"서지우"},{"name":"김민지"}]
        self.assertEqual(act.target("N",None,(0,1),cast,"지우가 활짝 웃었다.",""),0)
        self.assertIsNone(act.target("N",None,(0,1),cast,"활짝 웃었다.",""))
        self.assertEqual(act.reply("[Angry] 진짜?\n기억: 자료"),("F:화남","진짜?\n기억: 자료"))

    def test_unknown_and_no_tag(self):
        for tag in ("", "[알수없음] "):
            with self.subTest(tag=tag):
                rows,total,_ = rw.parse(f"친구: {tag}괜찮아.\n나: 그래.\n묘사: 바람이 분다.","hill")
                self.assertEqual(rows,[("hill","F","괜찮아."),("hill","P","그래."),("hill","N","바람이 분다.")])
                self.assertEqual(total,rw.count("괜찮아. 그래. 바람이 분다."))

    def test_classroom_preserves_student_slots_and_summary(self):
        raw = ("학생0: [기쁨] 드디어 다 풀었다!\n학생1: [화남] 아직 한 문제 더 남았잖아.\n"
               "학생0: [알수없음] 진짜네.\n학생1: 여기 봐.\n기억: 발견|뒷장에 문제가 더 있었다.")
        rows,total,note = classroom.parse(raw,[0,1])
        self.assertEqual(rows,[("classroom","0:기쁨","드디어 다 풀었다!"),
                               ("classroom","1:화남","아직 한 문제 더 남았잖아."),
                               ("classroom","0","진짜네."),("classroom","1","여기 봐.")])
        self.assertEqual(total,rw.count("드디어 다 풀었다! 아직 한 문제 더 남았잖아. 진짜네. 여기 봐."))
        self.assertEqual(note,"발견|뒷장에 문제가 더 있었다.")

    def test_fork_keeps_decisions_and_distinct_memories(self):
        words = "오늘 사진은 어땠어?"
        base,branches = forks.parse(fork_scene(""),words)
        self.assertEqual(base[0][0],"F")
        self.assertEqual([(c,m) for c,_,m in branches],
                         [("한 줄씩 적어 보자.","사진 뒤에 한 줄씩 썼다."),
                          ("비행기를 그려 줄게.","사진 뒤에 종이비행기를 그렸다.")])
        for tag,actor in (("[수줍] ","F:수줍"), ("[알수없음] ","F")):
            with self.subTest(tag=tag):
                def tagged(rows):
                    return [(actor if who=="F" else who,body) for who,body in rows]
                intro,choices = forks.parse(fork_scene(tag),words)
                self.assertEqual(intro,tagged(base))
                self.assertEqual(choices,[(c,tagged(rows),m) for c,rows,m in branches])


if __name__=="__main__":
    unittest.main()
