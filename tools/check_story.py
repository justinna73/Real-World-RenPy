"""Offline regression checks for RINE, story context and first meetings."""
from pathlib import Path
import json
import sys
import unittest

game = Path(__file__).resolve().parents[1] / "game"
sys.path.insert(0, str(game / "python-packages"))
import rw
import rw_arrival as arrival
import rw_choices as choices
import rw_life as life

class Conversation(unittest.TestCase):
    def test_screenshot(self):
        words = "그냥 뭐... 심심했지"
        bad = "그럼 OX워치 한 판 할래? 시간은 게임에서 정하자 ㅋㅋ"
        p = life.jiwoo()
        p["messages"] = [(4,True,words), (4,False,bad)]
        p["events"] = ["4일: OX워치를 했다.", "4일: 시집을 빌렸다."]
        before = list(p["messages"])
        self.assertEqual(life.last_text(p),words)
        self.assertEqual(life.thread(p),before[:1])
        self.assertFalse(life.story_line_ok("친구: "+bad,words))
        self.assertFalse(life.story_line_ok("선택: 게임 한 판 할래?|좋아.",words))
        for phone in (True, False):
            text,note = life.conversation_reply(bad+"\n기억: 같이 게임을 하기로 했다.",p,words,phone,4)
            self.assertFalse(rw.mentions_game(text))
            self.assertFalse(note)
            self.assertGreater(rw.count(text),5)
        context = life.short_request(life.message(p,4,True,words),"한결",4,"집","",words,"",True,None)
        for phrase in ("오X워치","OX워치","시간은 게임에서"):
            self.assertNotIn(phrase,context)
        self.assertIn("시집",context)
        self.assertIn("서지우",context)
        self.assertEqual(p["messages"],before)
        self.assertTrue("OX워치" in p["events"][0])
        self.assertEqual(life.conversation_reply("나도 지금 심심해. "+bad,p,words,True,4),("나도 지금 심심해.",""))

    def test_player_asks(self):
        p = life.jiwoo()
        for variant in ("OX워치","오버 워치","O X 워치","오X워치","Overwatch"):
            self.assertEqual(rw.game_title(variant),"오X워치")
            words = "너 "+variant+" 언제부터 했어?"
            self.assertEqual(life.conversation_reply(variant+" 2부터 했어!",p,words,True,3),("오X워치 2부터 했어!",""))
            data=json.loads(life.short_request(p,"한결",3,"서울","",words,"",True,None).splitlines()[-1])
            self.assertIn("오X워치",data["친구"])
        for day in range(1,165):
            self.assertFalse(rw.mentions_game(life.greeting(p,day)))
        self.assertEqual(life.invite_text("내일 오X워치 한 판 할래?"),None)

    def test_first_meetings(self):
        for book,keyword in (("one","사진"),("two","요")):
            source = (game/("intro_"+book+".txt")).read_text(encoding="utf-8-sig")
            for place in life.DATES:
                friend = {"name":"김유나"}
                rows = arrival.first(source,place,life.DATES[place][0],"준"*10,friend)
                self.assertLessEqual(abs(sum(rw.count(x[2]) for x in rows)-rw.STORY_LENGTH),100)
                self.assertLessEqual(len(rows),80)
                self.assertTrue(all("{" not in x[2] and len(x[2])<=86 for x in rows))
                self.assertTrue(any("RINE" in x[2] for x in rows))
                pairs = choices.suggestions(place,rows,friend,4,first=True)
                self.assertIn(keyword,pairs[0][0])
                self.assertTrue(2<=len(pairs)<=4)
        self.assertEqual(len(arrival.options("선택: 잘 지냈어?|응, 너는?\n선택: 요즘 뭐 해?|사진 찍어.")),2)

if __name__ == "__main__":
    unittest.main()
