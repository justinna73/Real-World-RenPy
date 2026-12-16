"""Small deterministic games. World coordinates are six screen pixels per unit."""
import math
import time

FLIP_SPEEDS = (2.35, 3., 3.6, 4.1)
# One complete left -> right -> left pass in the hardest kitchen.
TIME_LIMITS = {"study": (10,6,5,3), "job": (10,6,5,math.tau/FLIP_SPEEDS[3]), "fitness": (0,0,0,0)}
LONG_PRESS = .19
TRIPLE = (-.255, 0., .255)


def clock_hint(kind,level):
    if kind=="fitness":
        return "장애물 10개"
    if kind=="job" and level==4:
        return "한 면마다 한 번 왕복"
    return ("문제당 " if kind=="study" else "한 면마다 ") + str(TIME_LIMITS[kind][level-1])+"초"


def course(level,speed,rng):
    """Plan arrivals, then derive spawn times from distance and approach speed.

    A paired ball enters first but crosses the runner *after* the vault. An
    entire row of three boxes is one scored obstacle. Ghosts never add points.
    """
    blocks = {
        1: [('jump',),('duck',),('jump',),('duck',),('jump',),('duck',),('jump',),('duck',),('tall',),('triple',)],
        2: [('jump',),('duck',),('tall',),('triple',),('duck',)]*2,
        3: [('jump','duck'),('tall','duck'),('jump',),('triple',),('duck',),('triple',),('tall',),('duck',)],
        4: [('jump','duck'),('triple','duck'),('tall','duck'),('triple',),('duck',),('tall',),('triple',)],
    }[level]
    if level==1:
        # Introduce a low vault and an ordinary ball before any combinations.
        middle=blocks[2:8]
        rng.shuffle(middle)
        blocks[2:8]=middle
    else:
        rng.shuffle(blocks)
        if len(blocks[0])==2:
            blocks.reverse()
            first=next(i for i,b in enumerate(blocks) if len(b)==1)
            blocks[first],blocks[0]=blocks[0],blocks[first]
    obstacles, arrivals, speeds = [],[],[]
    t=2. if level==1 else 320./speed
    for block in blocks:
        for j,kind in enumerate(block):
            if obstacles:
                # Enough time to land from a long jump and then crouch.
                gap=(1.58,1.35,1.17,1.04)[level-1]
                if j:
                    gap=1.01 if level==3 else .91
                elif obstacles[-1] in ('tall','triple') and kind in ('tall','triple'):
                    # Two held jumps need a whole landing and another takeoff.
                    gap=max(gap,1.32)
                elif obstacles[-1] in ('tall','triple') or kind=='triple':
                    gap+=.13
                t+=gap+rng.randint(-3,6)*.01
            obstacles.append(kind)
            arrivals.append(t)
            speeds.append(speed*(.45 if level==3 else .41) if j else speed)
    decoys = [arrivals[i]-.42 for i in {1:(),2:(4,),3:(3,8),4:(2,5,8)}[level]]
    return obstacles,arrivals,speeds,decoys


def draw_problems(level, rng):
    """A shuffled mix without duplicate questions or fractional quotients."""
    operations = list('×'*10 if level==1 else '+-×÷+-×÷×÷')
    rng.shuffle(operations)
    decks = {}
    lo,hi = ((2,9),(3,12),(9,19),(13,28))[level-1]
    for op in sorted(set(operations)):
        if op in '+-':
            # Draw distinct left operands without shuffling thousands of
            # number pairs through Ren'Py's save-aware random stream.
            start,stop = {2:(16,65),3:(65,226),4:(235,620)}[level]
            left = list(range(start,stop))
            rng.shuffle(left)
            deck = [(a,rng.randint(11,a-2)) for a in left[:operations.count(op)]]
        else:
            deck = [(a,b) for a in range(lo,hi+1) for b in range(a,hi+1)]
        rng.shuffle(deck)
        decks[op] = deck
    for op in operations:
        a,b = decks[op].pop()
        if op!='-' and rng.randrange(2):
            a,b = b,a
        if op=='÷':
            a,n = a*b,a
        elif op=='×':
            n = a*b
        elif op=='+':
            n = a+b
        else:
            n = a-b
        offsets = [1,2,3,5,10] if op in '+-÷' else [1,2,a,b]
        decoys = sorted({n+d*sign for d in offsets for sign in (-1,1)
                         if n+d*sign >= 2 and (level>1 or n+d*sign <= 81)})
        rng.shuffle(decoys)
        choices = decoys[:3] + [n]
        rng.shuffle(choices)
        yield op, (a,b,choices,choices.index(n))


