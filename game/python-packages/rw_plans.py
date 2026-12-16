"""Interpret RINE meeting times using the next playable day's school hours."""
import re
import rw_en_ai as en


def plan_day(day, night, words, previous):
    implicit = en.tomorrow(previous) and en.where_question(previous) and "오늘" not in words
    if en.has_words(words) and re.search(r"\b(?:now|today)\b", words, re.I):
        implicit=False
    return day + int(night or en.tomorrow(words) or implicit)


def specified_day(words):
    return (any(t in words for t in ("지금","오늘","내일"))
            or en.has_words(words) and bool(re.search(r"\b(?:now|today|tomorrow|tmr|tmrw)\b", words, re.I)))


def morning(words):
    return (any(t in words for t in ("아침","등교","교실"))
            or en.has_words(words) and bool(re.search(r"\b(?:morning|before class|homeroom|classroom)\b", words, re.I)))

_TIME = re.compile(r"(오전|오후|저녁|아침|낮)?\s*(?<!\d)(\d{1,2}|열한|열두|한|두|세|네|다섯|여섯|일곱|여덟|아홉|열)\s*(?:시\s*(반|\d{1,2}분)?|:([0-5]\d))")
_HOUR = "영 한 두 세 네 다섯 여섯 일곱 여덟 아홉 열 열한 열두".split()

def default(free):
    return "오전 11시" if free else "오후 4시"

def evening(plan):
    """A late outing changes the light, without starting the bedtime clock."""
    match = _TIME.search(plan.get("time") or "")
    if not match:
        return False
    period, hour = match.group(1, 2)
    hour = int(hour) if hour.isdigit() else _HOUR.index(hour)
    if period in ("오후", "저녁"):
        hour = 12 + hour % 12
    return hour >= 19


def pin_text(night, previous, place):
    tomorrow = night or (en.tomorrow(previous) and en.where_question(previous))
    return ("내일 " if tomorrow else "오늘 ") + place + "에서 만날래?"


def timing(text):
    if en.enabled() and en.timing(text):
        return True
    return bool(_TIME.search(text) or re.search(r"몇\s*시|시간.{0,4}(정하|정할|바꾸|잡을|언제)",text))

def ask_time(text,free):
    if en.enabled() and not re.search("[가-힣]",text):
        text=en.clock(text)
    _, changed, replacement = text.rpartition("말고")
    if changed and _TIME.search(replacement):
        text=replacement
    found=_TIME.search(text)
    if not found or re.search(r"취소|안\s*돼|못\s*(가|만나)|말고",text):
        return None
    period,hour,mins,clock_mins=found.groups()
    hour=int(hour) if hour.isdigit() else _HOUR.index(hour)
    if period in ("아침","오전") and hour==12:
        hour=0
    if hour<12 and (period in ("오후","저녁","낮") or (not period and 1<=hour<=8)):
        hour+=12
    minutes=int(clock_mins or (30 if mins=="반" else (mins or "0").rstrip("분")))
    if not (9 if free else 16)<=hour<21 or minutes>=60:
        return None
    return ("오후 " if hour>=12 else "오전 ")+str(hour%12 or 12)+"시"+(" 반" if minutes==30 else " "+str(minutes)+"분" if minutes else "")


def invitation(p, words, day, night, previous, spot, pin=False):
    """Resolve the activity before falling back to a location-only plan.

    The pending question belongs to one contact. It is recoverable from the
    last exchange after a reload and never shared with another conversation.
    """
    import rw_life as life
    import rw_date_intent as purpose
    import rw_school_meet as school
    import rw_days as days
    s = re.sub(r"\s+","",words)
    active = not life.cancel_invite(words) and not re.search(
        r'다음주|어제|모레|싫어|말자|아니야|안할|안해|못해|하지마',s)
    # Messages about something promised at school get their own turn to
    # respond. The ordinary invitation handler must not book a map visit.
    if active and not pin and day<days.LAST_DAY and not days.free_day(day+1):
        candidate = dict(p,messages=p.get("messages",[])[-8:]+[(day,True,words)])
        topic = school.thread(candidate,day+1)
        if topic and topic["lines"][-1]==("P",words) and spot in (None,"school","classroom"):
            return None,"",True
    if not active:
        return spot,"",False
    context = ""
    history = p.get("messages",())
    if (en.where_question(previous) and len(history)>=2 and
            history[-2][1] and history[-2][0]==day):
        context = history[-2][2]
    # A map pin has a place name only. It never supplies an activity itself.
    intent = purpose.infer(context) if pin else purpose.infer(words,context)
    if intent and not spot:
        spot = life.invite_text(("내일"+words if night else words.replace("오늘","내일").replace("지금","내일"))+" 만나자")
    return spot,intent,False


def proposed_activity(intent):
    if intent.endswith("공부"):
        subject = intent[:-2].strip()
        if subject=="숙제":
            return "좋아, 같이 숙제하자. 어디서 만날까?"
        return "좋아, "+(subject+" " if subject and subject!="같이" else "")+"같이 공부하자. 어디서 만날까?"
    return "좋아! 어디서 만날까?"


def meeting_purpose(plan, person):
    """Restore an old study invitation only if it points to this outing."""
    if "intent" in plan:
        return plan["intent"]
    import rw_life as life
    import rw_date_intent as purpose
    for record in reversed(person.get("messages",())[-12:]):
        sent,mine,words = record[:3]
        if sent < plan["day"]-1:
            break
        if mine and (sent==plan["day"] or sent+1==plan["day"]):
            if life.cancel_invite(words):
                break
            if life.invite_text(words+" 만나자")==plan["place"]:
                return purpose.infer(words)
    return ""
