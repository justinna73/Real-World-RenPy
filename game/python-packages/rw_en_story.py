"""English story beats. Keep role IDs, emotion cues and branch keys language-neutral.

No network or extra rolls. A reload returns to the same scene and the same choice.
The language is checked by callers, so imports are safe before the title screen.
"""
import re

import rw_locale as lang


def _scene(place, script):
    """Parse an authored block, including its non-displayed performance cues."""
    return [(place, *line.strip().split(" ", 1)) for line in script.splitlines() if line.strip()]


def _at(place, pairs):
    return [(place, role, text) for role, text in pairs]


def _name(p):
    return lang.name(p["name"])


def _room(p):
    import rw_storybook as book
    digits = re.findall(r"\d+", book.room(p))
    return "Class " + "-".join(digits)


_INTRO = ({}, {})
_INTRO_NAME = [None, None]


def bind_opening(korean, english):
    """Index published lines in both directions, without modifying saved rows."""
    def split(source):
        return [line.partition(" ") for line in source.splitlines() if line.strip()]

    original, translated = split(korean), split(english)
    if [line[0] for line in original] != [line[0] for line in translated]:
        raise ValueError("Opening translation has mismatched roles or scene cues.")
    for entries in _INTRO:
        entries.clear()
    for (role, _, ko), (_, _, en) in zip(original, translated):
        if role.startswith(("@", "!", "+")):
            continue
        ko = ko.replace("%0", "서지우")
        for index, (source, target) in enumerate(((en, ko), (ko, en))):
            if "$" in source:
                prefix, _, suffix = source.partition("$")
                _INTRO_NAME[index] = (prefix, suffix, target)
            else:
                _INTRO[index][source] = target


def translate_opening(text):
    index = int(lang.english())
    other = _INTRO[index].get(text)
    if other:
        return other
    template = _INTRO_NAME[index]
    if template and text.startswith(template[0]) and text.endswith(template[1]):
        name = text[len(template[0]):len(text)-len(template[1])]
        return template[2].replace("$", name)
    return text


def translate(text):
    """Handle short event transitions from the Ren'Py script and old saves."""
    return _PHRASES.get(text, text)


_PHRASES = {
    "좋아해. 우리 오늘부터 사귈래?": "I like you. Will you go out with me?",
    "왠지 좋은 느낌이다.": "I've got a good feeling about this.",
    "음… 이게 아닌가?": "Hmm... Did I miss something?",
    "왠지 잘못 선택한 것 같다.": "I think I said the wrong thing.",
    "뭐라고 할까?": "What should I say?",
    "어떻게 대답할까?": "How do I answer?",
    "오늘은 푹 쉬기로 했다.": "I took the rest of the day off.",
    "기다렸어? 너한테 오는 길은 이제 지도 없이도 찾을 수 있을 것 같아.":
        "Been waiting long? I can finally find my way to you without a map.",
    "휴대폰 화면에서 보던 약속이 나란히 걷는 두 사람의 시간이 됐다. 돌아갈 길이 오늘만큼은 조금 더 길었으면 했다.":
        "We'd been talking about today on RINE. Now we're walking side by side. I hope it's a long way home.",
    "방학 마지막 밤이네. 아직 안 자?": "Last night of summer break. Still up?",
    "나 혼자 먹기엔 너무 많아서 사 왔어. 하나씩 나눠 먹자.": "Too many for me. One each?",
    "거실에 앉아 과자를 먹으면서 학교 축제 얘기를 했다.": "We ate snacks in the living room and talked about the school festival.",
}


_WAKE = (
    "I reach for my alarm and find a very warm patch of sunlight instead.",
    "The washing machine is playing its little tune. How long has it been asking me to get up?",
    "I wake up with the corner of yesterday's worksheet printed on my cheek.",
    "Something's tapping at the window. A sparrow wants the room, apparently.",
    "Mom sent a picture of the new display at the shop. My old glasses are still in the corner.",
    "The upstairs neighbor plays the same four bars on the piano every morning. Today I get a fifth.",
    "The rice cooker clicks off just as I open my eyes. For once, my timing is perfect.",
    "I wake up early enough to watch the little square of light cross my pillow.",
    "A truck shifts gears on the hill outside. The windows rattle in sympathy.",
    "I have a very urgent dream about being late. The clock gives me another half hour.",
    "Auntie left a bag of fruit on my doorknob. There's a tiny smiling face on each tangerine.",
    "I can hear the barber next door rolling up the shutter. I know what time it is without looking.",
    "I make toast while the kettle boils. Only one edge needs scraping today.",
    "I open both windows for a breeze. Every loose sheet of homework takes flight.",
    "I find my earbuds exactly where I left them. Right under my pillow.",
)
_SCHOOL_RUN = (
    "I pack an extra pencil in case the one from yesterday never comes back.",
    "My tie looks fine in the elevator mirror. I decide not to check again.",
    "Today's lunch menu looks good. That's enough to get me out the door.",
    "I tighten my shoelaces at the door and set off for school.",
    "I make it to the corner before I remember my gym bag. Still time to run back.",
    "I finish the last mouthful of rice and head to Haneul High.",
    "I leave early enough to walk past the bakery before homeroom.",
    "I put my homework in the front pocket. This time I'll remember which pocket.",
    "There's an empty seat on the bus, but I'm in the mood to walk to school.",
    "I read the vocabulary list once on the stairs. Let's see what sticks.",
    "I tuck a bottle of cold water into my bag and hurry down the hill.",
)
_FREE = (
    "I could try the street behind the barbershop today.",
    "I sit down and eat breakfast while it's still hot. What a luxury.",
    "I fold the laundry and give myself the rest of the morning off.",
    "I check the bus times out of habit. Today I can miss one.",
    "I leave the alarm off, tie my sneakers and head outside.",
    "There's a coin in my jacket pocket. Enough for a cold drink on the way.",
    "I roll up the blinds. Seoul's already wide awake.",
)


def morning(day):
    import rw_days as days
    if day < 2:
        return []
    special = {
        2: ("My pajamas are right where I dropped them yesterday. Apparently I'm the cleaning crew.",
            "One last check under my bag. The shoehorn is safely back by the door."),
        3: ("One piece of omelet left. So much for Friday.",
            "I text Dad a picture of the empty tub and rush off to school before he can answer."),
        days.SUMMER_START: ("I'm already in uniform when I spot the summer break letter on the desk.",
                            "First day of vacation. At least I caught it before I put on the tie."),
        days.LAST_DAY: ("In big letters on my calendar, 'Back to school tomorrow.'",
                        "One day left is still a day off. I hang up tomorrow's uniform and head out."),
    }
    if day in special:
        a, b = special[day]
    else:
        a = _WAKE[(day - 4) % len(_WAKE)]
        if days.free_day(day):
            occasion = "Summer break." if days.summer(day) else (
                "It's the weekend." if days.school_date(day).weekday() >= 5 else "No school today.")
            b = occasion + " " + _FREE[day % len(_FREE)]
        else:
            b = _SCHOOL_RUN[day % len(_SCHOOL_RUN)]
    return [("bedroom", "N", a), ("bedroom", "N", b)]


