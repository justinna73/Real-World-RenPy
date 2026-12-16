"""Local English turn handling. The on-screen choice is a proposal, never an automatic yes."""
import re

import rw_en_ai as en
import rw_en_catalog as catalog
import rw_locale
import rw_persona as persona


def confirm(where, when, day="", study=False):
    where = "your place" if where == "네 집" else rw_locale.place(where)
    action = "Let's study" if study else "See you"
    return f"{action} at {where} {day} at {rw_locale.dates(when)}!".replace("  ", " ")


def favorite_line(p):
    import rw_life as life
    gift = catalog.gift(life._favorite(p))
    return ("That " + gift + "? That's the one I've had my eye on.",
            "My favorite? The " + gift + ".",
            "Oh, the " + gift + "! I'd be so happy!",
            "I keep going back to the " + gift + ". It's just my thing.",
            "I think I'd pick the " + gift + ".")[persona._index(p)]


def play_line(p, score):
    if score >= 70:
        return "That last play! I nearly dropped my controller. How did you pull that off?"
    if score >= 30:
        return "I think we're getting the hang of this. Next time we should swap roles."
    return "We got through it together. I'll cover you next time!"


def chat(p, topic, day=1):
    i = persona._index(p)
    if topic == "night":
        return ("Good night. Don't stay up all night, okay?", "Sleep well. See you tomorrow.",
                "Night! Hope you have the BEST dreams.", "One more thing. Sweet dreams.",
                "I liked talking tonight. Sleep well.")[i]
    if topic == "hello":
        if p.get("dating") and p.get("bond", 2) >= 4 and day % 2:
            return ("I keep smiling at my phone. I blame you.", "I missed you today. Still awake?",
                    "I just thought about you and grinned like an idiot. How was your day?",
                    "I've been saving a story for you. Got a minute?",
                    "I wanted to hear how your day went before I fall asleep.")[i]
        if day % 3 == 0 and p.get("hobby"):
            hobby = catalog.hobby(p["hobby"])
            return ("What got you into your favorite hobby? Mine's " + hobby.lower() + ".",
                    "I'm making a list of things to try. Would you put " + hobby.lower() + " on yours?",
                    "If you had the afternoon free, what would you do? I'd pick " + hobby.lower() + ".")[(day//3)%3]
        return ("Did you get back okay? I was just checking.", "Home yet? How did it go?",
                "Hey! Guess what happened on my way home!", "I've been wanting to talk to you. Busy?",
                "It's finally quiet here. How are you feeling tonight?")[i]
    if topic == "love" and p.get("dating"):
        return ("Well, I like you too. A lot.", "Me too. It's easy being with you.",
                "I like you too!", "I still love hearing that from you.", "You just made my day.")[i]
    if topic == "hi":
        return ("Hey. I was just about to text you.", "Hi. What's up?", "Hiii! How are you?",
                "Hey, I've got time. What's up?", "Hi! It's good to hear from you.")[i]
    return ("Hang on. What happened next?", "How did you feel about that?",
            "Wait, tell me the rest!", "I'm listening. What did you do?",
            "I think I get it. What was that like for you?")[(i + len(p.get("messages",()))) % 5]


def needs_redirect(words):
    import rw_life as life
    return bool(life._ADULT.search(life._compact(words)) or life._FORCE.search(life._compact(words))
                or re.search(r"\b(?:sex(?:ual)?|nudes?|nsfw|porn|undress|strip|naked|sext|grope|make out|without consent|even if you say no|force you|take (?:off your|your .* off))\b", words, re.I))


def _care(p, words, phone, day, visit=None):
    import rw_life as life
    kind = en.contact(words)
    if needs_redirect(words):
        return "당황", "No. I'm not comfortable with that. Let's talk about something else.", True
    if not kind:
        return None
    if en.refused(words):
        return "기본", "Okay. Thanks for telling me. Let's just talk.", True
    if p.get("tension",0)>=3 or p.get("tension_pause",0)>=day:
        return "슬픔", "I'm still upset about earlier. Can we talk about that first?", True
    if not life._ready_for_affection(p, day, visit):
        return "기본", "I'm not ready for that. Let's take things slowly.", True
    if phone:
        return "수줍", "You made me blush. Ask me again when we're together?", False
    return "수줍", "I'd like that. Are you sure?", False


_GESTURES = {
    "hand": ("Yeah. Here.", "She takes my hand. For a moment, neither of us says anything.", "We held hands."),
    "hug": ("Yes, please.", "We share a quick hug, then settle back on the sofa.", "We hugged."),
    "kiss": ("Yes. Just a little one.", "We share a brief kiss. She looks away with a shy smile.", "We shared a kiss."),
    "cheek": ("Sure!", "I give her a peck on the cheek. She laughs, a little embarrassed.", "We shared a kiss on the cheek."),
}


def visit_gesture(p, words, day, visit, pending=""):
    import rw_life as life
    if visit is None:
        return None
    s = en.norm(words).strip(" ?.!")
    kind = en.contact(s)
    if needs_redirect(words):
        return "당황", "No. Let's just talk.", "", "", ""
    if not kind and pending not in _GESTURES:
        return None
    if en.refused(s) or s in ("no","wait","stop","not now"):
        return "기본", "Okay. We can just talk.", "", "", ""
    agree = pending in _GESTURES and s in ("yes","yeah","sure","i'm sure","okay","ok","yes please") and "?" not in words
    if agree:
        kind = pending
    elif not kind or kind=="near":
        return None
    elif "cheek" in s or "peck" in s:
        kind="cheek"
    if not life._ready_for_affection(p, day, visit) or en.recent_no(p,day,visit):
        return "기본", "I'm not ready for that. Can we just talk?", "", "", ""
    if not agree:
        direct = re.fullmatch(r"(?:(?:may|can|could|should|shall) (?:i|we) |would you like to |let's )(?:(?:give you a |share a )?(?:hug|kiss|peck)(?: you)?(?: on (?:your|the) cheek)?|hold (?:your )?hands?)", s)
        if not direct:
            if not re.fullmatch(r"i(?: want to| would like to|'d like to) (?:kiss you|hug you|hold your hand)", s):
                return None
            return "수줍", "I'd like that too. Is now okay?", "", "", kind
    answer, action, fact = _GESTURES[kind]
    return "수줍", answer, action, fact, ""


def offline(p, words, phone, day):
    import rw_tension
    care = _care(p, words, phone, day)
    if care:
        return care[1]
    s = en.norm(words)
    if re.search(r"\b(?:sorry|apologize|my bad)\b",s):
        return "Thanks for saying that. Give me a second, okay?"
    if rw_tension.hurt(words):
        return "That hurt. Please don't talk to me like that."
    import rw_agents
    answer = rw_agents.CharacterAgent(p,"").repair(words)
    if answer:
        return answer
    if re.search(r"\b(?:good ?night|sleep|bedtime)\b",s):
        return chat(p, "night", day)
    if re.search(r"\b(?:i (?:like|love|miss) you|feelings for you)\b",s):
        if p.get("dating"):
            return chat(p, "love", day)
        return "I like spending time with you. Let's get to know each other a little better."
    if re.search(r"\b(?:hello|hey|hi|hiya)\b",s):
        return chat(p,"hi",day)
    if "hobb" in s or "for fun" in s:
        return "I'm into " + catalog.hobby(p.get("hobby","music")).lower() + ". What about you?"
    if "bored" in s:
        return "Same here. Want to trade first impressions?"
    if "thank" in s:
        return "Anytime. You'd do the same for me."
    if "how are you" in s:
        return "Pretty good. A little tired. How about you?"
    if "game" in s and p.get("jiwoo"):
        return "I'm usually on support in OX Watch. What do you play?"
    return chat(p,"follow",day)


def visit_reply(p, words, day, visit=(), intent=""):
    care = _care(p, words, False, day, visit)
    if care:
        return care[:2]
    s = en.norm(words)
    if re.search(r"\b(?:thirsty|drink|water|juice)\b", s):
        return "미소", "Water would be great. Those stairs are a workout!"
    if re.search(r"\b(?:hungry|food|snack|pizza)\b",s):
        return "기쁨", "I could eat. Want to split something?"
    if re.search(r"\b(?:study|homework|math)\b",s):
        return "장난", "You do the first problem, I'll do the second. Then we swap and check."
    if re.search(r"\b(?:how are you|hi|hello|welcome|hey)\b",s):
        return "활짝", "Thanks for inviting me! I almost went up one floor too far."
    if re.search(r"\b(?:thanks?|happy|glad)\b",s):
        return "수줍", "Me too. It's nice to have a minute just for us."
    return ("기본","미소","장난")[len(visit)//2%3], offline(p,words,False,day)
