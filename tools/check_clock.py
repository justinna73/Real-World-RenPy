"""Timing, rollover and save-compatibility tests for the shared night clock."""
from pathlib import Path
import sys
import unittest
from collections import Counter

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"game/python-packages"))
import rw_clock as clock
import rw_days as days


class PhoneTimeTests(unittest.TestCase):
    def test_midnight(self):
        for elapsed,expected in (
                (0,(4,"22:30")), (4.99,(4,"22:30")), (5,(4,"22:31")),
                (300,(4,"23:30")), (449.99,(4,"23:59")), (450,(5,"00:00")),
                (750,(5,"01:00")), (1050,(5,"02:00")), (1350,(5,"03:00")),
                (9999,(5,"03:00"))):
            self.assertEqual(clock.stamp(4,elapsed),expected)

    def test_rate_migration(self):
        self.assertEqual(clock.MAX_SECONDS,1350)
        for old in (0,1,120.2,899.99,900,1578.5,2700):
            migrated=clock.restore_seconds(old,10.)
            self.assertAlmostEqual(migrated,old/2)
            self.assertEqual(clock.minute(migrated),clock.START+int(old//10))
            self.assertEqual(clock.restore_seconds(migrated,clock.SECONDS_PER_MINUTE),migrated)
        self.assertEqual(clock.restore_seconds(5000.,10.),clock.MAX_SECONDS)
        self.assertEqual(clock.restore_seconds(-5.,10.),0.)

    def test_weekday_at_message_boundaries(self):
        for day, before, after in (
                (5,"3월 7일 토요일","3월 8일 일요일"),
                (29,"3월 31일 화요일","4월 1일 수요일"),
                (164,"8월 13일 목요일","8월 14일 금요일")):
            history=[(day,False,"안녕",clock.stamp(day,449.99)),
                     (day,True,"잘 자",clock.stamp(day,450))]
            lines,_,_=clock.page(history,0)
            self.assertEqual([(days.display_date(row[0]),row[3]) for row in lines],
                             [(before,"23:59"),(after,"00:00")])

    def test_elapsed_and_pause(self):
        counter=clock.NightTimer()
        elapsed=0
        for i in range(1201):
            elapsed=counter.tick(elapsed,100+i*.25)
        self.assertEqual(clock.stamp(1,elapsed),(1,"23:30"))
        counter.pause()
        self.assertEqual(counter.tick(elapsed,4999),300)
        self.assertEqual(counter.tick(elapsed,5000),301)
        self.assertEqual(counter.tick(elapsed,9000),300)
        restored=clock.NightTimer()
        self.assertEqual(restored.tick(elapsed,0),300)

    def test_stable_sleep_distribution(self):
        counts=Counter(clock.bedtime(8,"서지우",seed) for seed in range(12000))
        for bedtime,expected in ((1440,4000),(1500,4000),(1560,2000),(1620,2000)):
            self.assertLess(abs(counts[bedtime]-expected),250)
        for day in range(1,100):
            names=("서지우","박서진","정하나")
            values={name:clock.bedtime(day,name,919) for name in names}
            for name in reversed(names):
                self.assertEqual(values[name],clock.bedtime(day,name,919))
                self.assertLessEqual(values[name],clock.minute(clock.MAX_SECONDS))
                self.assertGreater(values[name],clock.minute(449.99))
                due=(values[name]-clock.START)*clock.SECONDS_PER_MINUTE
                self.assertFalse(clock.asleep(day,name,919,due-.01))
                self.assertTrue(clock.asleep(day,name,919,due))

    def test_groups_and_pages(self):
        self.assertEqual(clock.page([],0),([],False,False))
        old=(7,False,"첫 메시지")
        fresh=(7,True,"잘 자!",(7,"23:59"))
        past=(7,False,"내일 봐!",(8,"00:00"))
        lines,older,newer=clock.page([old,fresh,past],0)
        self.assertEqual(lines,[(7,False,"첫 메시지",""),(None,True,"잘 자!","23:59"),
                                (8,False,"내일 봐!","00:00")])
        self.assertFalse(older or newer)
        messages=[(1,False,str(i)) for i in range(127)]
        merged=[]
        for page in range(4):
            lines,older,newer=clock.page(messages,page)
            self.assertEqual((older,newer),(page<3,page>0))
            self.assertEqual(lines[0][0],1)
            merged=[s[2] for s in lines]+merged
        self.assertEqual(merged,[s[2] for s in messages])


if __name__=="__main__":
    unittest.main(verbosity=2)
