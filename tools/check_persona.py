"""Check character identity, stable voices and greetings without API calls."""
import json
from pathlib import Path
import random
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'game/python-packages'))
import rw
import rw_persona as personality
import rw_life as life


def trio(seed):
    rng=random.Random(seed)
    cast=[life.jiwoo()]
    for i in (1,2):
        cast.append(life.newcomer(rng,cast,i))
    return cast


class VoiceChecks(unittest.TestCase):
    def test_cast_variety(self):
        types,voices=set(),set()
        for seed in range(120):
            cast=trio(seed)
            for key in ('persona','speech','detail'):
                self.assertEqual(len({p[key] for p in cast}),3)
            for p in cast:
                types.add(p['persona'])
                voices.add(p['speech'])
                self.assertEqual(life.migrate(p),p)
                self.assertTrue(p['speech'] in personality.note(p))
                self.assertLessEqual(len(personality.note(p)),135)
        self.assertEqual(types,set(personality.TYPES))
        self.assertEqual(len(voices),9)
        self.assertTrue(any('부산' in s or '충청' in s for s in voices))

    def test_old_save_stability_and_new_profile(self):
        team=trio(27)
        old=dict(team[1])
        for field in ('persona','speech','detail'):
            del old[field]
        upgraded=life.migrate(old)
        self.assertNotIn('persona',old)
        self.assertEqual(life.migrate(upgraded),upgraded)
        self.assertEqual(life.migrate(json.loads(json.dumps(old))),upgraded)
        with tempfile.TemporaryDirectory() as root:
            rw.sync(root,team,'')
            for i,p in enumerate(team,1):
                profile=json.loads((Path(root)/'RealWorldCast'/('slot%d'%i)/'profile.json').read_text(encoding='utf-8'))
                for field in ('persona','speech','detail'):
                    self.assertEqual(profile[field],p[field])

    def test_generated_identity_cannot_replace_voice(self):
        a,b,p=trio(4)
        brief=life.profile_request([a,b],'수국공원',p)
        for field in ('speech','detail'):
            self.assertIn(p[field],brief)
        raw=dict(name='손유리',age=16,trait='등교할 때 친구에게 인사한다',bio='학교 근처에 산다',
                 hobby='음악 감상',persona='다른 성격',speech='다른 말투',detail='대체 말버릇')
        out=life.apply_profile(p,[a,b],json.dumps(raw))
        for field in ('persona','speech','detail'):
            self.assertEqual(out[field],p[field])
        for text in (life.short_request(out,'한결',2,'교실','','안녕','',True,None),
                     rw.prompt(out,'한결',2,'교실','','안녕','',rw.STORY_LENGTH,'')):
            self.assertIn(out['speech'],text)
            self.assertNotIn('대체 말버릇',text)
        for day in range(40):
            out=rw.remember(out,day,'도서관에서 어제 읽은 책 이야기'*20,1)
            self.assertIn(out['speech'],rw.memory(out))
            self.assertLessEqual(len(rw.memory(out)),1000)
        self.assertIn('수요일',life.greeting(a,2))
        stamped=life.message(a,2,False,'잘 자!','22:31')
        self.assertEqual(stamped['messages'][-1],(2,False,'잘 자!','22:31'))

    def test_replies_and_affection(self):
        different=set()
        for name in personality.TYPES:
            p=personality.assign(dict(name='김다온',persona=name,bond=2,favorite=1))
            cold,warm=dict(p,bond=0),dict(p,bond=5)
            self.assertNotEqual(life.offline(cold,'잘 자',True,7),life.offline(warm,'잘 자',True,7))
            self.assertEqual(len({personality.note(dict(p,bond=i)) for i in range(6)}),6)
            self.assertIn('게임 키링',life.favorite_line(warm))
            self.assertIn('어디서 만날까',life.offline(p,'내일 만나자',True,4))
            different.add(life.play_line(p,100))
            self.assertEqual(len({life.play_line(p,score) for score in (0,30,55,75,90)}),5)
            for score in range(101):
                text=life.play_line(p,score)
                self.assertNotEqual(text,life.play_line(warm,score))
                self.assertLessEqual(len(text),85)
            for words in ('고마워','안녕','게임','잘 자','힘들어','사랑해','집이야','수학 숙제'):
                self.assertTrue(life.offline(p,words,True,3))
            self.assertIn('도서관',personality.style(p,'우리 도서관 갈래?'))
            if name=='얀데레':
                self.assertIn('거절을 존중',personality.note(p))
        self.assertEqual(len(different),5)


if __name__=='__main__':
    unittest.main()
