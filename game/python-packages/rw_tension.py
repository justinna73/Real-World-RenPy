"""Save-local relationship signals. The caller applies each returned gain once."""
import re

import rw_persona as persona
import rw_storybook as book
import rw_en_ai as en


def _level(p):
    return max(0, min(6, p.get("tension", 0)))


def _roll(p, day):
    # Reloading a save must not reroll the same conversation.
    return (sum(map(ord, p.get("name", ""))) + 37 * day) % 100


def _change(p, delta, reason=""):
    value = max(0, min(6, _level(p) + delta))
    return dict(p, tension=value, tension_kind=(reason or p.get("tension_kind", "silence")) if value else "")


def _invites(text):
    # Only called for the nightly opener. Reading it is different from replying.
    if en.has_words(text) and not re.search(r"[가-힣]", text):
        return (not re.search(r"\b(?:good (?:night|dreams)|no need to reply|don't reply|sleep well)\b",en.norm(text))
                and bool(re.search(r"\?|\b(?:let me know|text me|call me|tell me|write back)\b", en.norm(text))))
    s = re.sub(r"\s+", "", text)
    if re.search(r"잘자|좋은꿈|푹쉬|나중에얘기해도|답(?:장)?(?:은|을)?(?:안해도|안줘도|없어도|필요없)|"
                 r"답(?:장)?(?:은|을)?하지마|맞지않냐고|겠냐고|왜이렇게.{0,7}지[?？]", s):
        return False
    return bool(re.search(r"[?？]|답(?:장)?해줘|연락줘|얘기하자|말해줘|들려줘|맞혀봐|뭐해$|어땠어$|괜찮아$", s))


# Persona order matches rw_persona.TYPES. Each version leaves room for a
# perfectly ordinary explanation and avoids claiming the message was read.
_MISS = (
    "별일 있는 건 아니지? 그냥, 물어본 게 좀 마음에 걸려서.",
    "그때 답이 없어서 조금 섭섭했어. 요즘 많이 바빠?",
    "나 혼자 신나서 보냈나 봐. 잠깐 수다 떨 수 있어?",
    "쓰다 지웠는데 그냥 물어볼게. 내가 한 말이 혹시 불편했어?",
    "답이 없으니까 말 걸기 조심스러워져. 언제가 편해?",
)
_COLD = (
    "아무렇지도 않은 척했는데 그 말 좀 서운했거든. 잠깐 얘기할래?",
    "그때 내 얘기 툭 넘긴 거, 좀 속상했어. 너는 어떻게 생각해?",
    "나 그때 웃고 넘기려고 했는데 잘 안 되더라. 내 얘기 좀 들어 줄래?",
    "그 말 자꾸 떠올라서 그래. 내가 뭘 잘못 알아들은 걸까?",
    "그때 하던 말 마저 못 했잖아. 나 조금 서운했어. 지금 얘기해도 돼?",
)
_UPSET = {
    "silence": ("물어보고 혼자 기다리는 게 꽤 속상하더라. 우린 언제 얘기하는 게 편할까?",
                "나도 답이 늦을 때 있어. 근데 자꾸 말이 끊기니까 먼저 말 걸기 겁나. 넌 어때?"),
    "cold": ("나한텐 꽤 중요한 얘기였어. 그렇게 웃어넘기지 말아 줄래?",
             "그때 말하다 멈춘 거 기억나? 네 말에 마음이 좀 상했어. 이유 들어 볼래?"),
}


def _kind(p):
    return "cold" if p.get("tension_kind") == "cold" else "silence"


def greet(p, day, default):
    """Return (updated person, opening text). Never call for gifts or game results."""
    level, kind = _level(p), _kind(p)
    text = default
    quiet = day <= p.get("tension_pause", 0)
    if quiet:
        text = "오늘은 여기까지만 할게. 편히 쉬어."
    elif _roll(p, day) < (0, 12, 32, 50, 65, 77, 84)[level]:
        if level >= 4 and day % 3 != 2:
            text = _UPSET[kind][day % 2]
        else:
            text = (_COLD if kind == "cold" else _MISS)[persona._index(p)]
        text = persona.style(p, text)
    waiting = day if _invites(text) and p.get("tension_finished") != day else 0
    return dict(p, tension_wait=waiting), text


