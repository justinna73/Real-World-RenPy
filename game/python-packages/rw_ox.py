"""오X워치: a co-op night shift on nine floating platforms above Seoul.

The deck is dealt once from Ren'Py's RNG. All gameplay uses elapsed game
time, so pause menus, save/load and slower displays leave targets intact.
"""
from math import cos, sin
import time


LEVELS = ("초급", "중급", "고급")
HINTS = ("한 마리씩", "두 마리까지", "세 마리까지")
TIMES = (30, 21, 15)
ROLES = ("지원", "돌격")
COUNT = 20
CENTERS = tuple((47 + i % 3 * 69, 45 + i // 3 * 47) for i in range(9))
MINT = "57f8da"
GOLD = "ffd057"
ROSE = "ff578e"
BLACK = "181532"
WHITE = "fff6df"


def available_partners(friends, asleep):
    """Keep roster indices intact when a contact in the middle falls asleep."""
    return tuple(i for i in range(len(friends)) if not asleep(i))


def pick_partner(requested, friends, asleep, rng):
    """Resolve a selection once, after the screen has returned."""
    slots = available_partners(friends, asleep)
    if requested == "random":
        if not slots:
            return None
        return slots[0] if len(slots) == 1 else rng.choice(slots)
    return requested if type(requested) is int and requested in slots else None


def ensure(person):
    """Migrate a profile without consuming RNG during screen prediction/load."""
    seed = sum((i+1)*ord(ch) for i,ch in enumerate(person["name"]))
    potential = max(75, min(100, int(person.get("ox_potential",75+seed%26))))
    skill = max(1, min(potential, int(person.get("ox_skill",20+(seed//7)%41))))
    games = max(0, int(person.get("ox_games",0)))
    wins = max(0, min(games, int(person.get("ox_wins",0))))
    return dict(person,ox_skill=skill,ox_potential=potential,ox_games=games,ox_wins=wins)


def train(person, match):
    """Practise as a duo. Active play and a higher difficulty give more growth."""
    p = ensure(person)
    if match.t < match.limit:
        return p
    growth = (match.level + match.hits//6 + int(match.outcome=="승리")) if match.hits else 0
    return dict(p,ox_skill=min(p["ox_potential"],p["ox_skill"]+growth),
                ox_games=p["ox_games"]+1,ox_wins=p["ox_wins"]+int(match.outcome=="승리"))


def deal(level, rng, role):
    if level not in (1, 2, 3):
        raise ValueError(level)
    # Each group is visible together. The next group uses fresh platforms.
    sizes = ([1]*COUNT, [1,1,2,1,2,1,1,2,2,1,1,2,1,2], [1,2,2,3,2,1,3,2,2,2])[level-1]
    middle = sizes[1:]
    rng.shuffle(middle)
    sequence = [1]+middle
    duration = (1.32, .99, .74)[level-1]
    gap = (TIMES[level-1]-.88-len(sequence)*duration-.24*(COUNT-len(sequence)))/len(sequence)
    result = []
    start = 0.
    for size in sequence:
        recent = [row[0] for row in result[-4:]]
        cells = [n for n in range(9) if n not in recent]
        rng.shuffle(cells)
        duration_now = duration + .24 * (size-1)
        # Every fifth bot gets trapped in the partner's time bubble.
        for slot in cells[:size]:
            aided = role=="지원" and (len(result)+1) % 5 == 0
            result.append((slot, start, start+duration_now+(.88 if aided else 0.), rng.randrange(3), aided))
        start += duration_now + gap
    return tuple(result)


class Round:
    def __init__(self, level, rng, person, role):
        if role not in ROLES:
            raise ValueError(role)
        self.level = level
        self.role = role
        self.deck = deal(level, rng, role)
        self.limit = TIMES[level-1]
        # The two teams play separate lanes on the same clock. Simulate both
        # opponents and the partner with fixed draws, independent of frame rate.
        skill = ensure(person)["ox_skill"]
        partner_chance = 24 + skill//2 + (16 if role=="돌격" else 0)
        enemy_chance = (48,64,78)[level-1]
        self.lanes = tuple(((i+.7)*self.limit/COUNT,
                            4*int(rng.randrange(100)<partner_chance),
                            4*sum(rng.randrange(100)<enemy_chance for _ in range(2)))
                           for i in range(COUNT))
        self.beat = self.partner_points = self.enemy_points = 0
        self.t = -2.40
        self.stamp = None
        self.results = {}
        self.chain = self.best = self.hits = 0
        self.flash = {}
        self.cooldown = 0.
        self.last = ""
        self.feedback_until = None

    @property
    def score(self):
        return self.hits * 5

    @property
    def team_points(self):
        return self.score + self.partner_points

    @property
    def outcome(self):
        return "승리" if self.team_points > self.enemy_points else "패배" if self.team_points < self.enemy_points else "무승부"

    def active(self):
        return {cell: i for i,(cell,start,end,_,_) in enumerate(self.deck)
                if i not in self.results and start <= self.t < end}

    def _feedback(self, slot, state):
        self.flash[slot] = (state, self.t)
        self.last = state
        self.feedback_until = self.t + .65

    def _resolve(self, i, hit):
        self.results[i] = hit
        self.hits += int(hit)
        self.chain = self.chain+1 if hit else 0
        self.best = max(self.chain, self.best)
        self._feedback(self.deck[i][0], "hit" if hit else "escape")

    def press(self, slot):
        if self.t < self.cooldown or self.t >= self.limit:
            return None
        index = self.active().get(slot)
        if index is None:
            if not 0 <= slot < 9:
                return None
            self.cooldown = self.t + .22
            self.chain = 0
            self._feedback(slot, "empty")
            return False
        self._resolve(index, True)
        return True

    def advance(self, seconds):
        self.t = min(self.limit,self.t + max(0., seconds))
        while self.beat < COUNT and self.lanes[self.beat][0] <= self.t:
            _,ally,enemy = self.lanes[self.beat]
            self.partner_points += ally
            self.enemy_points += enemy
            self.beat += 1
        for i, row in enumerate(self.deck):
            if i not in self.results and row[2] <= self.t:
                self._resolve(i, False)
        if self.t >= self.limit:
            return self.score

    def tick(self, paused=False):
        now = time.monotonic()
        previous = self.stamp
        self.stamp = None if paused else now
        if not paused and previous is not None and 0 <= now-previous < .25:
            return self.advance(now-previous)

    def reaction(self):
        if self.t < 0:
            return 1, "같이 해 보자!"
        if any(self.deck[i][4] for i in self.active().values()):
            return 5, "민트색은 내가 잡아 둘게!"
        if self.feedback_until and self.feedback_until > self.t:
            if self.last == "hit":
                return (2, "와, 손 진짜 빠르다!") if self.chain >= 3 else (1, "좋아! 한 마리 더!")
            return (3, "앗! 빈칸이야!") if self.last == "empty" else (4, "괜찮아, 다음 거!")
        return 0, "다음은 어디지?"


def sky(r):
    """Paint once, at the same 320×180 pixel scale as the other minigames."""
    for y,c in enumerate(("191838","24204a","352159","522761","713270","944277",
                          "b34e7c","d86684","ff987d","ffba89","67376c","3a295e")):
        r(c, 0, y*15, 320, 15)
    for i in range(84):
        x,y = (i*67)%318, 22+(i*179)%69
        r(("82609e","efa4b3",WHITE)[i%3], x,y,1,1)
    for offset in range(-19,20):
        span = int((19**2-offset**2)**.5)
        if offset < 4 or offset%4:
            r("ffdfa3", 149-span,77+offset,span*2+1,1)
    # The ridge, Namsan mast and rooftop skyline sit at different depths.
    for x in range(0,320,3):
        y = int(103+6*sin(x/17)+7*cos(x/27))
        r("85436e",x,y,min(3,320-x),180-y)
    for x,y,w,h in [(79,60,2,47),(76,59,8,6),(75,59,10,2),(79,42,1,17),(78,48,3,7)]:
        r("58316c",x,y,w,h)
    r("ffe1a0",76,61,8,1)
    r(ROSE,79,41,1,2)
    for layer,(step,base,body) in enumerate(((11,88,"503269"),(17,105,"322450"),(24,126,"211b3d"))):
        for n,x in enumerate(range(0,320,step)):
            w = min(320-x,step-1)
            y = base + (n*37 + layer*7)%30
            r(body,x,y,w,180-y)
            r("9a4c83",x,y,w,1)
            if w>=9:
                r(body,x+2,y-4,5,4)
            for j in range(y+3,177,5):
                for k in range(x+2,x+w-2,4):
                    if (j*19+k*37)%9 < 5:
                        r(("ba6885","765186","6c699a","ed9b83")[(j+k)%4],k,j,2,2)
    r(BLACK,0,0,320,22)
    r("96538c",0,22,320,1)
    r(BLACK,0,167,320,13)
    r("bb4d80",0,166,320,1)


def platform(r,x,y,c):
    for offset, width, height, hue in ((15,22,7,BLACK),(14,19,9,BLACK),(19,17,3,"544077"),
                                       (14,18,5,c),(15,21,3,c),(15,17,3,"413668"),
                                       (16,19,1,"413668"),(20,4,1,c)):
        r(hue,x-width,y+offset,width*2,height)


def bot(r,x,y,kind,bob=0,blink=False):
    """Three toy-like nuisance bots with their own moving silhouettes."""
    y += bob
    shell,shade = ((ROSE,"ba3477"),("ffc353","ed7836"),("ac96ff","7657c9"))[kind]
    def box(c,dx,dy,w,h):
        r(c,x+dx,y+dy,w,h)
    # Ears: cat, rabbit and antenna drone.
    for side in (-1,1):
        if kind == 2:
            px = -10 if side<0 else 5
            box(BLACK,px,-15,5,8)
            box(shell,px+1,-14,3,3)
            box(WHITE,px+1,-14,1,1)
        elif kind == 1:
            px = -9 if side<0 else 3
            box(BLACK,px,-16,6,10)
            box(shell,px+1,-15,4,9)
            box(shade,px+2,-13,2,5)
        else:
            px = -12 if side<0 else 7
            box(BLACK,px,-13,5,7)
            box(shell,px+1,-12,3,6)
            box(BLACK,px+side*2,-15,5,6)
            box(shell,px+side*2+1,-14,3,4)
        # Hinged fins or boxing glove-like hands.
        px = -17 if side<0 else 12
        py = -1-bob if kind==2 else 2-bob
        box(BLACK,px,py,5,7)
        box(shade,px+1,py+1,3,5)
        box(shell,px+1,py+1,3,3)
        if kind==2:
            box(BLACK,px+side*2,py-3,5,5)
            box(shell,px+side*2+1,py-2,3,3)
        px = -9 if side<0 else 3
        box(BLACK,px,8,6,5)
        box(shade,px+1,9,4,3)
    for c,w,dy,h in ((BLACK,11,-10,21),(BLACK,14,-7,15),(shade,10,-9,19),
                     (shade,13,-6,13),(shell,10,-9,16),(shell,13,-6,10),
                     (BLACK,9,-5,10),(BLACK,11,-3,6),("342759",8,-4,2)):
        box(c,-w,dy,2*w,h)
    box(WHITE,-9,-8,8,1)
    box(WHITE,-11,-6,3,1)
    box(shade,-3,6,6,2)
    box(WHITE,-2,6,4,1)
    for px in (-7,3):
        box(WHITE,px,1 if blink else -2,4,1 if blink else 5)
        if not blink:
            box(shell,px,2,4,1)
            box(BLACK,px if px>0 else px+2,-2,2,1)


def animate(r,game):
    t = game.t
    active = game.active()
    for n in range(12):
        a = int((t*4+n*7)%21)
        x,y = 6+n*18,30+(n*17)%54
        if a<5:
            r(WHITE,x-1,y,3,1)
            r(WHITE,x,y-1,1,3)
    for cell,(x,y) in enumerate(CENTERS):
        if cell in active:
            _,start,end,kind,aided = game.deck[active[cell]]
            c = MINT if aided else (ROSE if end-t < .3 else GOLD)
            platform(r,x,y,c)
            # Entry, hover and blinking expressions.
            age = t-start
            bob = int(1.6*sin(9*age))+int(4*max(0,1-10*age))
            bot(r,x,y,kind,bob,age%1.1 > 1.)
            for side in (-1,1):
                edge = x-22 if side<0 else x+21
                r(c,edge,y-16,1,6)
                r(c,edge if side<0 else edge-5,y-16,6,1)
            r(c,x-16,y+20,max(1,int(32*(end-t)/(end-start))),2)
        else:
            platform(r,x,y,"9570b8")
            r("b785c3",x-1,y+9,2,2)
        if cell not in game.flash:
            continue
        state,at = game.flash[cell]
        v = (t-at)/.44
        if 0 <= v < 1:
            if state=="hit":
                for k in range(12):
                    a = k*3.14159/6
                    rad = 5+v*(13+k%4*2)
                    px = x+int(cos(a)*rad)
                    py = y+int(sin(a)*rad*.66+8*v*v)
                    s = 3-int(2.8*v)
                    r((MINT,GOLD,WHITE)[k%3],px,py,s,s)
            else:
                for i in range(-4,5):
                    for side in (-1,1):
                        r(ROSE,x+i,y+side*i,2,2)