class Round:
    def __init__(self, kind, rng, level=1):
        if level not in (1,2,3,4) or kind not in TIME_LIMITS:
            raise ValueError(level)
        self.kind = kind
        self.level = level
        self.limit = TIME_LIMITS[kind][level-1]
        self.remaining = float(self.limit)
        self.timed_out = False
        self.speed = (148,177,205,248)[level-1]
        self.t = self.wait = self.motion_start = 0.
        self.stamp = None
        self.motion = ''
        self.results = []
        self.questions = []
        self.operations = []
        self.targets = []
        self.obstacles = []
        if kind == 'study':
            for op,question in draw_problems(level,rng):
                self.operations.append(op)
                self.questions.append(question)
        elif kind == 'job':
            self.targets = [rng.randint(28, 116) for _ in range(10)]
        elif kind == 'fitness':
            self.obstacles,self.arrivals,self.speeds,self.decoys = course(level,self.speed,rng)
            self.duck_held=False
            self.jump_held=False
            self.jump_length=0.
            self.piece=0
            self.cleared=True
        else:
            raise ValueError(kind)

    @property
    def score(self):
        return 10 * sum(self.results)

    @property
    def index(self):
        return min(9,len(self.results))

    def stats(self):
        return min(10, len(self.results) + 1 - int(bool(self.wait))), self.score

    def target(self):
        # Keep the target fixed for the success animation.
        i = len(self.results) - int(bool(self.wait))
        r = (22-i//2,19-i,13-i//2,10-i//3)[self.level-1]
        speed = FLIP_SPEEDS[self.level-1]
        return self.targets[min(i,9)], r, round(72 - 70*math.cos(self.t*speed))

    def crossing(self,index):
        return self.arrivals[index]

    def pose(self,at=None):
        if self.motion=='jump':
            age=(self.t if at is None else at)-self.motion_start
            if age>LONG_PRESS and (self.jump_held or self.jump_length>=LONG_PRESS):
                # Same takeoff as a tap; a held button extends the rising arc.
                d=age-LONG_PRESS
                phase=LONG_PRESS/.72
                height=96*phase*(1-phase)+112*d-142*d*d
            else:
                phase=age/.72
                height=96*phase*(1-phase)
            if height>0:
                return max(1,round(height)),False
        return 0,self.duck_held

    def _movement(self,action):
        if action=='jump' and not self.jump_held and not self.pose()[0]:
            self.motion='jump'
            self.motion_start=self.t
            self.jump_length=0.
            self.jump_held=True
        elif action=='jump_up' and self.jump_held:
            self.jump_length=self.t-self.motion_start
            self.jump_held=False
        elif action in ('duck','duck_up'):
            self.duck_held=(action=='duck')

    def _check_runner(self):
        # Sample the exact crossings, even on slow frames. A failed first
        # box cannot be erased by clearing the remaining two.
        while len(self.results)<10:
            i=len(self.results)
            kind=self.obstacles[i]
            pieces=TRIPLE if kind=='triple' else (0.,)
            contact=self.arrivals[i]+pieces[self.piece]
            if self.t<contact:
                return
            lift,duck=self.pose(contact)
            if kind=='duck':
                passed=duck
            elif kind=='tall':
                passed=lift>=29
            else:
                passed=lift>=16
            self.cleared=self.cleared and passed
            self.piece+=1
            if self.piece==len(pieces):
                self.results.append(self.cleared)
                self.cleared=True
                self.piece=0
                self.wait=.52

    def choose(self, action):
        if self.timed_out or len(self.results) == 10:
            return
        if self.kind == 'fitness':
            self._movement(action)
            return
        if self.wait:
            return
        if self.kind == 'study':
            self.results.append(action == self.questions[self.index][3])
        else:
            center,radius,cursor = self.target()
            self.results.append(abs(center-cursor) <= radius)
        self.wait = .65

    def advance(self, dt):
        if self.timed_out:
            return self.score
        # Each new question or side gets a full clock from its first frame.
        # The feedback animation is outside both attempts' time allowances.
        if self.limit and self.wait:
            self.wait = max(0.,self.wait-dt)
            if self.wait:
                return
            if len(self.results)==10:
                return self.score
            self.remaining = float(self.limit)
            self.t = 0.
            return
        if self.limit:
            if len(self.results)==10:
                return self.score
            self.remaining = max(0.,self.remaining-dt)
            self.t = self.limit-self.remaining
            if self.remaining <= 1e-8:
                self.remaining = 0.
                self.timed_out = True
                return self.score
            return
        if self.wait:
            self.wait = max(0, self.wait-dt)
            if not self.wait and len(self.results) == 10:
                return self.score
        self.t += dt
        if self.kind == 'fitness':
            self._check_runner()

    def tick(self, paused=False):
        now = time.monotonic()
        previous = self.stamp
        self.stamp = None if paused else now
        # The first frame and resuming after a modal overlay are free.
        if paused or previous is None or now-previous>.25:
            return
        dt = max(0,now-previous)
        if self.kind == "fitness":
            dt = min(.080,dt)
        return self.advance(dt)


# Palette and hand-laid tiles for a 320 x 180 frame.
NAVY = '24213f'
WHITE = 'fff3d5'
ROSE = 'ee506f'
MINT = '6ee8b4'
GOLD = 'ffc647'


def paint(r, kind):
    """Draw the stationary set once. r accepts an RGB hex string and a rectangle."""
    r(NAVY,0,0,320,180)
    if kind == 'study':
        r('f9c49c',0,25,320,110)
        for x in range(0,320,15):
            r('e59e82',x,25,1,110)
        for c,p in [(NAVY,0),('9c554d',2),('ec9957',4),('f8cb74',6),(NAVY,8),('25605c',10),('31766a',12)]:
            r(c,23+p,31+p,274-2*p,99-2*p)
        r('9cc8ac',45,51,142,1)
        r('9cc8ac',45,109,142,1)
        for i in range(4):
            r('96b9a2',48+3*i,56,1,5)
            r('96b9a2',47+3*i,60-i,4,1)
        r('fff5c2',176,119,12,3)
        r('ff979c',191,119,10,3)
        # A stack of worn schoolbooks.
        for i,c in enumerate([ROSE,'67bbc9',GOLD]):
            x,y=226+(-1)**i*4,118-11*i
            r(NAVY,x,y,62,13)
            r(c,x+2,y+2,58,9)
            r(WHITE,x+6,y+4,54,5)
            r('d9aa89',x+15,y+6,44,1)
        # Desk plant in a terracotta pot.
        for x,y in ((5,86),(22,77),(35,91)):
            r('235551',x,y,10,19)
            r('4db774',x+2,y+2,6,15)
            r('235551',min(24,x),y+14,abs(x-24)+6,5)
        r('235551',24,91,4,20)
        r(NAVY,12,107,28,25)
        r('d76852',14,109,24,21)
        r('ffad60',10,108,32,7)
        r('ffe790',14,109,9,3)
    elif kind == 'job':
        r('ffb08f',0,25,320,110)
        for x in range(0,321,15):
            r('ffe1b8',x,25,1,70)
        for y in range(30,98,15):
            r('ffe1b8',0,y,320,1)
        for x in range(0,321,20):
            c = 'ec5168' if x%40 else 'fff1cf'
            r(c,x,25,20,9)
            r(c,x+2,34,16,3)
        r('bd5558',0,96,320,39)
        r('ffe292',0,99,320,7)
        r('f89362',0,106,320,29)
        # Steel griddle.
        for c,x,y,w,h in [(NAVY,13,82,182,48),('85869e',16,85,176,42),('515064',16,85,176,29)]:
            r(c,x,y,w,h)
        for x in range(19,192,9):
            r('383551',x,86,4,26)
        for x in (23,39,55):
            r(NAVY,x,116,10,9)
            r('ff656c',x+2,117,6,5)
        r('ffffca',140,118,44,3)
        # Condiment bottles.
        for x,c in ((202,ROSE),(217,GOLD)):
            r(NAVY,x,76,13,28)
            r(NAVY,x+4,67,5,10)
            r(c,x+2,78,9,24)
            r(WHITE,x+2,83,9,11)
        r('a65358',230,117,83,5)
        r(NAVY,227,111,84,8)
        r(WHITE,229,112,80,4)
    else:
        for i,c in enumerate(['65b8ed','79cef4','91dafa','abe8fb','dcf5f6']):
            r(c,0,25+12*i,320,12)
        r('74ca75',0,89,320,28)
        r('924c5f',0,108,320,27)
        r('e67b60',0,110,320,25)
        for y in (113,125):
            r('ffdb9c',0,y,320,2)
    r(GOLD,0,24,320,1)
    r('74658a',0,134,320,1)


def sprite(r,x,y,rows,scale=1):
    palette={'x':NAVY,'w':WHITE,'p':ROSE,'y':GOLD,'s':'ffa97a','b':'595a94','g':MINT}
    for j,line in enumerate(rows):
        for i,c in enumerate(line):
            if c in palette:
                r(palette[c],x+i*scale,y+j*scale,scale,scale)


def _track(r,distance):
    # Clouds, towers, hedges and track markings at different depths.
    for start,y in ((9,50),(96,38),(175,56),(256,39)):
        x=(start-int(distance*.045)+50)%370-50
        r(WHITE,x,y,48,5)
        r(WHITE,x+7,y-6,35,6)
        r(WHITE,x+16,y-10,12,4)
    offset=int(distance*.14)
    for i in range(17):
        x=21*i-offset%21
        y=53+(i+offset//21)*19%25
        r('6a8bb8',x,y,19,92-y)
        r('9dcae1',x,y+2,14,90-y)
        for a in range(x+2,x+14,5):
            r('d8eff8',a,y+3,2,87-y)
    for x in range(-int(distance*.37)%24-24,320,24):
        r('34755f',x,86,24,12)
        r('349572',x+4,80,16,14)
        r('68be60',x+6,77,12,11)
        r('a6da69',x+7,79,5,5)
    for x in range(-int(distance*.58)%20-20,320,20):
        r('f0f7e2',x,94,2,12)
    r(WHITE,0,95,320,2)
    for x in range(-int(distance)%56-56,320,56):
        r('fff3c9',x,130,22,2)


def _vault(r,x,tall=False):
    top=89 if tall else 103
    r(NAVY,x-8,top+2,16,118-top)
    r('ffb653' if tall else 'ffd877',x-6,top+5,12,113-top)
    for y in range(111,top+5,-7):
        r(ROSE,x-8,y,16,3)
    r(NAVY,x-10,top,20,6)
    r(WHITE,x-9,top+1,18,3)
    if tall:
        r(ROSE,x-5,top+8,10,3)
        r(ROSE,x-3,top+6,6,3)


def _obstacles(r,m):
    for crossing in m.decoys:
        x=62+round((crossing-m.t)*m.speed)
        if not -38<x<336:
            continue
        # A hollow, dithered blue ball lifts out of the lane near the runner.
        y=83-round(min(37,max(0,180-x)**2/355))
        for offset in (9,18,27):
            r('b5f8ff',x+offset,y,5,2)
        sprite(r,x-5,y-5,['...gggg...','.gg....gg.','gg.w..w..g','g...ww...g',
                          'g.w....w.g','g...ww...g','gg.w..w..g','.gg....gg.','...gggg...'])
    for i,kind in enumerate(m.obstacles):
        x=62+round((m.crossing(i)-m.t)*m.speeds[i])
        if not -88<x<406:
            continue
        if kind=='duck':
            r(NAVY,x+5,82,21,3)
            r(WHITE,x+6,83,19,1)
            r(WHITE,x+9,87,10,1)
            sprite(r,x-6,77,['..xxxxxx..','.xwwwwwwx.','xwpwwwwpwx','xwpwwwwpwx',
                             'xwwpwwpwwx','xwpwwwwpwx','xwpwwwwpwx','.xwwwwwwx.','..xxxxxx..'])
        elif kind=='triple':
            gap=round(m.speed*TRIPLE[-1])
            r(NAVY,x-gap,115,gap*2,5)
            r(ROSE,x-gap,116,gap*2,3)
            for dx in (-gap,0,gap):
                _vault(r,x+dx)
        else:
            _vault(r,x,kind=='tall')


def moving(r,m):
    """Paint only animated foreground pixels."""
    if m.kind=='study':
        sprite(r,228,54,[
            'xx..........xx','xyx........xyx','xyyxxxxxxxxyyx','xyyyyyyyyyyyyx',
            'xyyyyyyyyyyyyx','xyyxxwwwwxxyyx' if not m.wait else 'xyyyywwwwyyyyx',
            'xyyxxwwwwxxyyx','xywwwppwwwwwyx','xywwwwwwwwwwyx',
            '.xxwwwwwwwwxx.','...xxxxxxxx...'],4)
        sprite(r,266,45,['..p.p..','.ppppp.','..ppp..','...p...'],3)
    elif m.kind=='job':
        center,radius,cursor=m.target()
        r(NAVY,25,49,154,19)
        r('a2445d',30,53,144,11)
        r(MINT,30+center-radius,53,radius*2+1,11)
        r('2c926f',30+center,53,1,11)
        r(NAVY,27+cursor,46,7,26)
        r(WHITE,29+cursor,47,3,24)
        # Toasted bun, pickles, cheese and beef.
        r(NAVY,235,96,66,16)
        r('ed8840',237,98,62,12)
        r('ffbd4f',237,99,62,6)
        r('874343',235,91,66,9)
        r(GOLD,233,87,70,6)
        for x in range(234,294,10):
            r('71bc42',x,82,11,7)
            r('93df58',x+3,89,6,3)
        r(ROSE,237,77,62,6)
        for k in range(4):
            r(NAVY,232+4*k,71-5*k,72-8*k,7)
        for k in range(4):
            r('ee823c' if k==0 else GOLD,234+4*k,71-5*k,68-8*k,5)
        for i in range(7):
            r(WHITE,245+i*7,59+i%3*4,3,2)
        flip=math.sin(m.wait*math.pi/.65)
        y=101-round(21*flip)
        h=14-round(10*flip)
        r(NAVY,68,y-h,68,h)
        r('9d4f38',70,y-h+2,64,h-3)
        for i in range(8):
            r('5e3334',74+i*8,y-h+1,3,max(1,h-7))
        r('c8d5ec',63,y,82,4)
        r(NAVY,145,y-2,38,8)
        r('ec6570',146,y,34,4)
        for i in range(4):
            f=int(12*m.t+i*3)%10
            r(WHITE,79+i*15+(f//4)%2*3,y-h-f-3,2,3)
    else:
        distance=m.speed*m.t
        _track(r,distance)
        _obstacles(r,m)
        lift,duck=m.pose()
        stride=int(distance/17)%2
        r('ac5256',49+lift//6,119,26-lift//3,2)
        x=50
        y=80-lift-(stride if not lift else 0)
        if not lift:
            r('ffc98c',27+int(distance)%13,116,7,2)
            r('ffe4a7',35+stride*4,111,3,2)
        if m.wait and not m.results[-1]:
            x-=round(10*m.wait)
            sprite(r,37,73,['..y..','yyyyy','.yyy.','y...y'],2)
        if duck:
            sprite(r,x,102,['........xxxxxx..','.......xbbbbxxx.','...xxxxxsssssx..',
                 '..xppppxssxsx...','.xppppppxxxxx...','xxxpppssssxxx...','xbbbxxxxxbbsx...',
                 'xwwx....xwwwx...','xxxx....xxxxx...'],2)
        else:
            sprite(r,x,y,['....xxxxxx..','...xbbbbbxx.','...xbbbbbxxx','...xxxssssx.',
                 '...xsxsxsxx.','....xsssssx.','...xxxxxxxx.','..xpppwwpx..','..xpppwwpx.x',
                 '.xsxpppwwxxx','xssxpppppssx','.xxxpppppxx.','...xxxxxxx..'],2)
            if lift or stride:
                sprite(r,x-4,y+26,['..xxbbbbbxxxx..','..xbbbbbxxxxbx.','xxbbxxxx..xwwx.',
                     'xwwx......xxxx.','xxxx...........'],2)
            else:
                sprite(r,x,y+26,['...xbbbbbx..','....xbbbx...','.....xbbx...','...xxbbx....',
                     '...xwwbx....','.....xwwx...','.....xxxx...'],2)