def finish(p, day):
    """Charge at most one missed invitation per night, even after opening the app."""
    if p.get("tension_wait") != day or p.get("tension_finished") == day:
        return p
    return _change(dict(p, tension_wait=0, tension_finished=day), 1, _kind(p))


def met(p, day):
    """A kept date or an actual visit, never just a booking or a class scene."""
    return dict(p, date_day=day, talk_day=day, missed_questions=0)


def cancelled(p, day):
    """The map already charges for walking away. Do not charge again at bedtime."""
    return dict(p, cancel_day=day, missed_questions=0)


def nightly(p, day, planned=False):
    """Return (person, nonpositive warmth delta, fact) once per in-game night.

    Use actual pending questions, not unread badges, gifts or a count of stored
    messages. Old saves get a fresh grace period instead of retroactive losses.
    """
    if day <= p.get("checked_night", 0):
        return p, 0, ""
    missed = p.get("tension_wait") == day and p.get("tension_finished") != day
    p = dict(finish(p, day), checked_night=day)
    active = max(p.get("talk_day", 0), p.get("last_reply", 0), p.get("date_day", 0))
    if active == day:
        p["missed_questions"] = 0
    elif missed:
        p["missed_questions"] = min(3, p.get("missed_questions", 0) + 1)
    # A friend who has never dated the player cannot be asking for more dates.
    # Nor can a friend below the unlock threshold who cannot accept a date.
    expects_dates = p.get("dating") or (p.get("dates", 0) and p.get("bond", 0) >= 2)
    if expects_dates:
        p.setdefault("date_since", day)
    else:
        p.pop("date_since", None)
    if (p.get("cancel_day") == day or p.get("hurt_day") == day
            or day - p.get("neglect_day", -10) < 3 or p.get("warmth", 1) <= 0):
        return p, 0, ""
    last = max(p.get("date_day", 0), p.get("date_nudge", 0))
    if expects_dates and not planned and day - (last or p["date_since"]) >= (7 if p.get("dating") else 14):
        p["date_nudge"] = day
        fact = "한동안 둘이 따로 만나지 못해 아쉬워했다."
    elif missed and p.get("missed_questions", 0) >= 3:
        fact = "RINE으로 여러 번 안부를 물었지만 대답이 없어 서운해했다."
    else:
        return p, 0, ""
    return dict(p, neglect_day=day, missed_questions=0), -1, fact


# Only an explicit, standalone model field is evidence. A sad expression, a
# quoted line in memory, or concern about the player is not a negative verdict.
_SIGNAL = re.compile(r"^[\s*\[【]*반응\s*[:：]\s*(상처|보통|없음)[\s*.\]】]*$")
_META = re.compile(r"[\t *\[【]*반응\s*[:：][^\n]*")


def clean_signal(raw):
    """Strip even misplaced or malformed private fields before rendering a reply."""
    if en.enabled() and isinstance(raw,str):
        raw=re.sub(r"(?im)^[\t *\[【]*(?:reaction|verdict)\s*[:：][^\n]*", "",raw)
    return _META.sub("", raw).strip() if isinstance(raw, str) else raw


_SWEAR = re.compile(r"씨+발|시+발(?!점|역|차)|씨+팔|ㅆ?ㅅㅂ|ㅆㅂ|좆(?:같|까|나)|병신|ㅂㅅ|개새끼|개년|미친년|썅년")
_ORDER = re.compile(r"(?:^|넌|너|야|지금|걍|좀|그냥|진짜|당장|저리|제발|어나|발|새끼|놈|년)(?:닥쳐(?!오|와|올|서|도)|닥치고|꺼져(?!서|도|있)|꺼지라고)|"
                    r"입닥|입다물어|지랄하지마|엿먹어|꺼지셈|좆까")
