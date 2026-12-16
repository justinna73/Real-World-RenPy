"""Exercise the 오X워치 clock, duel, independent lanes and saved profile."""
from pathlib import Path
import pickle
import random
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "game/python-packages"))
import rw_ox as ox
import rw_life as life
import rw_clock as clock


class NightShift(unittest.TestCase):
    def match(self, level=1, role="지원", seed=274, skill=40):
        p = dict(life.jiwoo(), ox_skill=skill, ox_potential=100)
        return ox.Round(level, random.Random(seed), p, role)

    def test_partner_selection(self):
        for count in range(4):
            friends = [dict(name=str(i)) for i in range(count)]
            for mask in range(1 << count):
                with self.subTest(count=count, asleep_mask=mask):
                    sleeping = {i for i in range(count) if mask & (1 << i)}
                    asleep = sleeping.__contains__
                    eligible = tuple(i for i in range(count) if i not in sleeping)
                    rng = random.Random(3615)
                    initial = rng.getstate()
                    self.assertEqual(ox.available_partners(friends,asleep), eligible)
                    for slot in range(-1,4):
                        self.assertEqual(ox.pick_partner(slot,friends,asleep,rng),
                                         slot if slot in eligible else None)
                    for invalid in (True,None,"0"):
                        self.assertIsNone(ox.pick_partner(invalid,friends,asleep,rng))
                    self.assertEqual(rng.getstate(),initial)
                    picks = {ox.pick_partner("random",friends,asleep,rng) for _ in range(64)}
                    self.assertEqual(picks,set(eligible) or {None})
                    if len(eligible)<2:
                        self.assertEqual(rng.getstate(),initial)

    def test_night_session_across_bedtime(self):
        friends=[life.jiwoo()]
        name=friends[0]["name"]
        day=5
        for bedtime in (1440,1500,1560,1620):
            seed=next(i for i in range(1000) if clock.bedtime(day,name,i)==bedtime)
            due=(bedtime-clock.START)*clock.SECONDS_PER_MINUTE
            timer=clock.NightTimer()
            elapsed=timer.tick(due-10,0.)
            asleep=lambda i: clock.asleep(day,friends[i]["name"],seed,elapsed)
            rng=random.Random(seed)
            self.assertEqual(ox.pick_partner(0,friends,asleep,rng),0)
            game=self.match()
            for tick in range(1,161):
                # Lobby for five seconds, a full match, then results.
                elapsed=timer.tick(elapsed,tick*.25)
                if tick>20 and game.t<game.limit:
                    game.advance(.25)
                self.assertEqual(asleep(0),tick>=40)
            self.assertEqual(ox.train(friends[0],game)["ox_games"],1)
            self.assertIsNone(ox.pick_partner("random",friends,asleep,rng))
            self.assertIsNone(ox.pick_partner(0,friends,asleep,rng))
            self.assertEqual(elapsed,min(due+30,clock.MAX_SECONDS))
            self.assertEqual(clock.stamp(day,elapsed)[0],day+1)

    def test_schedule_and_hits(self):
        for level in (1,2,3):
            for role in ox.ROLES:
                for seed in range(100):
                    game = self.match(level,role,seed)
                    self.assertEqual(len(game.deck),20)
                    self.assertEqual(sum(r[4] for r in game.deck),4 if role=="지원" else 0)
                    self.assertIsNone(game.press(0))
                    starts = {}
                    ends = {}
                    for i,(cell,start,end,kind,aided) in enumerate(game.deck):
                        self.assertIn(cell,range(9))
                        self.assertGreaterEqual(start,ends.get(cell,0))
                        ends[cell] = end
                        self.assertLess(end,game.limit)
                        starts[start] = starts.get(start,0)+1
                        self.assertIsNone(game.advance(start+.08-game.t))
                        self.assertTrue(game.press(cell))
                        self.assertNotIn(cell,game.active())
                    self.assertEqual(max(starts.values()),level)
                    self.assertEqual(game.score,100)
                    self.assertEqual(game.best,20)
                    self.assertEqual(game.advance(game.limit),100)
                    self.assertIsNone(game.press(2))

    def test_timeout_and_pause(self):
        game=self.match()
        with patch("rw_ox.time.monotonic",side_effect=[0.,.1,1.,11.,11.1,25.]):
            game.tick()
            game.tick()
            game.tick(paused=True)
            game.tick()
            game.tick()
            game.tick()
            self.assertAlmostEqual(game.t,-2.2)
        game.advance(2.3)
        first=game.deck[0][0]
        self.assertFalse(game.press((first+1)%9))
        self.assertIsNone(game.press(first))
        game.advance(.23)
        self.assertTrue(game.press(first))
        game.advance(3.)
        self.assertEqual(game.chain,0)
        self.assertEqual(game.advance(99),5)
        self.assertEqual(len(game.results),20)
        self.assertEqual(self.match().advance(99),0)

    def test_team_score_and_reload(self):
        for level in (1,2,3):
            attack=self.match(level,"돌격")
            attack.advance(5)
            saved=pickle.loads(pickle.dumps(attack))
            attack.advance(99)
            while saved.t<saved.limit:
                saved.advance(.043)
            self.assertEqual(attack.team_points,saved.team_points)
            self.assertEqual(attack.enemy_points,saved.enemy_points)
            self.assertEqual(saved.team_points,saved.partner_points+saved.score)
            self.assertEqual(saved.beat,20)
            assist=self.match(level,"지원")
            assist.advance(99)
            self.assertEqual(assist.enemy_points,attack.enemy_points)
            self.assertLessEqual(assist.partner_points,attack.partner_points)
            veteran=self.match(level,"돌격",skill=100)
            veteran.advance(99)
            self.assertGreaterEqual(veteran.partner_points,attack.partner_points)
            for delta,outcome in [(0,"무승부"),(4,"패배"),(-4,"승리")]:
                saved.enemy_points=saved.team_points+delta
                self.assertEqual(saved.outcome,outcome)

    def test_profiles(self):
        p=life.jiwoo()
        q=ox.ensure(p)
        self.assertNotIn("ox_skill",p)
        self.assertEqual(q,ox.ensure(q))
        self.assertTrue(20<=q["ox_skill"]<=60)
        self.assertTrue(75<=q["ox_potential"]<=100)
        game=self.match()
        self.assertEqual(ox.train(q,game),q)
        game.advance(2.6)
        game.press(game.deck[0][0])
        game.advance(99)
        upgraded=ox.train(q,game)
        self.assertEqual(upgraded["ox_games"],1)
        self.assertGreater(upgraded["ox_skill"],q["ox_skill"])
        capped=ox.train(dict(q,ox_skill=q["ox_potential"]),game)
        self.assertEqual(capped["ox_skill"],q["ox_potential"])
        idle=self.match()
        idle.advance(99)
        self.assertEqual(ox.train(q,idle)["ox_skill"],q["ox_skill"])

    def test_pixel_bounds(self):
        def rect(rgb,x,y,w,h):
            if not (0<=x<x+w<=320 and 0<=y<y+h<=180 and len(rgb)==6):
                self.fail((rgb,x,y,w,h))
        ox.sky(rect)
        for level in (1,2,3):
            game=self.match(level)
            while game.t<game.limit:
                game.advance(.08)
                ox.animate(rect,game)
                game.reaction()
                for cell in game.active():
                    if cell%2:
                        game.press(cell)


if __name__=="__main__":
    unittest.main()
