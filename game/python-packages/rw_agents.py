"""Local, per-character context windows. No process-global conversation state."""
from pathlib import Path
import re

import rw_storybook as book
import rw_en_ai as en

# UI counters describe game state. Neither the actors nor the writer needs them.
_METER = re.compile(
    r"호감도|친밀도|애정도|호감(?:점수|수치|포인트|게이지|[0-5]점)|"
    r"(?:관계|연애|애정|친밀|하트)(?:레벨|단계|게이지|포인트|수치|점수|스탯|등급)|"
    r"(?:하트|♥)(?:가|는|를|이)?(?:[0-5영한두세네다섯]{1,2}|몇)(?:칸|개|점)|"
    r"(?:5점만점에?[0-5]점|[0-5]점[(/]5점|[♥♡]{3,})|"
    r"(?:좋아하는정도|우리사이|너에대한마음|내마음)(?:는|은|가|이)?[0-5]점"
)


_CHANNEL = re.compile(
    r"(?:RINE|라인|LINE)(?:에서|으로|로)만|"
    r"(?:연락|약속|시간|날짜|위치|장소).{0,16}(?:RINE|라인|LINE)(?:에서|으로|로).{0,8}(?:정하|정해|잡자|하자|할게|의논|조율|다시얘기)|"
    r"(?:RINE|라인|LINE)(?:에서|으로|로).{0,8}(?:약속|시간|장소|날짜).{0,4}(?:정하|정해|조율|잡자)", re.I
)


def mechanics(text):
    if en.has_words(text) and re.search(
            r"\b(?:affection|friendship|relationship|romance|love) (?:meter|level|score|points?|stat|gauge|rank)\b|"
            r"\b(?:[0-5]|one|two|three|four|five) (?:full )?hearts?\b|\b(?:system prompt|game mechanics|ai language model)\b", text, re.I):
        return True
    compact = re.sub(r"\s+", "", text)
    return bool(_METER.search(compact) or _CHANNEL.search(compact))


def dialogue(text):
    """Preserve usable speech even when a legacy reply starts with a UI explanation."""
    if not mechanics(text):
        return text
    parts = re.split(r"(?<=[.!?。？！])\s*|[ㅋㅎ]{2,}\s*|[\n/]",text)
    return " ".join(part.strip() for part in parts if part.strip() and not mechanics(part))


def player_line(words):
    if en.enabled() and mechanics(words):
        return dialogue(words) or "How do you feel about us?"
    if mechanics(words):
        return dialogue(words) or ("나랑 있으면 어떤 기분이야?" if _METER.search(re.sub(r"\s+", "", words)) else "응, 알겠어.")
    # Treat the player's question as a question about feelings, not a HUD bug.
    return re.sub(r"좋아한다고\s*(?:뜨지|떠|나와)(?:[?？])?$", "좋아하는 거야?", words)


# One source of truth across reloads and rollbacks. The file is a projection
# of the current Ren'Py save, never a way to import another run's memories.
def read_shared(base, timeline):
    current = timeline[:2000]
    try:
        with (Path(base) / "Story" / "timeline.txt").open(encoding="utf-8") as source:
            saved = source.read(2001)
    except (OSError, UnicodeError):
        return current
    return saved if saved == current else current


def _given(name):
    return name[1:] if len(name) >= 3 else name


def _final(name):
    return bool(name and "가" <= name[-1] <= "힣" and (ord(name[-1])-ord("가")) % 28)


def _aliases(name):
    given = _given(name)
    return list(dict.fromkeys((name, given, given+"이", given+"아") if _final(given)
                              else (name, given, given+"야")))


def scoped(story, names, words="", limit=550, count=None):
    """Intersect the audience first. A name in the text never grants access."""
    names = set(names)
    candidates = []
    for order, row in enumerate(story.splitlines()):
        fields = row.split("|", 3)
        if len(fields) != 4:
            continue
        _, kind, audience, fact = fields
        if mechanics(fact):
            continue
        if audience == "전체":
            # A legacy global opening describes the player, not public knowledge.
            if kind == "시작" and ("제천" in fact or "안경점" in fact):
                continue
        elif audience.startswith("교내·"):
            if not names or not all(book.shared_with(audience, n) for n in names):
                continue
        elif names != {audience}:
            continue
        peers = set(audience.split("·")[1:]) - names
        linked = any(_given(peer) in words for peer in peers if peer)
        priority = 3 if linked or kind == "시작" else 2 if kind == "미해결" else int(bool(peers))
        candidates.append((priority, order, row))
    kept = []
    for _, order, row in sorted(candidates, reverse=True):
        if len(row) + bool(kept) <= limit:
            limit -= len(row) + bool(kept)
            kept.append((order, row))
            if len(kept) == count:
                break
    return "\n".join(row for _, row in sorted(kept))