_AIMED = re.compile(r"(?:너|네가|넌|니가|니년|^이런|^이)(?:진짜|정말|같은|는|야|완전|이|개)*(?:" + _SWEAR.pattern + ")")
_BARE = re.compile(r"(?:야|이|아|하|진짜)*(?:" + _SWEAR.pattern + r")+(?:아|야|너|년|새끼|ㅋ)*")
_TARGET = re.compile(r"(?:너(?:는|가|같은|따위|야|한테)?|네가|니가|넌|니년|야)[,!?…~]*"
                     r"(?:진짜|정말|너무|완전|좀|개|왜이렇게|존나|참|그냥|되게|더럽게)*"
                     r"(?:멍청|한심|역겨|재수없|못생|쓰레기|쓸모없|답답|짜증나|꼴보기싫|"
                     r"싸가지없|찐따|꺼져|미쳤|돌았|뇌없|병신|바보같|닥쳐|구제불능|싫어죽겠)")
_DISMISS = re.compile(r"^(?:야|아|아니|그래서|아진짜|진짜|뭐|그냥|하|좀)*"
                      r"(?:어쩌라고|알빠(?:야|노|냐|임|인가|아니야)|내알바냐|안물안궁|"
                      r"한심하다|꼴보기싫어|재수없어|개새끼야?|병신아?|멍청한년|미친년|지랄하네|"
                      r"네얘기듣기싫어|너랑말하기싫어|너따위가뭔데)(?:ㅋ|ㅎ|요|진짜|좀)*$")
_REPORTED = re.compile(r"라고(?:했|하|해|말|들)|라는말|라던데|라는데|라니|라며|"
                       r"욕(?:했|먹|들|하|한)|(?:이|가|한테|에게)나(?:한테|보고|더러)|"
                       r"부르지마|말하지마|아니야|아닌데|아니지|한거미안|해서미안")


def _abuse(words):
    """0 ordinary, 1 dismissive, 2 direct abuse. Be conservative about venting."""
    if en.has_words(words) and not re.search("[가-힣]", words):
        return en.abuse(words)
    s = re.sub(r"[\s,.!！?？…~\-]+", "", words)
    if not s or _REPORTED.search(s) or any(c in s for c in ('"', '“', '”', '‘', '’', "'")):
        return 0
    swears = _SWEAR.findall(s)
    if _ORDER.search(s) or swears and (_AIMED.search(s) or _BARE.fullmatch(s)):
        return 2
    if _TARGET.search(s) or _DISMISS.fullmatch(s) or len(swears) >= 2:
        return 1
    return 0


def hurt(written, raw=""):
    """Combine the speaker's judgment and an offline fallback, never add both."""
    if not written.strip():
        return False
    if _abuse(written):
        return True
    if not isinstance(raw, str) or "반응:" in written.replace(" ", "").replace("：", ":"):
        return False
    if en.enabled():
        if re.search(r"\b(?:reaction|verdict)\s*[:：]", written, re.I):
            return False
        raw=re.sub(r"(?im)^(?:reaction|verdict)\s*[:：]\s*hurt\s*$", "반응: 상처", raw)
    fields = [m[1] for line in raw.splitlines() if (m := _SIGNAL.fullmatch(line))]
    return fields == ["상처"] and bool(clean_signal(raw))


def hurt_reply(p, day):
    line = ("그렇게 말하면 나도 상처받아. 조금만 다르게 말해 줄래?",
            "나한테 그런 말은 안 했으면 좋겠어. 듣고 나니까 속상해.",
            "지금 그 말은 좀 심했어. 잠깐 쉬었다가 얘기하자.")
    return persona.style(p, line[(day + persona._index(p) + p.get("hurt_cost", 0)) % len(line)])


def exchange(p, day, written, bonus, chat_note, hurt):
    """Handle one delivered player turn. A hurt replaces the usual chat bonus."""
    if not written.strip():
        return p, bonus, chat_note
    if not hurt:
        return reply(p, day, written), bonus, chat_note
    spent = p.get("hurt_cost", 0) if p.get("hurt_day") == day else 0
    cost = min(3 - spent, max(1, _abuse(written)))
    p = dict(p, talk_day=day, missed_questions=0, tension_wait=0, hurt_day=day, hurt_cost=spent+cost)
    if cost <= 0:
        return p, 0, ""
    p = _change(p, cost, "cold")
    return p, -cost, "주인공의 거친 말에 마음이 상했다."