def ending(day, hero, study, fitness, money, cast):
    import rw_days as days
    date_text = days.school_date(day).strftime("%B %d").replace(" 0", " ")
    story = _scene("living", f"""
N {date_text}, after dark. I take some rolled omelet out of the fridge. This time I made it.
P Look, Dad! I can do the carrots in the middle now.
N I send him a photo. His answer comes straight back. 'Your turn next time. Two rolls.'
""")
    story.append(("bedroom", "N", f"I sit in my rolling chair and open my notebook. '{hero}, Class 1-3.' The first page still shows the way home."))
    if study >= 5 and fitness >= 5:
        change = "The back pages are full of problems I worked out. Beside them my running routes get a little longer with every map."
    elif study >= 5:
        change = "There's a problem I put a big star beside in March. I reach for a pencil, then realize I can do it in my head."
    elif fitness >= 5:
        change = "In spring that hill was where I had to stop for breath. Now it's where I start my run."
    else:
        change = "I used to carry that map around in my pocket. Now I can draw my street with my eyes closed."
    story.append(("bedroom", "D", change + f"\nStudy {study}   ·   Fitness {fitness}   ·   ₩{money:,} left"))
    partners = [_name(p) for p in cast if p.get("dating")]
    if len(partners) == 1:
        ending_line = f"Right at the top of RINE, {partners[0]}. Would I have believed we'd be dating if someone had told me that first day?"
    elif partners:
        ending_line = ", ".join(partners) + ". I'm dating " + ("both of them." if len(partners) == 2 else "all three.") + " I open each chat. I was so nervous sending those first messages."
    elif cast:
        ending_line = "I'm single, but now I have friends I want to text every time something makes me laugh. I show them Dad's reply."
    else:
        ending_line = "I close RINE and text Dad back. 'Three rolls at Chuseok. One for Mom too.'"
    story.extend(_scene("bedroom", f"""
D {ending_line}
N I turn the notebook over and draw the way from home to school. It takes two pages this time.
P Better leave a little early tomorrow. I like the long way round.
"""))
    return story


# Short, self-contained lessons on days without a friend in the cast.
_LESSONS = (
    """N I tie my shoes by the lockers. Somebody taps my bag.
Mboy One indoor slipper, one sneaker. Are you testing which one's faster?
P Thanks. Why are you hiding your left foot under the desk?
Mboy Socks. One's mine. One's Dad's.
N A little bear playing golf peeks out below his cuff. On his other ankle I spot the ball.""",
    """N There's no soccer game this morning. Everyone's gathered around the lost property table.
Mteacher Found this ball outside. It's yours, right? It says Class 3.
P Sir, we're the third Class 3 you've asked.
Mteacher I know. I've just realized somebody wrote '3' on the other side too.
N The ball finally makes it home to the third years. We can hear the cheering from downstairs.""",
    """N Someone's stuck a green dot on every desk except mine.
Mboy You're it. You're in charge of the class plant.
P What if it dies?
Mboy We thought of that. Turn it over.
N The pot says 'Made in Korea.' So does every leaf.""",
    """N The teacher asks for a volunteer to read the poem aloud.
P Shall I start at the top?
Mteacher Please.
P School Property. Do Not Remove.
N For a moment the room is silent. Then the teacher puts his face in his hands.
Mteacher The next line, if you would.""",
    """N Four of us open our lunch boxes at once. Every lid has the same cartoon rabbit.
Mboy Nobody move. Mine's got extra rice and absolutely no carrots.
P You had carrots yesterday.
Mboy That's why I'm negotiating now.
N He gets the right lunch. The carrots find their way back to him too.""",
    """N I find half a folded note in my desk. 'Meet me after...' That's it.
Mboy Oh, I found the rest! Here.
P '...you finish cleaning the windows.'
N We look up. The teacher's standing on the other side of the glass holding a rag.
Mteacher Any time today, boys.""",
    """N We're supposed to measure the schoolyard in strides.
Mboy I got ninety. How did you get a hundred and twelve?
P I counted the trip back for my pencil.
Mboy That makes your pencil twenty-two strides away.
N We test the calculation after class. It's still sitting on the bench.""",
    """N We have five minutes to draw the view from our desks.
Mteacher Just one big square?
P That's the back of his head, sir. He's very close.
N The teacher sits down to see for himself. He hands me a fresh sheet.
Mteacher Try the view from my seat. There are things I'd like to draw from here.""",
    """N There's a long line for the drinking fountain. At the front, someone has a tiny paper cup.
Mboy I'm filling the class vase. Fifteen trips so far.
P Couldn't you bring the vase?
N He looks at the cup as if betrayed by an old friend.
Mboy On sixteen I was absolutely going to think of that.""",
    """N The whiteboard marker squeaks. Our teacher tries three more. All dry.
Mteacher Any ideas?
P Chalk?
Mteacher This is a whiteboard.
N A piece of chalk sails through the open door from the older building across the walkway.
Mteacher I see the other class is paying attention.""",
)

