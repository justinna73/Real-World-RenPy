"""Offline English request, stream, safety and RINE regression tests."""
from pathlib import Path
import json
import random
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "game" / "python-packages"))

import rw
import rw_agents as agents
import rw_arrival
import rw_classroom as school
import rw_date_intent as intent
import rw_en_display
import rw_extra
import rw_forks
import rw_life as life
import rw_locale
import rw_plans as plans
import rw_presence
import rw_school_meet as campus
import rw_tension as tension
import rw_visit


class EnglishIntegration(unittest.TestCase):
    def setUp(self):
        self.addCleanup(rw_locale.set_english, rw_locale.english())
        rw_locale.set_english(True)
        self.p = life.jiwoo()
        self.hero = "Robin"
        self.other = life.newcomer(random.Random(13), [self.p], 1)

    def test_all_prompts_request_english_and_keep_their_length_limits(self):
        p, h = self.p, self.hero
        short = life.short_request(p, h, 2, "home", "", "How was your day?", "", True, None)
        new = life.profile_request([p], "park", self.other)
        small = school.request(2, h, [p], [], 3, "", "", "", 300, None)
        for text, cap in (
                (short, 1400), (small, 3200), (new, 1400),
                (life.short_request(p, h, 2, "living", "", "How are you?", "", False, None, visit=[]), 1400),
                (rw.prompt(p,h,2,"park","","","",1250,""), 8000),
                (rw.continuation(p,h,2,"park","","","", [("park","P","I'm in.")], []), 8000),
                (school.request(2,h,[p],[0],3,"","","",800,None), 8000),
                (rw_forks.request("Thanks!", "park", p, 2, "", h, "", ""), 8000)):
            with self.subTest(text=text[:20]), patch.object(rw,"_generate",return_value=(True,"OK")) as fake:
                self.assertIn("English",text)
                self.assertNotIn("한국어",text)
                self.assertNotIn("한글 음절",text)
                rw.request(text)
                self.assertEqual(fake.call_args.args[-1], cap)
                self.assertIn("English",fake.call_args.args[-2])
        self.assertIn("Jiwoo Seo", short)
        self.assertIn("Robin", short)
        self.assertIn("How was your day?", short)

    def test_stream_uses_wire_offsets(self):
        job = rw.Story()
        with patch.object(rw, "_story", job):
            job.emit("Friend: [기쁨] We did it!")
            self.assertIsNone(rw.story_chunk(job.id,0))
            job.emit("\nNarration: The")
            ok, first, end, done = rw.story_chunk(job.id, 0)
            self.assertTrue(ok and not done)
            self.assertEqual(first, "친구: [기쁨] We did it!")
            self.assertEqual(end, job.text.index("\n")+1)
            first_rows, count, _ = rw.parse(first, "park")
            self.assertEqual(count, 7)
            self.assertEqual(first_rows, [("park", "F:기쁨", "We did it!")])
            job.emit(" bus stopped.\n기억: 발견|We caught the last bus.")
            job.result = True, job.text
            ok, rest, pos, done = rw.story_chunk(job.id, end)
            self.assertTrue(ok and done)
            self.assertEqual(pos,len(job.text))
            rows, _, note = rw.parse(rest,"park",first_rows)
            self.assertEqual(rows[-1],("park","N","The bus stopped."))
            self.assertEqual(note,"발견|We caught the last bus.")

    def test_english_story_and_ending_contract(self):
        with self.assertRaises(ValueError):
            rw.parse("친구: [미소] 안녕!", "river")
        self.assertEqual(rw.filtered("Wait in line. Overwatch?"), "Wait in line. OX Watch?")
        self.assertEqual(rw.acting.split("F", "[shy] I like your smile."), ("F:수줍","I like your smile."))
        self.assertEqual(rw.acting.resolve("F", "I'm so tired.", "", 0)[0], 11)
        items = rw_arrival.endings("선택: 다가가기|Want to go first?|Really?|I moved over.|Thanks for waiting.|We took turns.", self.p, self.hero)
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0][0],"Want to go first?")

    def test_classroom_tracks_in_person_visitors(self):
        guest = dict(self.other, same_school=True, homeroom="2학년 4반", name="신봄", age=17)
        cast = [self.p, guest]
        scene = ("Narration: Bom Shin waves at my door.\nStudent 1: [활짝] Look what I found!\n"
                 "학생1: We're classmates.\n묘사: Class started.\n학생1: Who sits here?")
        rows, total, note = school.parse(scene, [1], cast=cast)
        self.assertEqual([x[1] for x in rows], ["N","1:활짝"])
        self.assertEqual(rw_presence.school(rows,0,[1],cast),([1],[1]))
        self.assertEqual(school._fit("Just a test.",4)[1],4)
        self.assertNotEqual(total, 0)

    def test_profile_does_not_change_identity(self):
        data=dict(name="Other",age=29,trait="Always early, even on Sundays.",bio="Helps her aunt look after a cat.")
        result=life.apply_profile(self.other,[self.p],json.dumps(data))
        for k in ("name","age","hobby","homeroom","persona"):
            self.assertEqual(result[k],self.other[k])
        self.assertEqual(result["bio"],data["bio"])
        with self.assertRaises(ValueError):
            life.apply_profile(self.other,[self.p],json.dumps(dict(data,bio="잘못된 언어")))

    def test_phone_safety_and_verdict(self):
        def reply(raw):
            role, spoken = rw.acting.reply(tension.clean_signal(raw))
            return life.conversation_reply(spoken,self.p,"Hi there",True,2,self.hero)
        raw="[미소] I found it!\n기억: Jiwoo found her key.\n반응: 보통"
        self.assertEqual(reply(raw),("I found it!","Jiwoo found her key."))
        self.assertEqual(reply("Friend: [smile] I found it!\nMemory: Jiwoo found her key.\nReaction: normal"),
                         ("I found it!","Jiwoo found her key."))
        for raw in ("[미소] 안녕!","I'm standing next to you.", "I'm from Jecheon.", "My affection score is 5."):
            text,note=reply(raw)
            self.assertNotEqual(text,raw)
            self.assertNotRegex(text,r"[가-힣]")
            self.assertFalse(note)
        self.assertTrue(tension.hurt("Shut up!"))
        self.assertFalse(tension.hurt("She told me to shut up."))
        self.assertTrue(tension.hurt("Who cares?", "That hurt.\nReaction: hurt"))
        self.assertEqual(tension.clean_signal("That hurt.\nReaction: hurt"),"That hurt.")
        self.assertEqual(agents.CharacterAgent(self.p,self.hero).repair("Who are you?"),"It's me, Jiwoo Seo.")

    def test_all_player_destinations_and_timing(self):
        for slug in life.PLACES_IN_TEXT:
            name = rw_locale.place(slug)
            words = "Come to my place?" if slug=="living" else f"Let's meet at {name} tomorrow at 4:30 PM."
            self.assertEqual(life.invite_text(words), slug, words)
        self.assertEqual(life.invite_text("How about the park after school?"),"park")
        self.assertEqual(life.invite_text("At the pool", "Where shall we meet?"), "pool")
        self.assertEqual(plans.ask_time("How about 4:30 pm?", False),"오후 4시 반")
        self.assertEqual(plans.ask_time("Let's go at 7pm.",False),"오후 7시")
        self.assertIsNone(plans.ask_time("Let's go at 11am.", False))
        self.assertEqual(plans.plan_day(2,False,"Tomorrow at the park?",""),3)
        self.assertEqual(plans.plan_day(2,False,"At the park","Where tomorrow?"),3)
        self.assertEqual(plans.plan_day(2,False,"Today!","Where tomorrow?"),2)
        self.assertIsNone(life.invite_text("I went to the park yesterday."))
        self.assertIsNone(life.invite_text("Let's not go to the park."))
        self.assertTrue(life.cancel_invite("Sorry, I can't make it."))
        self.assertFalse(life.cancel_invite("Don't cancel our date!"))

    def test_school_greeting_and_activity(self):
        self.assertEqual(campus.target(self.p,"See you at school!",1,True),2)
        self.assertIsNone(campus.target(self.p,"Meet me at school after class",1,True))
        self.assertEqual(intent.infer("Want to study math together at the library?"),"수학 공부")
        self.assertEqual(intent.infer("Let's go for a walk tomorrow"),"산책")
        self.assertEqual(intent.infer("Want to see a movie?"),"영화 관람")
        self.assertEqual(intent.infer("I saw a movie yesterday."),"")
        self.assertEqual(plans.invitation(self.p,"Let's study math at school tomorrow morning.",1,True,"","school"),
                         (None,"",True))
        self.assertEqual(rw_visit.requested("Please play piano music!",0,2),("music","피아노"))
        self.assertEqual(rw_visit.requested("Can you wear your hoodie?",0,2),("clothes",3))
        self.assertEqual(life.invitation(dict(self.p,dating=True),"Come over?","living",1,True,0,None),"now")

    def test_prepared_school_and_rine_turns(self):
        def check(text):
            out = rw_en_display.render(text, [self.p])
            self.assertNotRegex(out, "[가-힣]", text)
        for kind in ("cold", "silence"):
            p = dict(self.p, tension=6, tension_kind=kind)
            for day in (2, 3):
                rows, options = tension.encounter(p,day)
                for key, option in options:
                    check(option)
                    rows += tension.resolve(p,day,key)[1]
                for _, _, line in rows:
                    check(line)
            for level in range(1, 7):
                check(tension.apology_answer(dict(p,tension=level),"I'm sorry."))
                check(tension.hurt_reply(p,level))
        labels = {**rw.PLACES, **rw_extra.PLACES, "living":"우리 집"}
        for spot in life.PLACES_IN_TEXT:
            check(plans.pin_text(True,"",labels[spot]))
        for activity in intent._STUDY:
            check("내일 " + plans.proposed_activity(activity))

    def test_toggle_restores_korean_without_replacing_stored_names(self):
        rw_locale.set_english(False)
        self.assertEqual(rw.count("한글English"),2)
        self.assertEqual(rw.game_title("Overwatch"),"오X워치")
        self.assertEqual(self.p["name"], "서지우")
        self.assertEqual(life.invite_text("내일 서울숲역에서 보자!"), "station")
        self.assertIn("한국어",rw.prompt(self.p,self.hero,1,"school","","","",500,""))


if __name__ == "__main__":
    unittest.main()