def _apology(words):
    if en.has_words(words) and not re.search("[가-힣]", words):
        return en.sorry(words)
    s = re.sub(r"\s+", "", words)
    return bool(re.search(r"미안|잘못했|사과할게|내탓|기다리게했|속상했겠|서운했겠", s)
                and not re.search(r"안미안|안잘못|미안(?:하지않|하긴뭘|할게없|해야지)|"
                                  r"(?:네가|너가|너도|넌)(?:나한테)?(?:잘못|미안)|뭐가미안", s))


def reply(p, day, words):
    """Successful user speech only. An emoji can acknowledge without fixing a hurt."""
    if not words.strip():
        return p
    p = dict(p, tension_wait=0, talk_day=day, missed_questions=0)
    if not _level(p):
        return p
    if _apology(words) and p.get("tension_apology") != day:
        return _change(dict(p, tension_apology=day, tension_reply=day), -4)
    if p.get("tension_reply") == day or not re.search(r"[가-힣A-Za-z]", words):
        return p
    if re.search(r"귀찮|알아서해|알빠|꺼져|뭐어쩌|유난|어쩌라고|싫어|미안|잘못", re.sub(r"\s+", "", words)):
        return p
    return _change(dict(p, tension_reply=day), -1)


def apology_answer(p, words):
    """Offline acknowledgement, before reply() updates the saved state."""
    if not _level(p) or not _apology(words):
        return ""
    if _level(p) > 4:
        return "말해 줘서 고마워. 아직은 좀 속상해. 조금만 천천히 얘기하자."
    if _kind(p) == "cold":
        return "응. 그 말 듣고 싶었어. 아까 하다 만 얘기 마저 해도 돼?"
    return "괜찮아. 무슨 일 생긴 건가 했어. 네 얘기 들으니까 마음이 놓여."


def choice(p, day, tone):
    """An event's ending is distinct from the one nightly check."""
    if tone not in ("다가가기", "밀어내기", "love") or p.get("tension_choice") == day:
        return p
    p = dict(p, tension_choice=day)
    return _change(p, 2, "cold") if tone == "밀어내기" else _change(p, -2)


def cue(p):
    """Private, single-person prompt only. Do not include in group scenes."""
    if not _level(p):
        return ""
    cause = ("네가 진지하게 한 말을 상대가 가볍게 넘겨" if _kind(p) == "cold" else
             "네 질문에 대답이 오지 않아")
    mood = "조금 서운하다." if _level(p) < 3 else "마음이 상해 먼저 말을 꺼내기가 어렵다."
    return cause + " " + mood + " 답을 재촉하거나 이유를 단정하지 않는다. 사과하면 들은 뒤 마음이 풀리는 만큼만 표현한다."


def school(cast, day):
    """Choose at most one enrolled student on a school day, independent of RINE."""
    import rw_days
    if day < 2 or rw_days.free_day(day) or day >= rw_days.SUMMER_START:
        return None
    candidates = []
    for slot, p in enumerate(cast):
        if not book.enrolled(p) or day - p.get("tension_school", -10) < 5:
            continue
        amount, roll = _level(p), _roll(p, day)
        if (roll + 17) % 100 < (0, 0, 0, 24, 48, 67, 87)[amount]:
            candidates.append((amount, roll, slot))
    return max(candidates)[2] if candidates else None


_OPEN = (
    "잠깐! 지금 바쁘면 말고. 나 아까부터 여길 세 번이나 왔다 갔다 했거든.",
    "잠깐 얘기할래? 여기면 다른 애들한텐 안 들릴 거야.",
    "나 원래 너 보면 할 얘기가 막 생각나잖아. 오늘은 한마디가 좀 어렵네.",
    "있지, 나 혼자 자꾸 생각하다 보니 무슨 뜻이었는지 더 모르겠어.",
    "저기, 잠깐 괜찮아? 수업 시작하기 전까지만 얘기하고 싶어서.",
)


def _rows(p, parts):
    return [("classroom", actor, persona.style(p, text) if actor.startswith("F") else text)
            for actor, text in parts]