# A and B are the two supporting voices. Empty seats go to regular extras.
# The final line doubles as the private, factual memory kept for that event.
_CLUB = {
    "방송부": ("We're recording a sound quiz. Can you tell which one's the real cat?",
             "The second one. The first one sounds like a person apologizing to a cat.",
             "That's the cat. The second one is me, in the stairwell.",
             "She plays it again. Halfway through, the cat sneezes.",
             "We guessed the wrong cat in a radio sound quiz.",
             "I played that quiz at home. Our cat picked the wrong one too."),
    "도서부": ("We're collecting suggestions for a new shelf. What book did you last read on purpose?",
             "A dictionary. I needed to settle an argument about whether soup counts as a drink.",
             "And?",
             "We look it up together. The dictionary discreetly avoids taking sides.",
             "We looked up the definition of soup for the library club.",
             "I asked at dinner whether soup's a drink. It got loud."),
    "사진부": ("I need one shot where we're all in it. Even the photographer.",
             "Try the window. I can see you in the reflection.",
             "Hold that smile. The light's just right.",
             "In the picture, the clouds are inside the school and we're floating outside.",
             "We took a photo of our reflections in the window.",
             "Looked at the photo again. We've got a cloud for a hat."),
    "신문부": ("One question for the paper. What's for dinner tonight?",
             "If my neighbor has anything to do with it, curry. I can smell it through the wall.",
             "That's three votes for curry. Do we all live in the same building?",
             "We draw three different front doors and give each one the same little cloud of steam.",
             "We drew three curry dinners for the school paper.",
             "You called it. We really did have curry."),
    "체육부": ("We need a sport you can play with a folded newspaper. Ideas?",
             "Put it on the floor and pull it in with your toes.",
             "Best of three? Shoes off, socks on.",
             "I get a remarkable lead until my paper unfolds and the finish line moves away.",
             "We invented a newspaper race for sports day.",
             "I tried the newspaper race on the kitchen floor. Much faster!"),
    "미술부": ("Quick, count the fingers in this sketch. Don't think about it.",
             "Five. Wait. Is that another one holding the pencil?",
             "I knew it. I've given myself a spare thumb.",
             "She covers it with her real thumb and we both lose count again.",
             "We found a sixth finger in a club sketch.",
             "I fixed the thumb. Now I'm seeing extra fingers everywhere."),
}
_DAILY = (
    ("Can you test this pen for me? It won't write my name.",
     "It works if I hold it sideways. Here.",
     "That's your name! I think it's picked a favorite.",
     "I try her name next. The ink runs out exactly halfway through.",
     "We tested a pen that seemed to favor my name.",
     "Replaced the ink. It likes me now!"),
    ("I got two little cartons of milk. One's banana, one's plain. Guess which I shook for you.",
     "The one you're holding at arm's length?",
     "Okay, detective. Open it facing away from me.",
     "A perfect yellow dot lands on my wrist. She offers a tissue without looking up.",
     "A shaken carton of banana milk got me.",
     "My bag still smells like banana milk."),
    ("My alarm plays a piano piece. Today the music teacher played it.",
     "Did you try to hit snooze?",
     "Worse. I told the piano I was getting up.",
     "I put my fist over my mouth. She gives up first, shoulders shaking.",
     "We laughed about her alarm tune turning up in music class.",
     "I changed my alarm. No more piano for me."),
    ("Pick a number between one and ten.",
     "Seven. What did I just volunteer for?",
     "Seven seconds of silence. I'm trying to hear the ocean in this paper cup.",
     "We hear the teacher in the next room ask the same question three times.",
     "We listened for the sea in a paper cup.",
     "Tried the cup again. All I got was my neighbor's TV."),
    ("Look closely at this lunch menu. There's one thing nobody has spotted.",
     "They've printed Wednesday twice?",
     "And both Wednesdays get dumplings. Please don't tell anyone.",
     "We circle the two Wednesdays, then spend the break trying to decide which Thursday to sacrifice.",
     "We found two Wednesdays on the lunch menu.",
     "They've corrected the menu. One Wednesday. Just the one."),
    ("Hold this end of the ribbon. I'm measuring how long my route to school is.",
     "On that little map? There's a ruler right here.",
     "A ruler doesn't stop to look at every cat on the way.",
     "She loops the ribbon around a tiny courtyard. I draw a cat there so I can find it again.",
     "We drew a cat on the map of her walk to school.",
     "The courtyard cat wasn't there. I drew another one just in case."),
)
_GATE = (
    "For once I get through the school gate before the first bell.",
    "A fresh white line cuts across the playing field. I follow it to the steps.",
    "Two sparrows follow me through the gate.",
    "I pause at the entrance to straighten my tie in the glass.",
    "The bakery delivery truck and I make it to school at the same time.",
    "I spot a friend by the gate and catch up in three long strides.",
    "The club room windows are open. Someone's practicing the same two notes.",
)


