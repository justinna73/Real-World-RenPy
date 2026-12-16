"""Fixtures for the game's public model-response parsers. No network calls."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "game" / "python-packages"))
import rw
import rw_arrival
import rw_classroom as school
import rw_life


class Dialogue(unittest.TestCase):
    def test_reported_line_drives_actual_face(self):
        words = "그럼 우리 것만 고친다고 끝이 아니네. 겹치지 않는지 확인해야 하잖아."
        for raw, parse, actor in (
                ("친구: ", lambda s:rw.parse(s,"park"), "F"),
                ("학생0: ", lambda s:school.parse(s,[0]), "0"),
                ("서지우: ", lambda s:school.parse(s,[0], cast=[{"name":"서지우"}]), "0")):
            rows, total, _ = parse(raw + words + " 불평")
            self.assertEqual(rows[0][1:], (actor+":불평", words))
            self.assertEqual(total, rw.count(words))
            self.assertEqual(rw.acting.resolve(actor, words, "불평", 0), (rw.FACES["불평"], "불평"))

    def test_mood_variants(self):
        for tag in (*rw.FACES, "안도"):
            expected = "미소" if tag=="안도" else tag
            for body in (f"[{tag}] 그래?",f"그래? {tag}", f"그래? ({tag})",
                         f"그래? ［표정：{tag}］", f"그래?|{tag}", f"|{tag}|그래?",
                         f"{tag}: 그래?",f"그래? | 표정: {tag} |",f"그래? [{tag}][{tag}]",
                         f"그래? [ {tag} / {tag} ]"):
                with self.subTest(body=body):
                    self.assertEqual(rw.acting.split("F",body),("F:"+expected,"그래?"))
        self.assertEqual(rw.acting.split("F:선물","고마워. 미소"), ("F:선물","고마워."))
        self.assertEqual(rw.acting.split("P","어떡하지? [수줍, 미소]"),("P:수줍","어떡하지?"))
        self.assertEqual(rw.acting.split("N","활짝 | 주위를 둘러봤다."),("N:활짝","주위를 둘러봤다."))
        self.assertEqual(rw.acting.split("F","안심했어. 안도 활짝"),("F:활짝","안심했어."))

    def test_short_reply_and_choices(self):
        role, spoken = rw.acting.reply("친구: 정말 다행이야. 안도\n기억: 약속을 확인했다. [활짝]")
        self.assertEqual(role,"F:미소")
        self.assertEqual(rw_life.short_result(spoken), ("정말 다행이야.", "약속을 확인했다."))
        raw = "선택: 다가가기|한 번 더 같이 볼래?|그래, 고마워. |미소|그 애가 웃었다.|나도 좋아. [활짝]|다시 읽기로 했다."
        cap, tone, lines, fact = rw_arrival.endings(raw)[0]
        self.assertEqual(lines,(("F:미소","그래, 고마워."), ("N","그 애가 웃었다."), ("F:활짝","나도 좋아.")))
        self.assertEqual(fact,"다시 읽기로 했다.")

    def test_not_metadata(self):
        for body in ("활짝 웃어 봐.", "미소 지으면 예뻐.", "그 애가 활짝 웃었다.", "미소가 어색해?",
                     "그건 그냥 장난", "장난 아니야.", "불평 좀 하지 마.", "너의 미소", "저거 미소 지은 거야?",
                     "기본 자세를 다시 잡아.", "웃음 참는 거 봐.", "안도 한숨이 나왔다.", "도미노가 쓰러진다.",
                     "걱정 마. 잘될 거야.", "지우야, 반가워.", "교실 문을 활짝 열어 줘."):
            for actor in ("F","P","N","Mboy","Mboy2","Mboy3"):
                with self.subTest(body=body,actor=actor):
                    self.assertEqual(rw.acting.split(actor,body),(actor,body))

    def test_aliases_across_chunks_and_known_names(self):
        aliases={}
        options=dict(cast=[{"name":"서지우"}],hero="한결",aliases=aliases)
        rows, _, _=school.parse("친구 A: 민도윤, 미소 나도 그건 빼고 싶어.\n친구 B(민호): [장난] 진짜?",[0],**options)
        rows, total, note=school.parse("민호: 동감이야! 활짝\n나: 민호야, 도윤이는?\n"
                "묘사: 민도윤이 일어나자 지우가 웃었다.\n학생0: 한결아, 나도 볼래.\n"
                "기억: 발견|민호가 답했다. 미소",[0],rows,**options)
        self.assertEqual([r[1] for r in rows],["Mboy","Mboy2","Mboy2","P","N","0"])
        self.assertEqual(rows[0][2],"나도 그건 빼고 싶어.")
        self.assertIn("친구 B",rows[3][2])
        self.assertEqual(rows[4][2],"친구 A가 일어나자 지우가 웃었다.")
        self.assertEqual(note,"발견|친구 B가 답했다.")
        self.assertNotRegex(str(rows),"민호|도윤|미소|장난|활짝")
        self.assertEqual(total,sum(rw.count(r[2]) for r in rows))
        self.assertEqual(school.parse("민호: 지우야, 미노야. 둘 다 와 봐.",[0],hero="민호",
                         cast=[{"name":"김미노"}])[0][0][1:],("P","지우야, 미노야. 둘 다 와 봐."))

    def test_intro_does_not_relabel_normal_speech(self):
        rows, _, _=school.parse("친구 B: 미소 난 미노야. 잘 부탁해.\n묘사: 미노가 한결 편해졌다.\n"
                              "친구 A: 이번엔, 내가 나갈게.\n친구 B: 친구B 미소 빨리 와.",[])
        self.assertEqual([r[2] for r in rows],["잘 부탁해.", "친구 B가 한결 편해졌다.", "이번엔, 내가 나갈게.", "빨리 와."])

    def test_only_anonymous_silhouettes_in_class(self):
        raw="친구 A: [미노] [기쁨] 정답이야!\n나: 미노야, 도미노는?\n친구 B: 민호 미소 나도 몰라.\n묘사: 미노가 민호한테 물었다."
        rows, _, _ = school.parse(raw,[])
        self.assertEqual(rows[0][1:],("Mboy","정답이야!"))
        self.assertEqual(rows[2][1:],("Mboy2","나도 몰라."))
        self.assertIn("도미노",rows[1][2])
        self.assertNotRegex(str(rows).replace("도미노",""), "미노|민호")
        self.assertEqual(rows[3][2],"친구 A가 친구 B한테 물었다.")
        self.assertFalse(school.parse("민호: 안녕.\n친구 B: 나도.",[],allow_extras=False)[0])
        self.assertEqual(rw.acting.split("Mboy3","친구 C: [미소] 반가워. 안도"),("Mboy3","반가워."))


if __name__ == "__main__":
    unittest.main()
