"""Run with Python 3, without a Ren'Py installation or player save."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'game/python-packages'))
import rw_life as life
import rw_progress as progress


class ProgressTests(unittest.TestCase):
    def test_second_challenge_today(self):
        before=[]
        self.assertEqual(progress.capacity(24),1)
        result=progress.finish('fitness',50,1,1,24,10000,before)
        study,fitness,money,done,grade,gain=result
        self.assertEqual((fitness,grade,gain),(25,'C',1))
        self.assertEqual(progress.remaining(done,fitness),1)
        self.assertFalse(progress.available('fitness',done,fitness))
        self.assertTrue(progress.available('study',done,fitness))
        self.assertTrue(progress.available('job',done,fitness))
        self.assertEqual(before,[])
        self.assertEqual(progress.finish('job',0,1,study,fitness,money,done)[2],13030)
        self.assertEqual(progress.remaining(['fitness'],24),0)
        self.assertEqual(progress.remaining([],25),2)

    def test_no_replays_even_on_zero(self):
        for first in life.ACTIVITIES:
            s,f,m,done,grade,gain=progress.finish(first,0,1,1,25,0,[])
            self.assertEqual(grade,'F')
            self.assertEqual(done,[first])
            self.assertRaises(ValueError,progress.finish,first,100,1,s,f,m,done)
            for other in life.ACTIVITIES:
                if other==first:
                    continue
                pair=progress.finish(other,0,1,s,f,m,done)[3]
                self.assertEqual(pair,[first,other])
                for choice in life.ACTIVITIES:
                    self.assertFalse(progress.available(choice,pair,25))
                    self.assertRaises(ValueError,progress.finish,choice,100,1,s,f,m,pair)
            self.assertEqual(progress.remaining([first],1),0)

    def test_study_bonus_applies_on_same_day(self):
        s,f,m,done,_,_=progress.finish('study',100,1,1,25,10000,[])
        self.assertEqual(s,7)
        self.assertEqual(progress.finish('job',100,1,s,f,m,done)[2],10000+24000+1680)
        self.assertEqual(progress.finish('job',0,1,1,1,49999,[])[2],53029)

    def test_actual_rewards_match_preview_and_caps(self):
        for kind in life.ACTIVITIES:
            for level in range(1,5):
                for score in (0,49,50,69,70,89,90,99,100):
                    grade,base=life.reward(kind,score,level)
                    for value in range(101):
                        quoted=progress.reward(kind,score,level,value,value)
                        s,f,m,done,g,net=progress.finish(kind,score,level,value,value,1234,[])
                        expected=(base*(100+value)//100 if kind=='job' else min(base,100-value))
                        self.assertEqual(quoted,(grade,expected))
                        self.assertEqual((g,net),quoted)
                        self.assertEqual(s,value+(net if kind=='study' else 0))
                        self.assertEqual(f,value+(net if kind=='fitness' else 0))
                        self.assertEqual(m,1234+(net if kind=='job' else 0))
                        self.assertEqual(done,[kind])


if __name__=='__main__':
    unittest.main()