def _episode(day, cast, slots, episode):
    import rw_storybook as book
    members = list(dict.fromkeys(i for i in slots if 0 <= i < min(3, len(cast)) and book.on_campus(cast[i])))
    visitors = [i for i in members if book.visit(cast[i])]
    if not members:
        return [], (), ()
    lead = (visitors or members)[(day + episode) % len(visitors or members)]
    members.remove(lead)
    club = cast[lead].get("club")
    # A visitor's club gives a reason to meet, even on an ordinary break.
    arc = _CLUB.get(club) if (day + episode // 2) % 3 == 0 else None
    return [lead] + members, visitors, arc or _DAILY[episode % len(_DAILY)]


def club_fact(day, cast, slots, episode):
    arc = _episode(day, cast, slots, episode)[2]
    return arc[4] if arc else ""


def followup(p, day):
    for _, _, _, _, fact, note in (*_CLUB.values(), *_DAILY):
        if f"{day}일: 교내·{fact}" in p.get("events", ()):
            return note
    return ""


def _school_scene(day, cast, slots, episode):
    import rw_days as days
    order, guests, arc = _episode(day, cast, slots, episode)
    if not order:
        return []
    lead = cast[order[0]]
    a = str(order[0])
    start, reply, reveal, turn, _, _ = arc
    promised = any(cast[i].get("school_meet_day") == day for i in order)
    entries = (
        "The break bell rings just as I get the last word of my notes down.",
        "Lunch break. I get out of the cafeteria line and take the stairs two at a time.",
        "The teacher lets us out a minute early. That minute belongs to us.",
    )
    if guests:
        who = " and ".join(_name(cast[i]) + " from " + _room(cast[i]) for i in guests)
        intro = who + (" waves" if len(guests) == 1 else " wave") + " me over to the hallway outside Class 1-3."
        if arc in _DAILY:
            intro += " We've got a minute before the club meeting."
    else:
        intro = _name(lead) + " leans over my desk with a question."
    if day == days.SUMMER_START - 1:
        entries = ("We've got a few minutes before the summer assembly. Half the lockers are already empty.",) * 3
    lines = [] if promised else [("N", entries[day % 3])]
    lines += [
        ("N", intro),
        (a + ":장난", start),
        ("P", reply),
        (a + ":당황", reveal),
        ("N", turn),
    ]
    # A quiet two-person conversation stays private. Only use the invited cast.
    if len(order) > 1:
        lines += [(str(order[1]) + ":놀람", "Wait. Can I see?"),
                  ("N", _name(cast[order[1]]) + " comes over. We go through the whole thing again.")]
    if len(order) > 2:
        lines += [(str(order[2]) + ":장난", "Hang on, why do you both look so guilty?"),
                  (a + ":웃음", "We were doing fine until we had an audience.")]
    lines += [
        ("P", ("Don't look at me. I'll start laughing again.",
               "Do you do this every time you get five minutes to yourself?",
               "I was having a perfectly ordinary morning until you showed up.")[day % 3]),
        (a + ":활짝", ("Okay. Eyes on the ceiling. Both of us.",
                      "Actually I saved this one for you.",
                      "Good. You looked like you needed a break.")[day % 3]),
    ]
    if guests:
        lines.append(("N", "The bell rings. We get back to our own rooms just as class starts."))
    elif day == days.SUMMER_START - 1:
        lines.append(("Mteacher", "Last check before summer break. Whoever left milk in a locker, please take it home!"))
    else:
        lines.append(("N", "The bell rings. She gives the corner of my desk two quick taps on her way back."))
    return _at("classroom", lines)


def school_event(day, hero, cast, slots, episode):
    import rw_days as days
    if day < 2 or days.free_day(day):
        return []
    opening = [("school", "N", _GATE[day % len(_GATE)])]
    scene = _school_scene(day, cast, slots, episode)
    if scene:
        return opening + scene
    if day == days.SUMMER_START - 1:
        return opening + _scene("classroom", """
Mteacher Everybody cleared their lockers? No books or gym clothes over summer break.
P Oh. That's why everyone's got shopping bags.
N Three workbooks, my gym clothes and a pair of slippers tumble out of my locker.
Mboy2 I've got a spare bag. Can you help me carry my art project in return?
P How big is it?
Mboy2 I put handles on both ends. Now my arms won't reach.
N On day one all I had hanging off my bag was a shoehorn. I've got more to carry now, and company for the walk home.
""")
    return opening + _scene("classroom", _LESSONS[episode % len(_LESSONS)])


def arrival(cast, slots, day, generated=False):
    import rw_classroom as classroom
    import rw_storybook as book
    hook = classroom.hook_for(cast, slots, day)
    if hook:
        return classroom.named_rows(opening(cast[slots[0]], hook, day), slots[0])
    rows = []
    for i in slots:
        if not 0 <= i < len(cast) or not classroom.eligible(cast[i]) or cast[i].get("school_meet_day") != day:
            continue
        p = cast[i]
        if book.visit(p):
            rows.append(("N", f"Before homeroom I spot {_name(p)} from {_room(p)} waiting in the hall outside Class 1-3."))
        greeting = ("Hey! We have a few minutes before homeroom.",
                    "Morning. I've been watching the door for you.",
                    "Over here! I got here early for once.")[(day + i) % 3]
        rows.append((str(i) + ":미소", greeting))
    if generated and not rows:
        guest = next((cast[i] for i in slots if 0 <= i < len(cast) and book.visit(cast[i])), None)
        if guest:
            rows.append(("N", f"During break I step into the hallway outside Class 1-3. A student from {_room(guest)} wants a word."))
    return _at("classroom", rows)


def _quiet(hook):
    import rw_school_beats as beats
    return beats._quiet(hook) or any(role == "F" and re.search(
        r"privat|too shy|embarrass|just us|the two of us|not in front", text, re.I)
        for role, text in hook.get("lines", ()))


def opening(p, hook, day):
    import rw_storybook as book
    when = {"등굣길": "On the way in", "첫 수업 직후": "After first period", "오전 수업 직후": "As morning classes end",
            "쉬는 시간": "At break", "점심시간": "At lunchtime"}.get(hook.get("when"), "Before homeroom")
    who = _name(p) + (" from " + _room(p) if book.visit(p) else "")
    location = "on the stairs" if hook.get("when") == "등굣길" else "outside Class 1-3"
    intro = f"{when}, {who} waits for me {location}, just like we arranged."
    first = {
        "public": ("F:당황", "Look at me first, okay? Before you call anyone over.") if _quiet(hook)
                  else ("F:수줍", "About last night... are you really going to say it in front of everyone?"),
        "confession": ("F:수줍", "You said you had something to tell me. I've been wondering all night."),
        "walk": ("F:장난", "Your turn to lead. I always end up taking the same route."),
        "study": ("F:미소", "So, where should we start? Show me the page."),
        "item": ("F:미소", "Wait, the thing we said we'd bring. Did you remember?"),
    }.get(hook.get("kind"), ("F:미소", "We didn't quite finish that conversation last night. Got a minute?"))
    return _at("classroom", [("N", intro), first])


def offline(p, hook, day):
    kind = hook.get("kind")
    if kind in ("public", "confession"):
        return _scene("classroom", """
N I had this all worked out last night. Now she's here and I can't even get the first word out.
P Can we stand over here a second? I think I need a running start.
F:미소 Take your time. I'm listening.
N She moves one step closer so I won't have to raise my voice.
""")
    if kind == "study":
        return _scene("classroom", """
P This question. I get halfway through and then I'm stuck.
F:기본 Fold the page here. Tell me what we're actually looking for.
N I read it again with the rest covered. Oh. I've been answering the wrong question.
P That's embarrassing. I even underlined it.
F:장난 In three different colors. I'm impressed.
N We check the next one together. This time I stop after the first underline.
""")
    if kind == "item":
        return _scene("classroom", """
P Front pocket. I checked three times.
F:놀람 You remembered! I was about to send a reminder.
N I pat the pocket. There's a piece of paper in there too.
P 'Remember the front pocket.' Apparently I sent myself one.
F:웃음 Keep the note. I might need it next time.
""")
    if kind == "walk":
        return _scene("classroom", """
N We take the long way around the courtyard instead of cutting across it.
P See that bench? From here it looks like a boat.
F:장난 Oh, and those trees are sails. Where are we going?
P Straight back to class if we don't want to be late.
F:활짝 Full speed ahead, then!
""")
    if any(re.search(r"미안|사과|오해|화났|sorry|upset|angry|apolog", text, re.I) for _, text in hook.get("lines", ())):
        return _scene("classroom", """
P I owe you an apology. I was still trying to be funny when you were being serious.
F:슬픔 Yeah. I kept rereading it trying to work out what you meant.
P I'm sorry. I should've stopped and listened.
N I wait. She rubs a loose thread on her sleeve between two fingers.
F:기본 Okay. Can I tell you the rest now?
""")
    return _scene("classroom", """
P I saw those three dots appear and disappear last night.
F:놀람 You saw that? I wrote it out three times.
P I did that too. Then I thought I'd rather ask in person.
F:기본 Can I take a moment? I'm not sure where to start.
N I nod. Once the words start coming, there's nothing either of us needs to erase.
F:미소 I'm glad we did this.
""")


def choices(p, hook):
    kind = hook.get("kind")
    if kind not in ("public", "confession"):
        return []
    third = ("public", "What if everyone hears it?" if _quiet(hook) else "Would you like the others to hear this too?") if kind == "public" else (
        "ask", "How do you feel about us?")
    return [("private", "I'll keep this between us."), ("later", "Can we take this slowly?"), third]


def resolve(p, hook, key):
    caption = dict(choices(p, hook)).get(key)
    if caption is None:
        return [], "", "이어가기"
    dating = p.get("dating")
    if key == "private":
        lines = [("N", "I speak just softly enough for the noise in the hallway to cover my voice."),
                 ("P", "I'm so glad we're together. I saw you this morning and wanted you to know." if dating else
                  "I like you. You don't have to say anything yet. I just wanted you to know."),
                 ("F:수줍", "Oh, great. How am I meant to stop smiling now?"),
                 ("F:미소", "I like you too. I wanted to be first this time." if dating else "Thanks for saying it in person. Let me think a little, okay?")]
        fact, tone = "I told her how I felt in private.", "다가가기"
    elif key == "later":
        lines = [("F:미소", "Yeah. You don't have to find all the right words this minute."),
                 ("N", "I open my fist and find four neat little crescent marks in my palm."),
                 ("F:장난", "See? You were nervous too.")]
        fact, tone = "We agreed to take our time.", "이어가기"
    elif key == "ask":
        lines = [("F:수줍", "I like the way you smile when you see me. You did it just now." if dating else
                  "I like talking to you like this. Give me a little time to figure out what that means."),
                 ("P", "Thanks. I wanted to hear it from you.")]
        fact, tone = "We talked quietly about what we mean to each other.", "이어가기"
    elif _quiet(hook):
        lines = [("F:불평", "I told you last night I didn't want an audience."),
                 ("P", "I'm sorry. We won't do that."), ("F:기본", "Next time, listen the first time I tell you.")]
        fact, tone = "I pushed for a public declaration and stopped when she objected.", "밀어내기"
    else:
        lines = [("F:수줍", "Okay. But I want to give you my answer in private."),
                 ("N", "I wait for her nod. A couple of people at the back turn around."),
                 ("P", "I'm so glad we're dating!" if dating else "I like you!"),
                 ("N", "Somebody claps. We look at each other and start laughing.")]
        fact, tone = "She agreed to let me share my feelings in public.", "다가가기"
    return _at("classroom", [("P", caption)] + lines), fact, tone


# A location supplies a recognizable landmark, a first-person observation,
# a question and three replies that actually make sense at that landmark.
_PLACES = {
    "school": ("the school gate", "a stray basketball rolls uphill against the wind",
               "There's a trick to getting that ball back. Watch the slope.",
               "The ball disappears around the bend and rolls back to our feet.",
               "See? Want to try it too?", "Show me where you stood.", "Let's try the other side.", "Anyone could do that."),
    "station": ("the station steps", "sunlight runs down the handrail a step ahead of me",
                "I bet I can tell you which train's coming just by listening.",
                "Two trains slide in almost together. She points one way, then the other.",
                "Can I have one more guess?", "Sure. I'll listen with you.", "Let's check the board.", "You were making it up."),
    "market": ("the bakery window", "a baker gives one of the turtle buns a third eye",
               "The baker made an extra one. Should we split it?",
               "She breaks the warm roll into two wildly unequal pieces.",
               "Okay, I know how this looks. Which half?", "You found it. You pick first.", "Let's split it again.", "I deserve the bigger half."),
    "park": ("the fountain", "a pigeon leans down just as the last jet cuts out",
             "Watch that pigeon. It knows exactly when the fountain starts.",
             "The water jets spring up. A furious ball of feathers retreats behind a flowerpot.",
             "I could've sworn it knew.", "You nearly had me convinced!", "Let's time the next one.", "You really have no clue."),
    "playground": ("the swings", "two empty swings creak in perfect time",
                   "Can we make both swings stop at the same time?",
                   "We slow the chains with our palms. One seat twists and starts all over again.",
                   "One more go on three?", "You count. I'll follow you.", "Try holding both chains.", "You're messing up my timing."),
    "river": ("the river path", "five ducks turn around and the last one becomes the leader",
              "See the little duck? I think it's leading us somewhere.",
              "The duck turns again. We pass the same blue pillar for the third time.",
              "Still willing to follow me?", "I like walking with you.", "One lap and then a break?", "You've wasted enough time."),
    "hill": ("the lookout rail", "a sliver of orange sits between the apartment towers",
             "That tiny square of light looks just like a door, doesn't it?",
             "She makes a frame with her fingers. In the gap there's just room for the skyline.",
             "What would you put behind that door?", "A second seat beside mine.", "A staircase to the roof.", "It's a window. That's it."),
    "library": ("the library shelves", "a single green bookmark pokes out of a row of red books",
                "Pick a line you want to read to me. I'll find one too.",
                "We turn our books over at the same time. Same title, different covers.",
                "Want to compare page numbers first?", "Only if you read yours to me.", "Let's check the editions.", "I'll pick a better book."),
    "pool": ("the pool entrance", "a cloud reflected in the water splits in two and knits itself back together",
             "See that cloud in the water? It's a rabbit.",
             "A swimmer turns at the wall. The rabbit grows a long floppy ear.",
             "Okay, maybe a puppy. Were you laughing at me?", "I like seeing what you see.", "I think it's a spaniel.", "That was a silly guess."),
    "arcade": ("the arcade", "the last plastic ball bounces out as the timer hits zero",
               "Two drum pads free! Left one's yours.",
               "We both stop at the long note. The game helpfully flashes 'DRUM ROLL!' far too late.",
               "Even our mistakes are in sync. Another song?", "Let's do your favorite.", "Same song on easy?", "I'd do better playing solo."),
    "cinema": ("the cinema lobby", "the poster artist has hidden a tiny bicycle in the moon",
               "Think the dog in the trailer will get a happy ending?",
               "The opening credits roll over a field. Two small ears emerge from the grass.",
               "There! That's him, right?", "Good eye. I nearly missed him.", "I think so. Let's watch.", "Nobody cares about the dog."),
    "stadium": ("the stands", "a child in a giant baseball cap starts a one-person wave",
                "We're one voice short. You know the chant, right?",
                "The section rises as one. I come in exactly a beat late.",
                "I made up a shorter version for you. Want to hear it?", "Teach me on the way back up.", "Just give me the rhythm.", "It sounds awful already."),
    "botanical": ("the greenhouse", "a leaf the size of an umbrella shivers under a single drop of water",
                  "I can make a frog out of a fallen leaf. Here, hold the stem.",
                  "The edges fold up. Two tiny leaf feet appear and then one springs loose.",
                  "Does it look anything like a frog?", "It's about to jump! Show me.", "Try folding that corner.", "Looks like a crumpled leaf."),
    "museum": ("the gallery entrance", "a patch of sunlight frames a blank piece of wall",
               "We each get five seconds to name a painting. Ready?",
               "I count down. She says 'Dad Looking for the Remote' just as I spot the old man in the corner.",
               "Too silly for a painting this big?", "Best title in the whole room.", "Let's read the real title.", "That's so childish."),
    "aquarium": ("the aquarium tunnel", "a ray pauses over the glass as if reading my shirt",
                 "Everyone's watching the big one. Keep an eye on the little guy at the back.",
                 "A tiny penguin takes three cautious steps to the edge and belly-flops into the water.",
                 "Did you see that landing?", "You spotted him first. Ten!", "Nine for technique.", "That wasn't worth the wait."),
    "fun": ("the amusement park gates", "two kids in paper crowns are comparing their heights",
            "Pick a horse for me. I'm finding one for you.",
            "We point at the same crooked little horse, its gold paint worn away at the ears.",
            "What do we do now?", "You ride. I'll get a photo.", "Take turns?", "Move. I saw it first."),
    "beach": ("the edge of the sand", "a line of little footprints ends at a perfectly round hole",
              "I saw something move in that shell. Come look.",
              "A minute passes. Two tiny claws emerge and the whole shell marches sideways.",
              "What should we call it?", "Your pick. You found it.", "Maybe Captain Sideways?", "Why bother? It's a crab."),
    "living": ("the living room window", "a bus glides past just as the kettle clicks off",
               "I brought snacks. Let's split them.",
               "We spread out two of everything except the last biscuit.",
               "Who's getting that one?", "It's yours. Thanks for these.", "Half each?", "Me, obviously."),
}


def _details(place):
    return _PLACES["school" if place == "classroom" else place]


def date(place, person, day):
    where, _, setup, action, question, *_ = _details(place)
    return _at(place, [
        ("N", f"I get to {where} just in time to see {_name(person)} wave."),
        ("F:기쁨", ("Hey! You found me.", "Right on time! I was looking for you.", "There you are! I saved us a spot.")[day % 3]),
        ("P", "I didn't even need a map this time."),
        ("F:장난", setup), ("N", action), ("F:미소", question),
    ])


def outing(place, name, hobby, index, new):
    where, sight, setup, action, question, *_ = _details(place)
    who = lang.name(name)
    if index % 3 == 1:
        return _at(place, [
            ("N", f"At {where}, {sight}. I reach for my phone."),
            ("F:놀람", "Wait. You saw that too?"),
            ("N", f"{who} is standing a few steps away, phone out, camera on."),
            ("P", "Did you get the shot?"),
            ("F:당황", "Well... I've got a lovely photo of my own thumb."),
            ("N", "I check mine. A tiny corner of the scene peeks out from behind my sleeve."),
            ("F:웃음", "Should we keep them anyway?"),
        ])
    if index % 3 == 2:
        return _at(place, [
            ("N", f"Someone at {where} is tapping out a little rhythm on a phone case."),
            ("F:장난", "Quick, name that tune!"),
            ("N", f"{who} gives me four careful beats, then a very dramatic pause."),
            ("P", "Is that the bell for the end of class?"),
            ("F:당황", "It was supposed to be the chorus of my favorite song."),
            ("P", "In fairness, the bell is my favorite song."),
            ("F:웃음", "Should I teach you the real thing?"),
        ])
    return _at(place, [
        ("N", f"At {where}, {sight}."),
        ("F:놀람", "Hey! Fancy running into you here."),
        ("N", f"{who} gives me a wave and makes room beside her."),
        ("F:장난", setup), ("N", action), ("F:미소", question),
    ])


_EXTRAS = (
    """Mboy Is this your transit card? Found it on the ground.
P Mine's in my pocket. Hang on, that's my library card.
N I check the new card. My own face grins back at me.
Mboy Nice photo. How long did it take you to grow out those bangs?""",
    """Mgrandpa Could you tell me what time it is?
P Sure. Is your watch broken?
Mgrandpa No. My wife said 'five minutes' and I'd like an independent witness.
N A woman calls him from the other side. He's the one she's been waiting for.""",
    """Mboy2 Excuse me, could you take a picture for us?
P Sure. Everyone in? Smile!
N I take three just in case. In every shot a different person blinks.
Mboy2 Perfect. My brother knows how to put all the open eyes in one picture.""",
    """Mteacher I know you. First year, Class 3. Am I right?
P Yes, sir. How did you remember?
Mteacher I have a system.
N He taps the name tag on my bag. Below my name, in big letters, it says '1-3'.""",
    """N A breeze catches a folded shopping list. I trap it under my shoe.
Mboy That's mine! Thanks. I'd be in real trouble without it.
P That's a lot of exclamation points after 'tofu.'
Mboy I forgot the tofu twice.""",
    """Mboy2 Do you know the quickest way to the subway?
P One street over, I think. I moved here from Jecheon.
Mboy2 Really? My grandparents live there. Near the station.
N For the first time in Seoul I give someone directions to my parents' shop.""",
    """N An old man quietly counts his steps beside me.
Mgrandpa Twenty more. Mind counting with me? My grandson says I stop at nineteen.
P Eighteen... nineteen...
N We both stop. We can't help laughing.
Mgrandpa Fine. One more for the grandson.""",
    """Mboy Your shoelace is loose.
P Thanks. Yours too, actually.
N We both crouch at once and nearly bump heads.
Mboy You know what? You first.""",
    """N A little paper airplane brushes my shoulder and lands by my feet.
Mboy Sorry! My first flight went straight down.
P Try folding the nose back a little.
N The next one sails right over me. We salute as it passes.""",
    """N I take a photo to send home. Dad replies before I put my phone away.
P 'Lovely. But can we have one with you in it?'
D I scroll back through the photos I've sent to Jecheon. All that scenery and not a single one of me.
N I flip the camera around and try again.""",
)


def extra_scene(place, episode, hero):
    where, sight, *_ = _details(place)
    return [(place, "N", f"At {where}, {sight}.")] + _scene(place, _EXTRAS[episode % len(_EXTRAS)])


_SUBJECT = {
    "수학": ("math", "Minus two times minus three.", "Six. I dropped the second minus sign again."),
    "영어": ("English", "Which word tells you when this happened?", "Yesterday. So the verb has to be in the past."),
    "한국사": ("Korean history", "Which came first, Goryeo or Joseon?", "Goryeo. I had the order backwards."),
    "국어": ("Korean", "Who's speaking in the last verse?", "The child. I thought it was the mother."),
    "과학": ("science", "What changes when we double the mass?", "The acceleration halves if the force stays the same."),
    "사회": ("social studies", "Look at the map key. What does a darker area mean?", "More people per square kilometer. Got it."),
}
_ACTIVITIES = {
    # opening, player's reply, action, question, three possible decisions
    "study": ("Can we do one more problem together?", "You start. I'll try the next step.",
              "She draws a neat line down the middle of the page.", "A hint, or do you want to try it first?",
              "Let me try what you showed me.", "Let's compare our answers.", "Just give me the answer."),
    "문제집 사기": ("I narrowed it down to two workbooks.", "What do the sample answers look like?",
                  "One shows every step. The other fits all the answers on one page.", "Which would you choose?",
                  "The one you can learn from.", "Let's compare prices.", "Just buy one already."),
    "책 사기": ("Help me choose a book?", "Read me the first sentence from each.",
             "One opens on a ferry. In the other, a dog has inherited a house.", "Boat or dog?",
             "You smiled at the dog. That one.", "The ferry sounds good.", "Do I have to choose for you?"),
    "독서": ("Let's read this story together.", "I'll stop when you get to the end of the page.",
           "We're both waiting politely for the other person to turn the page.", "Can you give me a signal when you're ready?",
           "Two taps, like this?", "Let's take turns.", "Try reading faster."),
    "산책": ("Want to try the quiet side today?", "Lead the way.",
           "We leave the crowds behind and hear a bird sing the same two notes.", "Do we have time for a detour?",
           "With you? Absolutely.", "One lap around here?", "You always get us lost."),
    "게임": ("Ready for a round?", "You call the rhythm and I'll follow.",
           "Our first attempt ends in a spectacular tie for last place.", "Rematch?",
           "We're getting the hang of it.", "Let's change the settings.", "You cost me that round."),
    "야구 관람": ("The batter's going to bunt. Just watch.", "Bet you a bite of my snack he swings.",
              "The ball rolls two feet and stops. She holds her hand out.", "Well?",
              "Good call! Take the best bit.", "One bite, as agreed.", "No way. That didn't count."),
    "수영": ("One easy lap together?", "I'll match your pace.",
           "We touch the wall together. I need a moment to get my breath back.", "How about another length?",
           "That was fun. After a breather?", "Let's rest here.", "You're slowing me down."),
    "운동": ("Let's warm up first.", "Okay. I'll count.",
           "She catches me skipping straight from eight to ten.", "What happened to nine?",
           "Caught me! Count with me?", "I'll do one extra.", "Quit watching me."),
    "영화 관람": ("Did you catch that bit at the end?", "The train going the other way?",
              "As the credits roll, she draws a tiny loop in the air.", "I think the whole story starts again. What do you think?",
              "Oh! Tell me how that works.", "I'd watch it again.", "You missed the whole point."),
    "사진 찍기": ("Let's take one together.", "I'll put the timer on.",
              "The shutter clicks before we can stop laughing. The photo is slightly crooked.", "Keep it or try again?",
              "I love your laugh. Keep it.", "One more for luck?", "You ruined that shot."),
    "간식 먹기": ("Help me find the lemon roll.", "This one's got yellow cream.",
              "We bite into our halves and squeeze our eyes shut at exactly the same moment.", "Want to split the last one too?",
              "You pick your half first.", "Right down the middle.", "No, I'm keeping it."),
    "snapshot": ("", "", "", "", "Let's make a matching pair.", "One more try?", "Yours is pretty hopeless."),
    "tune": ("", "", "", "", "Hum it for me? I'll join in.", "What's the title?", "You really can't sing."),
}


def _activity(intent):
    return "study" if (intent or "").endswith("공부") else intent


def intent(place, intent, person, day):
    key = _activity(intent)
    if key not in _ACTIVITIES:
        return []
    first, reply, action, question, *_ = _ACTIVITIES[key]
    where = _details(place)[0]
    scene = [("N", f"We meet at {where}, just as we arranged on RINE.")]
    if key == "study":
        subject, task, answer = _SUBJECT.get(intent.split()[0], ("school", "Try reading the question out loud.", "Oh! I was answering the wrong part."))
        scene += [("N", f"She opens her {subject} notebook at a page marked with a yellow tab."),
                  ("F:기본", task), ("P", answer), ("N", "She slides the pencil back across the page to me.")]
    scene += [("F:미소", first), ("P", reply)]
    if key == "야구 관람":
        scene += [("N", "The pitcher winds up. The crowd holds its breath.")]
    scene += [("N", action), ("F:장난", question)]
    return _at(place, scene)


# A first meeting uses the same encounter key as its Korean counterpart.
_INTROS = {
    "book": """N I have just enough time to browse the books. Two copies of the same slim novel sit side by side.
N A girl my age is holding one in each hand.
F:기본 Sorry, are you waiting for one of these?
P I was trying to figure out why you need both.
F:당황 So am I. Look at the first sentences.
N She tilts the books towards me. On the left a girl is leaving a town. On the right the girl is coming home.
P Same author, same title... Wait. The little boat on this cover is going the other way.
F:놀람 Oh! I thought they'd printed the picture backwards.
P Look at the back flap. Two narrators. One takes the ferry out and the other takes it back.
N I hold the covers together. The ends of the two jetties meet.
F:활짝 That's it. You've just saved me from starting with the ending.
P Which end are you going to start with?
F:장난 The one with fewer pages. I've got a terrible habit of falling asleep on the bus.
P Did that once. Woke up at the depot with a book stuck to my cheek.
F:웃음 So if I see someone with tiny letters on his face, that's you?
P Probably. Although I've always wanted to be recognized for something else.
N It's only now that I realize we're still holding a book each.
F:미소 Could you read the next line in yours? Without giving away the whole plot.
P 'From the middle of the river, the two towns looked exactly the same.'
N She turns to the same page in her copy.
F:기본 'I knew the way home by the sound of the bakery door.' Do you think you could do that?
""",
    "walk": """N I put my bag down for a moment. A girl coming the other way slows to a stop.
F:기본 Sorry, do you know if the short way round comes back here?
P I hope so. I've been past this spot twice.
F:놀람 I thought I recognized your shoes! You keep walking the opposite way.
N I look down at the white laces I keep meaning to wash.
P Were you the one walking backwards a minute ago?
F:당황 Just for a few steps! Turn around and look over there.
N I try it. Everything I'd walked past without a second glance lines up in a narrow band of light.
F:기쁨 See what I mean? It's only like that from here.
P That's a pretty good reason to turn around.
F:미소 It's my favorite bit of the walk. Can I show you where it ends?
N I pick up my bag. We take the shorter path, walking slowly enough to let a family pass.
P I like this stretch too. Usually I keep looking straight ahead so I won't miss the turn.
F:장난 Does that work?
P I'm on lap three. What do you think?
N She covers her mouth a second too late.
F:웃음 Sorry. I've been coming here for ages and I still take the wrong turn sometimes.
P Last time, I tried using the smell from a bakery to find my way home.
F:놀람 Did it work?
P It got me a very good bun.
N We reach the corner where our paths crossed the first time. This way round I hardly recognize it.
F:기본 When I was little I could find home by listening for the train. What about you?
""",
    "support": """N I've taken the long route at a run. I'm still breathing easily when I hear somebody call out.
F:울상 Sorry. Can you wait here a second?
P Sure. Are you okay?
F:슬픔 Someone kept asking me for my number. I said no, but he followed me.
N She's looking past me towards the entrance. I stay where she can see me.
P There's a member of staff over there. Would you like me to walk over with you?
F:기본 Please. I just want to be somewhere with people.
N I slow down to match her pace. She tells the attendant what's happened and we wait within sight of the desk.
P Want me to stay or would you rather have a bit of space?
F:기본 Stay a minute? I called a friend. She's on her way.
N We stand in the quiet of the doorway. After a while she looks at the street again and lets out a long breath.
F:미소 Thanks for asking what I wanted. I couldn't think straight for a minute.
P I'm glad you called out.
N She checks a message. Her shoulders come down a little.
F:장난 Can we talk about something really ordinary?
P My last bus ride was so ordinary I fell asleep on it.
F:웃음 Better than mine. I said hello to someone I thought was in my class. She wasn't.
P Ouch. What happened?
F:당황 She said hello back. Then the actual girl from my class sat beside her.
P Did you say hello to her too?
F:웃음 Three times. I was trying to make it look like a thing I did.
N We sit down where her friend will see us. A bus goes past, half empty.
F:기본 Do you have a long ride home?
""",
    "frame": """N I'm about to step forward when a girl my age catches my eye and holds up one finger.
F:놀람 Wait! Can you stay right there for one second?
P Here?
F:기쁨 Perfect. Got it!
N She turns her phone around. There's a dark shape with two long ears in the corner of the picture.
P Is that supposed to be me?
F:당황 Just your shadow! I wasn't taking a picture of you. I can delete it if you want.
P No, it's fine. I'm trying to work out how I grew those ears.
N I move my shoulder. The rabbit on the ground loses one ear.
F:장난 The straps on your bag! Wait. Can you make the other ear move too?
N I give the strap a careful tug. The rabbit nods politely.
F:웃음 You have no idea how long I've been standing here trying to get that shot.
P Some people carry a tripod. Apparently I carry a rabbit.
N She shows me an album of odd little shapes. A bear made of two clouds. A streetlight with a hat.
F:미소 My friend and I send each other one a week. No captions. You have to guess what it is.
P Did she get the bear?
F:불평 She said it was a potato waving goodbye.
P I can see the potato.
F:웃음 You're both impossible.
N She turns the phone sideways. Now the clouds look exactly like a small island.
F:기본 Sometimes I recognize a place from the tiniest thing in the background. Even if I haven't been there in years.
P Like your way home?
F:미소 Yeah. What would give yours away?
""",
}

_FIRST = {
    "book": ("We compared two editions of a novel and exchanged RINE contacts.",
             "I'd love to hear your ending.", "Let's swap first impressions.", "Just tell me who dies."),
    "walk": ("We found the short path together and exchanged RINE contacts.",
             "Show me your favorite turn.", "Let's check the route.", "Your shortcut wasn't much use."),
    "support": ("I walked with her to a staffed area. She later offered to exchange RINE contacts.",
                "Want company till she gets here?", "I'll wait by the entrance.", "You made a fuss over nothing."),
    "frame": ("We found a rabbit in my shadow and exchanged RINE contacts.",
              "I want to see your next one.", "Let's take one more picture.", "Anybody could take that."),
}
_LAST = {
    "book": "I'm taking this one. You can read the other ending. What do you think?",
    "walk": "So, which way are you heading from here?",
    "support": "My friend's almost here. Do you have to go?",
    "frame": "What do you think of my little collection, then?",
}


def first_script(place, kind):
    where, sight, *_ = _details(place)
    intro = f"N At {where}, {sight}.\n" + _INTROS[kind]
    if kind == "book" and place != "library":
        intro = f"N I duck into a little bookshop near {where}.\n" + _INTROS[kind]
    return intro + """
P I moved to Seoul from Jecheon. Back there, I could probably find our place with my eyes shut.
F:기본 What would you look for?
P A pair of glasses about this big.
N I hold my hands out as far as they'll go. She raises an eyebrow.
P My parents run an optical shop. There's a huge pair on the front door.
F:활짝 So once you see them, you're home.
P Nearly. There's a staircase inside. The last step's just a little too high.
N She nods as if the last step is an important part of the directions. I like that.
F:미소 I know what you mean. Our elevator stops a little short of our floor.
F:장난 Even when we get the lift at school I still step up like this.
N She lifts one foot a very precise inch off the ground.
P They fixed our step once. Took my dad a week to stop tripping over it.
F:웃음 Then what happened?
P He put it back.
N A message lights up her phone. She looks down and then straight back at me.
F:놀람 Hang on. I still don't know your name.
P I'm {hero}. First year at Haneul High.
F:미소 I'm {name}. Glad I asked. I was starting to think of you as the glasses guy.
P I've had worse nicknames.
F:장난 I'm going to have to hear those sometime.
N She turns her phone over in her hands.
F:수줍 Do you use RINE? I could send you a picture of those elevator doors. See if you can spot the gap.
P Sure. Here, I'll bring up my code.
N My screen dims before she can scan it. We both reach for the brightness slider at once.
F:웃음 There. You're in. And look, I managed to type your actual name.
P Good. My dad's already got 'Glasses Guy' taken.
N I save the new contact. The last time I opened this app I was still checking which exit to take.
F:미소 """ + _LAST[kind]


def _branches(captions, replies):
    from rw_arrival import TONES
    moods = (("수줍", "활짝"), ("기본", "미소"), ("당황", "불평"))
    return [(line, tone, (("F:" + mood[0], answer), ("N", action), ("F:" + mood[1], last)), note)
            for line, tone, mood, (answer, action, last, note) in zip(captions, TONES, moods, replies)]


def first_endings(kind):
    return _branches(_FIRST[kind][1:], (
        ("I was hoping you'd say that.", "She takes a moment, then gives me a real, unguarded smile.",
         "I'm glad we got to talk today.", "She was happy I wanted to stay and listen."),
        ("Okay. That works.", "We step aside to let a couple of people pass.",
         "I should be on my way soon.", "We finished what we were doing without making new plans."),
        ("Oh. I thought you understood.", "Her hand drops to her side. I wish I could rewind the last few seconds.",
         "I think I'll go now.", "My careless answer hurt her feelings."),
    ))


def branches(place, rows, p, first, date, intent):
    text = " ".join(row[2] for row in rows[-8:])
    activity = _activity(intent)
    if "matching pair" in text or "lovely photo of my own thumb" in text:
        activity = "snapshot"
    if "favorite song" in text:
        activity = "tune"
    detail = _ACTIVITIES.get(activity) or _details(place)[2:]
    captions = detail[-3:]
    if activity == "study":
        return _branches(captions, (
            ("Okay. I'll keep my pencil on this side.", "I work it out alone. She stars the answer in careful yellow ink.",
             "That's it! I knew you could do it.", "I worked it out using her method."),
            ("Cover yours until I say three.", "We lift our hands off the page at the same time.",
             "Same answer. Next one?", "We checked our answers together."),
            ("I wrote out all those steps so we could work through them.", "She closes the notebook.",
             "The answers are at the back.", "I brushed off her help with schoolwork.")))
    # If AI writing stopped before providing options, keep the replies open
    # enough to fit that scene. Never invent a specific prop the AI didn't use.
    if not activity and not any(marker in text for marker in detail[:4]):
        captions = ("Tell me more. I'm listening.", "What do you think?", "Why is this such a big deal?")
    return _branches(captions, (
        ("Really? I thought I was the only one enjoying this.", "A grin starts at the corner of her mouth. I catch myself smiling too.",
         "I'm glad I got to do this with you.", f"We shared a happy moment at {lang.place(place)}."),
        ("Sure, why not?", "We put our heads together for another minute. Neither of us notices the time.",
         "Oh, look at the time already.", f"We spent a little longer together at {lang.place(place)}."),
        ("I put some thought into this, you know.", "She turns away, and the easy rhythm of our conversation goes with her.",
         "Can we leave it there?", "I dismissed her effort and she was hurt."),
    ))


def confession(p):
    return [
        ("P", "I like you. Will you go out with me?"),
        ("N", "I take one breath. In that tiny pause I manage to replay the whole sentence three times."),
        ("F:수줍", "Wait! I was going to ask you that. You beat me to it."),
        ("P", "I still want to hear it. I'll wait."),
        ("F:활짝", "I like you too. Yes, I'd love to go out with you."),
        ("N", "I check today's date on my phone. Suddenly it's a number I want to learn by heart."),
    ]


def fork(words, place, person, day, tail):
    main = [("F:미소", "Thanks for saying that." if re.search(r"sorry|thank", words, re.I) else "Can I tell you what that reminds me of?"),
            ("N", "She puts her phone away and looks at me."),
            ("F:기본", "Sometimes I'll spend ten minutes typing something, then delete it all."),
            ("P", "I've seen those little dots disappear."),
            ("F:놀람", "You notice?"), ("N", "There's a pause. This time I know exactly what it means.")]
    options = [
        ("I wait because I want to hear it.", [("F:수줍", "Then I'll try sending the first draft."), ("N", "We both laugh.")], "We agreed to speak more openly."),
        ("Take all the time you need.", [("F:미소", "I think I needed to hear that."), ("N", "We let the quiet stretch out.")], "I told her there was no rush."),
    ]
    return main, options[::-1] if day % 2 else options


_MOVES = {
    "library": ("Just beyond the last shelf, two seats by the window sit empty.",),
    "pool": ("The sound of water grows louder. A long slide curls almost to the ceiling.",),
    "arcade": ("We follow the beat through the machines to two bright drum pads.",),
    "cinema": ("Light from a landscape on the screen spills over the rows of dark seats.",),
    "aquarium": ("Around the corner a penguin slips neatly off the ice.",
                 "Beyond the glass, jellyfish drift upwards in soft blue light."),
    "fun": ("We follow the music to the carousel. The gold trim glints as each horse passes.",
            "The door of the Ferris wheel gondola closes. The path we took is far below."),
    "stadium": ("In the concourse the smell of fried chicken brings us to a halt.",
                "We climb the last flight to the upper deck. The whole diamond fits in one glance."),
    "botanical": ("The path opens onto a little bridge across the pond.",
                  "We walk up the ramp onto a skywalk. The treetops are level with our eyes."),
    "museum": ("Inside the gallery, every frame catches the light differently.",
               "We push open the door to the rooftop garden. Sculptures cast long shadows on the grass."),
    "beach": ("The sand gives way to rock. Shells gleam in the tide pools.",
              "Farther along the water's edge, a red lighthouse comes into view."),
}


def transition(place, stage):
    lines = _MOVES.get(place, ())
    return lines[stage - 2] if 2 <= stage <= len(lines) + 1 else ""