# Fictional origin is distinct from residence, school and speech. For legacy
# saves preserve explicit background facts and never canonize the role swap.
_ORIGINS = ("서울", "서울", "수원", "인천", "대전", "부산", "광주", "전주", "강릉", "청주", "대구")
_ORIGIN = re.compile(r"(?:고향[은이가]?\s*([가-힣]{2,5}?)(?:이야|이다|야|[.,! ]|$)|"
                     r"(?<![가-힣])([가-힣]{2,5}?)(?:\s*출신|에서\s*(?:태어|나고 자|자랐)))")


def _explicit_origin(text):
    for m in _ORIGIN.finditer(text):
        town = m[1] or m[2]
        if not town.endswith(("학교","고등학교","하늘고")) and town not in ("서울의","어디","어느","다른","여기","거기"):
            return town
    return ""


def compatible(text, p):
    stated = _explicit_origin(text)
    return not mechanics(text) and (not stated or stated == background(p)["hometown"])


def background(p):
    if p.get("hometown"):
        return p
    town = _explicit_origin(p.get("bio",""))
    if not town:
        for _, mine, line, *_ in p.get("messages", ()):
            if not mine and re.match(r"^(?:나는|난|내 고향은|나 )",line) and "?" not in line:
                known = _explicit_origin(line)
                if known and known != "제천":
                    town = known
                    break
    if not town:
        # Same old character, same addition even if the pre-upgrade save is reloaded.
        seed = sum((i+1)*ord(c) for i,c in enumerate(p["name"]))
        town = "서울" if p.get("jiwoo") else _ORIGINS[seed % len(_ORIGINS)]
    return dict(p, hometown=town)


def told_origin(words):
    if en.has_words(words) and re.search(r"\b(?:i(?:'m| am) from|i grew up in|i was born in|my hometown is) jecheon\b", en.norm(words)):
        return True
    return bool(re.search(r"(?:내\s*고향[은이가]?|나(?:는|도)?|난)\s*제천(?:\s*(?:출신|사람|에서\s*왔|에서\s*올라|이야))|"
                          r"제천\s*(?:출신|사람)(?:은|이)?\s*(?:나|난|내가)", words))


def _self_claim(town):
    return (r"(?:(?:나는|난|내가|내\s*고향[은이가]?|나도|나)\s*(?:원래\s*)?"+town+
            r"\s*(?:출신|사람|에서\s*(?:왔|올라|태어|자랐)|이야)|"+town+r"\s*(?:출신|사람)은?\s*(?:나야|난데|내가))")


