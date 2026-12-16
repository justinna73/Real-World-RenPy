"""Rebuild Real World's two original stereo cues with Python 3 and NumPy."""
from pathlib import Path
import wave

import numpy as np


RATE = 48000
TAU = 2*np.pi
OUTPUT = Path(__file__).resolve().parents[1]/"game"/"audio"


def tone(note):
    return 440*2**((note-69)/12)


def place(stereo, mono, pan):
    angle=(pan+1)*np.pi/4
    stereo[:,0]+=np.cos(angle)*mono
    stereo[:,1]+=np.sin(angle)*mono


def bell(stereo,t,at,note,gain,pan,decay,metal=False):
    """Decoupled, slightly split vibration modes with a damped strike."""
    u=np.maximum(0,t-at)
    modes=((.5,.31,.68), (1.,1.,1.), (1.003,.17,.81), (2.007,.25,.64),
           (2.717,.095,.27), (3.992,.07,.32), (5.42,.022,.12)) if metal else (
           (1.,1.,1.), (1.002,.14,.83), (2.,.23,.62), (3.002,.06,.35), (4.,.045,.42))
    y=np.zeros_like(t)
    for i,(ratio,weight,ring) in enumerate(modes):
        phase=TAU*tone(note)*ratio*(u+.000035*(1-np.exp(-u/.012)))
        y+=weight*np.exp(-u/(ring*decay))*np.sin(phase+1.37*i)
    attack=.0018 if metal else .007
    place(stereo,gain*y*(1-np.exp(-u/attack))**2,pan)


def air(stereo,t,rng):
    """Wind moving from left to right as the high notes arrive."""
    sweep=np.clip(t/.83,0,1)
    shape=np.sin(sweep*np.pi)**2
    for side in range(2):
        # Moving bands of noise from the difference of two leaky integrators.
        noise=rng.standard_normal(t.size)
        low=high=0.
        y=np.empty_like(t)
        for i,sample in enumerate(noise):
            low+=(.008+.125*sweep[i])*(sample-low)
            high+=(.035+.26*sweep[i])*(sample-high)
            y[i]=high-low
        stereo[:,side]+=.9*y*shape*(1+(.5-sweep)*(1-2*side))
    for i in range(4):
        phase=TAU*tone(62+i*7)*(.55*t+.9*t*t)
        place(stereo,.055*np.sin(phase)*shape,(-1)**i*.56)


def shop():
    t=np.arange(round(RATE*1.62))/RATE
    stereo=np.zeros((len(t),2))
    # Two different brass bells mounted over a moving door.
    bell(stereo,t,.014,86,.88,-.21,.36,True)
    bell(stereo,t,.231,81,1.,.18,.43,True)
    bell(stereo,t,.268,93,.079,-.28,.19,True)
    return stereo


def discover():
    t=np.arange(round(RATE*2.18))/RATE
    stereo=np.zeros((len(t),2))
    rng=np.random.default_rng(337)
    air(stereo,t,rng)
    # A sustained D major ninth under a climbing cascade of glass harmonics.
    for i,note in enumerate((62,69,73,78,85)):
        u=np.maximum(0,t-.1-.018*i)
        env=.32*(1-np.exp(-u/.2))**2*np.exp(-np.maximum(0,u-.61)/.39)
        chord=np.sin(TAU*tone(note)*u)+.42*np.sin(TAU*tone(note+.07)*u)
        place(stereo,chord*env,(i-2)*.22)
    for i,note in enumerate((69,74,78,81,85,88,90)):
        bell(stereo,t,.134+i*.084,note,.59 if i<6 else .79,
             (i-3)*.175,.37 if i<6 else .48)
    for i,note in enumerate((97,90,100,93,102,97,105)):
        bell(stereo,t,.68+i*.071,note,.13,(-1)**i*.78,.17)
    return stereo


def write(name,stereo):
    # Cross-channel early reflections and an exponential stereo tail.
    dry=stereo.copy()
    for i in range(1,19):
        n=round(RATE*(.017*i+.0021*i**1.6))
        echo=dry[:-n,::-1] if i%2 else dry[:-n]
        stereo[n:]+=.14*np.exp(-i*.17)*echo
    n=round(.14*RATE)
    stereo[-n:]*=np.cos(np.linspace(0,np.pi/2,n))[:,None]**2
    # Choose gain after soft-limiting, so even the first strike has headroom.
    lo,hi=0.,4.
    for _ in range(24):
        gain=(lo+hi)/2
        y=.84*np.tanh(gain*stereo)
        if np.mean(y*y)<10**(-17/10):
            lo=gain
        else:
            hi=gain
    pcm=np.rint(y*32767).astype("<i2")
    assert not np.any(pcm[[0,-1]]) and np.abs(pcm).max()<=.85*32767
    assert abs(10*np.log10(np.mean(y*y))+17)<.01
    with wave.open(str(OUTPUT/name),"wb") as out:
        out.setparams((2,2,RATE,len(pcm),"NONE","not compressed"))
        out.writeframes(pcm.tobytes())


if __name__=="__main__":
    write("shop.wav",shop())
    write("discover.wav",discover())
