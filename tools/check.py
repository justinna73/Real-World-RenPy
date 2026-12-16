"""Run from root. Exercises context limits, sprite layers and Korean output offline."""
import random
import sys
import tempfile
from pathlib import Path
sys.path.insert(0,"game/python-packages")
import rw
import rw_extra
import rw_life

rw.PLACES.update(rw_extra.PLACES)

assert Path("game/gui/rw/rose.svg").is_file()
for seed in range(100):
    rng=random.Random(seed)
    cast=[]
    for i in range(3):
        cast.append(rw.generate(rng,cast,i,seed%2))
    for field in ['name','back','front','color','tint']:
        assert len({p[field] for p in cast})==3
    for p in cast:
        parts=["front{front}".format(**p),"back{back}".format(**p),"glasses",
               "uniform","dress","hoodie","swim"]+["face%d"%n for n in range(17)]
        for part in parts:
            assert Path("game/gui/cast/"+part+".svg").exists()
rows=rw.opening(Path('game/first_day.txt').read_text(encoding='utf-8'),[rw_life.jiwoo()],"Jin")
assert {r[1].split(':')[0] for r in rows if r[1][0].isdigit()}=={'0'}
assert any('서지우' in r[2] for r in rows)
assert rw.STORY_LENGTH==2500
assert abs(sum(rw.count(x[2]) for x in rows)-rw.STORY_LENGTH)<=100
assert len(rows)<=90
assert all(len(x[2])<=(240 if x[1]=='D' else 104) for x in rows)
assert all(rw.hair_base(p).startswith('#') for p in cast)
assert {rw.expression(body,role.partition(':')[2]) for _,role,body,_,_ in rows if role[0].isdigit()}==set(range(7))
assert {r[3] for r in rows}=={'일상','활기','피아노','개그','공포','긴장'}
assert {r[4] for r in rows if r[4]}=={'종','발견','당황','놀람','열기','초인종'}
assert rw.parse("친구: 안녕\n독백: 예전 일이 떠올랐다.\n묘사: 걷는다.",'river')[0][1][1]=='D'
assert not rw.set_key('')
assert rw.set_key('sk-'+'x'*20+'\x00') and rw.connected()
assert not rw.set_key('wrong') and rw.connected()
rw.disconnect()
assert not rw.connected()
for place in rw.PLACES:
    pair=[]
    for time in ('morning','night'):
        path=Path(f'game/images/bg/{place}_{time}.jpg')
        assert path.stat().st_size>50000, path
        pair.append(path.read_bytes())
    assert pair[0]!=pair[1], place
story=rw.advance("",1,"시작","전체","서울 자취")
for n in range(1,401):
    cast[0]=rw.remember(cast[0],n,"내일 공원에서 만나기로 함"*5,1)
    story=rw.advance(story,n,rng.choice(list(rw.KEYS)[1:]),"전체","지도에 추가할 곳"*8)
    assert len(rw.memory(cast[0]))<=1000 and len(story)<=2000
    assert "서울 자취" in story and len(rw.relevant(story,"이름"))<=550
with tempfile.TemporaryDirectory() as base:
    rw.sync(base,[],"")
    rw.sync(base,cast,story)
    rw.sync(base,cast,story)
    assert len(list((Path(base)/'RealWorldCast').iterdir()))==3
    assert (Path(base)/'Story/timeline.txt').read_text(encoding='utf-8')==story
    rw.sync(base,[],"서울 자취")
    assert not list((Path(base)/'RealWorldCast').glob('*/profile.json'))
    assert not list((Path(base)/'RealWorldCast').glob('*/memory.json'))
    assert (Path(base)/'Story/timeline.txt').read_text(encoding='utf-8')=="서울 자취"
a="\n".join("친구: "+chr(0xac00+i)+"말"*49 for i in range(25))
b="\n".join("친구: "+chr(0xb000+i)+"말"*49 for i in range(60))
first,n,_=rw.parse(a,'hill')
assert n==rw.STORY_LENGTH//2
try:
    rw.parse(a,'hill',first)
    raise AssertionError()
except ValueError:
    pass
second,n,note=rw.parse(b+'\n기억: 약속|다시 만나기','hill',first)
assert n==rw.STORY_LENGTH and len(second)==50 and note=="약속|다시 만나기"
assert rw.count('가!나 ? A.1')==2
assert rw.clean('{b}[bad]')=='bbad'
print(f'PASS 100 casts, {len(rw.PLACES)*2} images, 400 days, empty roster, {rw.STORY_LENGTH} Hangul, duplicate rejection, memory bounds')