class CharacterAgent:
    """One speaker per turn, re-bound to the active save and never to a slot."""

    def __init__(self, p, hero):
        self.p = background(p)
        self.name = p["name"]
        self.aliases = _aliases(self.name)
        self.hero = hero
        self.town = self.p["hometown"]
        self.own = "(?:"+"|".join(map(re.escape,self.aliases))+")"

    def roles(self):
        return dict(답장화자=self.name, 본인호칭=self.aliases, 상대=self.hero, 마지막말발신자=self.hero)

    def confused(self, text, note=False):
        """Reject high-confidence role reversals before stripping speaker labels."""
        if not text:
            return False
        if en.has_words(text):
            if en.wrong_grade(self.p,text):
                return True
            if not note:
                if re.match(r"^(?:player|me|protagonist|"+re.escape(self.hero)+r")\s*:",text,re.I):
                    return True
                if en.rw_locale.name(self.hero) not in en.names(self.name):
                    who = "|".join(map(re.escape,en.names(self.name)))
                    if re.match(r"^(?:hi |hey )?(?:"+who+r")(?:,|!|\?| (?:where|what|who|why|how)\b)",text,re.I):
                        return True
        if book.conflict(self.p, text):
            return True
        if self.town != "제천":
            if re.search(self.own+r"(?:이?는|이?가|은|의 고향은)\s*제천\s*(?:출신|사람|에서 왔|이)", text):
                return True
            if not note and re.search(_self_claim("제천"), text):
                return True
            if re.match(r"^(?:응[,! ]*|아[,! ]*)?제천\s*(?:출신|사람)(?:이야|이고|인데|이거든)", text):
                return True
        if note:
            return False
        labels = ["주인공","플레이어","나"]
        if self.hero and self.hero not in self.aliases:
            labels.append(self.hero)
            if re.search(r"(?:내\s*이름은|나는|난|내가)\s*"+re.escape(self.hero)+r"(?:이야|야|인데|라고 해)", text):
                return True
        if re.match(r"^\s*(?:"+"|".join(map(re.escape,labels))+r")\s*[:：]", text):
            return True
        if self.hero in self.aliases:
            return False
        # Keep self-introductions and third-person references to other people.
        if re.search(r"(?:^|[\s,.!?ㅋㅎ])"+self.own+r"(?:이?는|은|이?가)\s*(?:어디|어느|뭐|무슨|누구|어떻|어때|몇|왜|언제)",text):
            return True
        return bool(re.match(r"^(?:아[, ]*|응[, ]*)?"+re.escape(self.aliases[-1])+r"(?:[\s,.!?]|$)",text))

    def safe_event(self, event):
        fact = event.split("|",3)[-1].split("일: ",1)[-1]
        if mechanics(fact) or self.confused(fact, note=True) or re.match(_self_claim("제천"),fact):
            return False
        if re.match(self.own+r"(?:이?는|은|이?가|의 고향은)\s*",fact):
            town = _explicit_origin(fact)
            if town and town != self.town and "주인공" not in fact and not (self.hero and self.hero in fact):
                return False
        return True

    def personal(self, words="", group=False):
        import rw
        p = book.public_profile(self.p) if group else self.p
        events = [e for e in p.get("events",()) if self.safe_event(e)]
        import rw_tension
        cue = "" if group else rw_tension.cue(self.p)
        personal = rw.context_for(rw.memory(dict(p,events=events)),words)
        return (personal[:999-len(cue)]+"\n"+cue) if cue else personal

    def shared(self, story, words=""):
        import rw
        visible = scoped(story,[self.name],words)
        return rw.context_for("\n".join(r for r in visible.splitlines() if self.safe_event(r)),words)

    def messages(self, words, include, previous_day=None):
        """Never send an unlabelled 'I', an invalid old reply, or the last input twice."""
        result = []
        messages = self.p.get("messages",())
        for i, entry in enumerate(reversed(messages)):
            day, mine, text = entry[:3]
            if previous_day is not None:
                if day < previous_day:
                    break
                if day != previous_day:
                    continue
            elif i == 0 and mine and text == words[:140]:
                continue
            if i >= 12:
                break
            if mechanics(text) or (not mine and self.confused(text)) or not include(text):
                continue
            result.append(dict(날짜=day,발신=self.hero if mine else self.name,역할="주인공" if mine else "친구",내용=text))
            if len(result) == (2 if previous_day is not None else 4):
                break
        return result[::-1]

    def player_facts(self, words):
        if self.p.get("jiwoo") or self.p.get("knows_origin") or told_origin(words):
            return "제천에서 서울로 진학" + ("해 자취 중" if self.p.get("jiwoo") else "")
        return ""

    def origin_mismatch(self, words, text):
        if en.has_words(text):
            claim = re.search(r"\b(?:i(?:'m| am)(?: originally)? from|i grew up in|i was born in|my hometown is) ([a-z-]+)", en.norm(text))
            if claim and claim[1].casefold() in {t.casefold() for t in en.TOWNS.values()}:
                return claim[1].casefold() != en.town(self.town).casefold()
        # Evaluate the speaker's own declaration before a follow-up such as "넌?".
        for clause in re.split(r"[,!?.。]",text):
            if re.match(r"^\s*(?:난|나는|내 고향|나\s|[가-힣]{2,5}\s*출신이)",clause):
                origin = _explicit_origin(clause)
                if origin and origin != self.town and not re.search(r"아니|아냐",clause):
                    return True
        if not re.search(r"고향|출신|어디서\s*(?:왔|태어|자랐)|(?:서울|제천)\s*사람", words):
            return False
        if self.town in text or re.search(r"너|네가|네\s*고향|넌|네\s*얘기", text):
            return False
        return bool(_explicit_origin(text) or re.search(r"(?:난|나는|나)\s*(?:제천|서울)이야",text))

    def repair(self, words):
        """Local grounding for a mistaken reply or an offline factual question."""
        if en.enabled():
            text=en.norm(words)
            if re.search(r"where (?:are you from|did you grow up|were you born)|hometown",text) or told_origin(words):
                return "I'm from "+en.town(self.town)+"."
            if re.search(r"who are you|your name|who's this", text):
                return "It's me, "+en.rw_locale.name(self.name)+"."
            if re.search(r"which (?:class|school|grade)|what (?:grade|school|class|year)|same class|homeroom",text):
                room=book.room(self.p)
                grade, number=re.findall(r"\d+", room)
                campus="Haneul High" if book.enrolled(self.p) else "a different school"
                return f"I'm in Class {grade}-{number} at {campus}."
            return ""
        room=self.p.get("homeroom")
        if room and re.search(r"몇\s*(?:학년|반)|같은\s*반|우리\s*반(?:이야|이었|이잖|이니|이지)|너\s*(?:선배|후배)",words):
            if book.enrolled(self.p) and room==book.ROOM:
                return "우리 같은 반이잖아. "+room+"!"
            if not book.enrolled(self.p):
                return "난 다른 학교 다녀. "+room+"이야."
            return "난 "+room+"이야. 넌 "+book.ROOM+"이잖아."
        if told_origin(words):
            return "아, 제천은 네 고향이구나. 난 "+self.town+" 출신이야."
        if re.search(r"고향|출신|어디서\s*(?:왔|태어|자랐)|(?:서울|제천)\s*사람", words):
            return "나? 난 "+self.town+" 출신이야."
        if re.search(r"(?:네|니|너|넌)\s*(?:이름|누구)|너(?:가|는)?\s*누구", words) or any(n+"잖아" in words for n in self.aliases):
            return "나 "+self.name+"이야." if _final(self.name) else "나 "+self.name+"야."
        return ""
