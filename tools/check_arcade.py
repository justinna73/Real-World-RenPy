"""Run from the project root with Python 3. No engine or assets required."""
import math
import random
import sys
from unittest.mock import patch

sys.path.insert(0,"game/python-packages")
import rw_arcade as a
import rw_life as life


def pixel(rgb,x,y,w,h):
    assert len(bytes.fromhex(rgb)) == 3 and w>0 and h>0
    assert all(isinstance(v,int) for v in (x,y,w,h))


def runner_inputs(g,wins):
    commands=[]
    for i,kind in enumerate(g.obstacles[:wins]):
        t=g.crossing(i)
        if kind=='duck':
            commands.extend(((t-.24,'duck'),(t+.12,'duck_up')))
        elif kind=='jump':
            commands.extend(((t-.36,'jump'),(t-.27,'jump_up')))
        else:
            commands.extend(((t-.56,'jump'),(t-.25,'jump_up')))
    return commands


def test(seed,kind,wins,level,dt=.025):
    g=a.Round(kind,random.Random(seed),level)
    if kind=="study":
        assert set(g.operations)==set("×" if level==1 else "×+-÷")
        assert len(set((op,row[0],row[1]) for op,row in zip(g.operations,g.questions)))==10
    if kind=="fitness":
        assert len(g.obstacles)==10
        assert set(g.obstacles)=={'jump','triple','tall','duck'}
        assert bool(g.decoys)==(level>=2)
        commands=runner_inputs(g,wins)
        assert commands==sorted(commands)
        overtakes=0
        for i,speed in enumerate(g.speeds):
            if speed<g.speed:
                assert g.obstacles[i]=='duck' and g.obstacles[i-1]!='duck'
                ball_in=g.crossing(i)-258/speed
                box_in=g.crossing(i-1)-258/g.speed
                assert 0<=ball_in<box_in<g.crossing(i-1)<g.crossing(i)
                overtakes+=1
        assert overtakes==(0,0,2,3)[level-1]
    a.paint(pixel,kind)
    for _ in range(2200):
        if kind=="fitness":
            while commands and commands[0][0]<=g.t:
                g.choose(commands.pop(0)[1])
        elif not g.wait:
            i=g.index
            if kind=="job":
                c,r,p=g.target()
                if (abs(p-c)<=r)==(i<wins):
                    g.choose('flip')
            else:
                x,y,choices,ok=g.questions[i]
                expected={"×":x*y,"+":x+y,"-":x-y,"÷":x/y}[g.operations[i]]
                assert expected==choices[ok] and len(set(choices))==4 and min(choices)>0
                g.choose(ok if i<wins else (ok+1)%4)
        if seed==0 and dt==.025 and wins in (0,10):
            a.moving(pixel,g)
        value=g.advance(dt)
        if value is not None:
            assert len(g.results)==10 and value==g.score==10*wins,(seed,kind,level,wins,dt,g.results)
            expected=("F","F","F","F","F","C","C","B","B","A","S")[wins]
            assert life.reward(kind,value,level)[0]==expected
            return
    raise AssertionError((seed,kind,wins,g.t))


def test_runner_controls():
    runner=lambda: a.Round("fitness", random.Random(1),1)
    g=runner()
    g.choose("duck")
    g.advance(1.2)
    assert g.pose()==(0,True)
    g.choose("duck_up")
    assert g.pose()==(0,False)
    g.choose("jump")
    g.advance(.11)
    g.choose("jump_up")
    assert 16<=g.pose(g.motion_start+.36)[0]<29
    assert g.pose(g.motion_start+.8)==(0,False)
    for kind in ('tall','triple'):
        for tap in (True,False):
            g=runner()
            g.obstacles[0]=kind
            g.advance(g.crossing(0)-.56)
            g.choose('jump')
            g.advance(.10 if tap else .30)
            g.choose('jump_up')
            while not g.results:
                g.advance(.025)
            assert g.results==[not tap]
    g=runner()
    with patch.object(a.time,'monotonic',side_effect=[1.,1.05,1.1,23.,23.05]):
        g.tick()
        g.tick()
        before=g.t
        g.tick(paused=True)
        g.tick()
        assert before==g.t
        g.tick()
        assert abs(g.t-.1)<1e-6


def test_clock(kind,tier,limit):
    g=a.Round(kind,random.Random(11),tier)
    assert g.remaining==g.limit==limit
    with patch.object(a.time,"monotonic",side_effect=[999.,999.1,999.2,1100.,1100.1]):
        g.tick()
        assert g.remaining==limit
        g.tick()
        before=g.remaining
        g.tick(paused=True)
        g.tick()
        assert g.remaining==before
        g.tick()
        assert abs(g.remaining-(limit-.2))<1e-7
    # No clock drains during feedback. The next item has its full allowance.
    while kind=="job" and abs(g.target()[0]-g.target()[2])>g.target()[1]:
        g.advance(.025)
    before=g.remaining
    g.choose(g.questions[0][3] if kind=="study" else "flip")
    assert g.score==10
    g.advance(.5)
    assert g.wait and g.remaining==before
    g.advance(.2)
    assert not g.wait and g.remaining==limit and g.t==0
    assert g.advance(g.remaining-.1) is None
    assert g.advance(.1)==10 and g.timed_out and not g.remaining
    g.choose(0)
    assert len(g.results)==1 and g.score==10
    g=a.Round(kind,random.Random(1),tier)
    assert g.advance(limit)==0 and g.timed_out and not g.results
    g=a.Round(kind,random.Random(3),tier)
    g.advance(limit-.1)
    g.choose(0)
    assert g.wait and g.advance(.1) is None and not g.timed_out
    assert g.advance(.56) is None and g.remaining==limit
    g.choose("flip" if kind=="job" else -1)
    g.advance(.66)
    assert not g.wait and g.remaining==limit and len(g.results)==2
    # A last-moment tenth answer remains final even when feedback spans the deadline.
    for i in range(8):
        g.advance(limit-.01)
        g.choose("flip" if kind=="job" else g.questions[g.index][3])
        result=g.advance(.66)
    assert not g.timed_out and result==g.score and len(g.results)==10


def test_round_trip():
    g=a.Round("job",random.Random(14),4)
    assert g.target()[2]==2
    for position in (72,142,72,2):
        g.advance(g.limit/4)
        assert g.target()[2]==position
    assert g.timed_out and g.score==0


test_runner_controls()
test_round_trip()
for tier in (1,2,3,4):
    for seed in range(32):
        for mode in ("job","fitness","study"):
            for n in range(11):
                test(seed,mode,n,tier)
        for frame in (.016,.033,.05,.08):
            test(seed,"fitness",10,tier,frame)
    test_clock("study",tier,(10,6,5,3)[tier-1])
    test_clock("job",tier,(10,6,5,math.tau/4.1)[tier-1])
    assert not a.Round("fitness",random.Random(0),tier).limit
print("PASS 3 games, 4 tiers, 32 seeds, 11 outcomes, perfect S, runner physics, 5 frame rates, per-attempt clocks, pause and expiry")