def encounter(p, day):
    """The caller keeps only this student visible until resolve()."""
    cold = _kind(p) == "cold"
    who = p["name"]
    entry = ("쉬는 시간, 교실 뒷문에 낯익은 얼굴이 보였다. " + who + ". 내 쪽을 향해 조심스럽게 손을 들었다."
             if book.visit(p) else "쉬는 시간에 자리에서 일어나다가 " + who + " 쪽을 봤다. 뒷문 옆에서 작은 손짓이 돌아왔다.")
    lines = [
        ("N", entry), ("F:당황", _OPEN[persona._index(p)]), ("P", "응. 들을게."),
        ("N", ("복도에서 뛰어가는 발소리가 멀어졌다. 우리는 뒷문 옆 벽에 나란히 기댔다.",
               "교실 앞문으로 아이들이 빠져나갔다. 뒷문에 남은 건 우리 둘뿐이었다.")[day % 2]),
        ("F:화남" if _level(p) >= 5 else "F:토라짐",
         "그때 넌 그냥 툭 넘겼잖아. 나는 말 꺼내기까지 한참 걸렸는데." if cold else
         "내가 뭐 물어보고 나면 대화가 거기서 뚝 끊기잖아. 난 그게 좀 속상해."),
        ("F:슬픔", "생각이 다른 건 괜찮아. 내가 왜 그런 말 했는지 한 번만 물어봐 줬으면 했어." if cold else
         "바로 답하라는 건 아니야. 혹시 내가 불편한데 계속 말 거는 건가 싶어서."),
    ]
    options = [
        ("sorry", "네 말을 너무 쉽게 넘겼어. 미안해." if cold else "기다리게 해서 미안해. 네가 불편한 건 아냐."),
        ("listen", "그때 하려던 말, 지금 들어도 될까?" if cold else "네가 제일 신경 쓰였던 게 뭐야?"),
        ("space", "나도 생각을 좀 정리하고 싶어. 잠깐만 시간을 줘."),
    ]
    return _rows(p, lines), options


def resolve(p, day, key):
    """Return person, chosen scene and a single private fact for rw_bond."""
    options = dict(encounter(p, day)[1])
    cold = _kind(p) == "cold"
    p = dict(p, tension_school=day, tension_wait=0)
    if key == "sorry":
        p = _change(p, -6)
        lines = [("F:놀람", "…응. 나 이 말 듣고 싶었나 봐."),
                 ("N", "한참 동안 비틀고 있던 교복 소매가 펴졌다. 그러고 보니 나도 주먹을 꼭 쥐고 있었다."),
                 ("F:미소", "나도 애써 괜찮은 척하지 않고 서운하면 말할게." if cold else
                  "나도 혼자 결론부터 내리지 않을게. 바쁠 땐 천천히 보내도 돼.")]
        fact = "교실 뒷문에서 말을 가볍게 넘긴 일을 사과하고 화해했다." if cold else "답이 없어 서운했던 마음을 듣고 교실 뒷문에서 화해했다."
    elif key == "listen":
        p = _change(p, -3)
        lines = [("F:슬픔", "너한테 말한 걸 괜히 후회하게 되더라. 그런 기분이 싫었어." if cold else
                  "뭘 잘못 보냈나 싶어서 내가 쓴 말만 몇 번씩 다시 봤거든."),
                 ("P", "그런 줄은 몰랐어. 말해 줘서 고마워."),
                 ("F:기본", "응. 오늘은 여기까지만 할래. 그래도 말하고 나니까 좀 낫다.")]
        fact = "교실에서 서운했던 이유를 차분히 듣고 서로 조금 편해졌다."
    else:
        key = "space"
        p = dict(p, tension_pause=day)
        lines = [("F:기본", "알겠어. 지금 바로 말하기 어려울 수도 있지."),
                 ("N", "한 걸음 물러난 그 애가 내가 지나갈 자리를 내줬다."),
                 ("F:기본", "나도 좀 생각해 볼게. 얘기할 마음이 들면 그때 말해 줘.")]
        fact = "교실에서 서로 생각할 시간이 필요하다는 말을 받아들였다."
    return p, _rows(p, [("P", options[key])] + lines), fact
