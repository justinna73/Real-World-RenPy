"""Offline coverage of the voice budget, mixed strengths and balanced profiles."""
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'game/python-packages'))
from rw_voice import profile

titles=set()
longest=[0,0,0]
points=(0,1,4,5,12,19,20,49,50,100)
cash=(0,10000,49999,50000,75000,99999,100000,199999,200000,500000)
for args in product(points,points,cash):
    result=profile(*args)
    assert result==profile(*args)
    title,summary,prompt=result
    assert title and summary and '‘' in prompt and '’' in prompt
    titles.add(title)
    for i,text in enumerate(result):
        longest[i]=max(longest[i],len(text))
assert len(titles)==16
assert all(size<=limit for size,limit in zip(longest,(9,45,160))),longest
base=profile(1,1,10000)
for focus in ((5,1,10000),(1,5,10000),(1,1,50000),(1,1,200000),(5,5,10000),
              (5,1,50000),(1,5,50000),(5,5,50000),(20,20,100000),(50,50,200000)):
    assert profile(*focus)!=base
for a,b in ((5,50000),(20,100000),(50,200000)):
    assert profile(a-1,1,10000)!=profile(a,1,10000)
    assert profile(1,a-1,10000)!=profile(1,a,10000)
    assert profile(1,1,b-1)!=profile(1,1,b)
assert profile(20,1,100000)!=profile(20,5,100000)
assert profile(50,50,200000)!=profile(95,50,200000)
print("PASS 1000 stat combinations, 16 styles, maximum lengths",longest)
