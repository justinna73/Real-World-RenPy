"""School-day RINE promises share the ordinary class scene, not a map slot."""
import re

import rw_days as days
import rw_life as life
import rw_plans as plans
import rw_storybook as book
import rw_en_ai as en


# Old map messages have no origin flag. Preserve the exact pin wording even
# when reading an old thread whose pin was sent just after midnight.
_PIN = re.compile(r"(?:오늘|내일)하늘고등학교에서만날래[?？]")
_CAMPUS = re.compile(r"하늘고|학교|교실|교문|우리반|너희반|너네반|등교|등굣길|조회전|수업전|내일(?:은|도)?아침")
_OUTING = re.compile(
    r"방과후|하교|하굣길|종례|야자|끝나|끝난|마치고|마친|마치면|"
    r"(?:학교|수업|학원|수강|동아리)후(?!문)|점심|오후|저녁|밤에|낮에|"
    r"데이트|놀자|놀래|놀러|산책|이따|오늘|지금|어제|모레|다음주|주말|요일|"
    r"\d+일|다른학교|초등학교|중학교|대학교"
)
_PROPOSAL = re.compile(
    r"보자|보쟈|볼까|볼래|만나자|만날래|만날까|만나면안돼[?？]|"
    r"(?:만나|봐|보자고|보자구|보자용|보지)(?:요)?(?:[!?.~！？…ㅋㅎㅠㅜ]|$)|"
    r"(?:같이등교|등교같이)(?:하자|할래|할까)|같이(?:학교)?가자"
)
_REFUSAL = re.compile(r"취소|말자|말고|지마|안만|안볼|못만|못가|못볼|싫|안될|미루")
_SHORT = re.compile(r"(?:내일)?(?:아침)?(?:하늘고(?:등학교)?|학교|교문|교실|우리반|아침)(?:에서|서|에)?[!?.~！？…ㅋㅎ]*")


def target(p, words, day, night, spot=None, pin=None):
    """Return the next school morning, or None to keep normal invitation logic.

    Both daytime RINE (after class) and night RINE refer to the next game
    morning. A post-midnight message still belongs to the previous game day.
    """
    if pin or spot not in (None,"school","classroom") or not book.enrolled(p):
        return None
    if en.has_words(words) and not re.search("[가-힣]", words):
        if plans.timing(words) or not en.school_proposal(words):
            return None
        words=("내일" if en.tomorrow(words) else "")+"학교에서 보자"
    s = re.sub(r"\s+", "", words)
    if not _CAMPUS.search(s) or _OUTING.search(s) or plans.timing(s):
        return None
    if pin is None and _PIN.fullmatch(s):
        return None
    if life.cancel_invite(s) or _REFUSAL.search(s):
        return None
    if not (_PROPOSAL.search(s) or _SHORT.fullmatch(s)):
        return None
    # An unrecognized verb may have hidden the actual destination from
    # invite_text, e.g. "내일 아침 공원에서 봐".
    if any(alias in s for place,aliases in life.PLACES_IN_TEXT.items()
           if place!="school" for alias in aliases):
        return None
    for when in range(day+1,days.LAST_DAY+1):
        if not days.free_day(when):
            return when
        if "내일" in s:
            break
    return None


def schedule(p,on_day):
    """Store only one date on the friend so reordering the roster stays safe."""
    return dict(p,school_meet_day=on_day)


_SCHOOL = re.compile(r"하늘고|학교|교실|교문|우리반|너희반|너네반|등교|등굣길|교시|조회|수업|쉬는시간|점심시간|급식실|내일(?:은|도)?아침")
_PUBLIC = re.compile(r"공개|전교생|(?:사람|모두|다들|애들|친구들|반아이들|반전체)(?:들|이|이있는|보는|다보는)?앞|다보는(?:데|곳)")
_PRIVATE = re.compile(
    r"우리끼리|둘이서만|둘만|둘이(?:서|먼저|얘기|보자)|단둘|따로(?:만나|보자|얘기|이야기)|"
    r"조용한(?:데|곳)|사람없는|비밀로|아무도모르게|"
    r"(?:공개|앞에서|사람많|애들앞).{0,16}(?:부끄|부담|불편|창피|민망|싫|말고|안돼|하지마)"
)
_CONFESS = re.compile(r"고백|프[러로]포즈|사귀자고|좋아한다고")
_WILL = re.compile(r"하자|하고싶|하려|할(?:게|거|꺼|까|래|생각|건|테|예정|라고)|하겠|해볼|해보고싶|해도돼|하기로|말할|말해볼")
_TOPICS = (
    ("study", re.compile(r"(?:공부|수학|문제|숙제|과제|시험|복습|영어|발표|과학|국어|한국사|사회문제).{0,16}"
                         r"(?:하자|도와|가르쳐|알려|설명해|같이해|할래|할까|풀자|풀래|풀까|풀이해|풀어|보여줘|봐줘)")),
    ("item", re.compile(r"빌려(?:주|줄|줘)|돌려(?:주|줄|줘)|갖다줄|가져(?:다|와|올|갈)|챙겨(?:와|올|갈)|"
                        r"건네줄|건넬|전해줄|줄게있|(?:선물|편지|공책|노트|책|우산|간식|도시락|초콜릿).{0,8}(?:줄게|줄까|줘|주려고|주고싶)")),
    ("walk", re.compile(r"(?:같이|함께).{0,7}(?:등교|학교가|학교에가|걸어가|들어가|가자|갈래|갈까)|"
                        r"등교같이|등[굣교]길.{0,6}(?:만나|보자|기다)|교문.{0,8}기다릴게|데리러갈게")),
    ("talk", re.compile(r"할(?:말|얘기|이야기)(?:이|가|좀|하나)?있|"
                        r"(?:얘기|이야기|대화|상의|사과|해명)(?:를|는|나|좀|먼저|다시){0,2}(?:하자|할|해보|하고싶|하려)|"
                        r"말해줄게|비밀.{0,5}알려줄|잠깐시간(?:좀)?내줘")),
)
_WHEN = (
    ("오전 수업 직후", re.compile(r"오전(?:수업|마지막교시)(?:시간)?(?:이|을)?(?:다|모두|전부)?(?:끝|마치|마친|직후|후|다음)")),
    ("첫 수업 직후", re.compile(r"(?:첫(?:번째)?(?:수업|시간|교시)|1교시|일교시)(?:이|가|을)?(?:끝|마치|직후|후|다음)")),
    ("점심시간", re.compile(r"점심|급식시간")),
    ("쉬는 시간", re.compile(r"쉬는시간|쉬는종|수업사이|[2-4]교시(?:가)?끝")),
    ("등굣길", re.compile(r"등[굣교]길|등교할때|등교하면서|학교가는길")),
    ("등교 직후", re.compile(r"아침|등교(?:하자마자|직후|하고|해서)|조회전|수업전|학교(?:에)?오면")),
)
_LATE = re.compile(r"오후|방과후|하교|하굣길|저녁|종례|야자|밤에|학교(?:가|를)?(?:끝|마치|마친|후(?!문))")
_CLASS_END = re.compile(r"수업(?:시간)?(?:이|을|다)?(?:끝|마치|마친|후)")
_OTHER = re.compile(
    r"어제|옛날|지난번|아까봤|친구가|다른(?:애|사람)(?!들)|친구(?:한테|에게|랑)|걔(?:가|한테)|"
    r"(?:선배|후배|누군가|동생)(?:가|이|한테)|누가|고백한대|고백했|줘서고마|영화|드라마|게임|오X워치|장난으로|만약"
)
_CANCEL = re.compile(
    r"취소(?:할|하자|해|$|[!?.~])|없던(?:일|걸|거)|안(?:할게|할래|할거|하기로|하자|하는걸)|"
    r"하지(?:마|말|않을)|그만두|미루자|다음에(?:하자|보자|만나)|나중에하자|못(?:가|만나|하겠)|"
    r"농담이었|장난이었|잊어줘|철회|다음에할게|그만할게|거절할게"
)
_SHIFT = re.compile(r"말고|대신|바꾸|바꿔|그럼|그러면|아까|약속|그거|그때|이따가|시간은")


def _topic(s):
    if _CONFESS.search(s) and _WILL.search(s):
        return "public" if _PUBLIC.search(s) else "confession"
    return next((topic for topic,pattern in _TOPICS if pattern.search(s)), "")


def _turns(p,day):
    # The first field is the game day, even for 00:01–03:00 messages whose
    # optional calendar stamp already shows tomorrow. Older saves omit it.
    first=day-1
    while first>1 and days.free_day(first):
        first-=1
    recent=life.thread({"messages":p.get("messages",())[-48:]})
    for pos,record in enumerate(recent):
        sent,mine,text=record[:3]
        if mine and first<=sent<day:
            pair=[("P",text[:140])]
            if pos+1<len(recent) and recent[pos+1][0]==sent and not recent[pos+1][1]:
                pair.append(("F",recent[pos+1][2][:140]))
            yield sent,pair


def thread(p,day):
    """The player's pending school intention and the friend's own boundaries.

    One bounded excerpt is derived from this contact's log only. An intention
    to confess does not imply the other person agreed, or change dating state.
    """
    if (not 2<=day<=days.LAST_DAY or days.free_day(day) or not book.enrolled(p)
            or p.get("school_thread_done")==day):
        return {}
    current={}
    anchor=[]
    for sent,pair in _turns(p,day):
        s=re.sub(r"\s+","",pair[0][1])
        reply=re.sub(r"\s+","",pair[1][1]) if len(pair)>1 else ""
        if en.has_words(pair[0][1]) and not re.search("[가-힣]", s):
            if en.timing(pair[0][1]) or en.location(pair[0][1]) not in ("school",None):
                continue
            s=en.school_words(pair[0][1])
        if reply and en.has_words(reply) and not re.search("[가-힣]",reply):
            reply=en.school_words(pair[1][1])
        previous,anchor=anchor,[]
        # Never promote anecdotes, games, or other people's plans to a promise.
        if _OTHER.search(s):
            continue
        if _CANCEL.search(s) or life.cancel_invite(s):
            current={}
            continue
        # "오후 말고 오전 수업 직후" names a replacement time, not both.
        changed=s.rsplit("말고",1)[-1]
        when=next((label for label,pattern in _WHEN if pattern.search(changed)),"")
        weekday=re.search(r"([월화수목금토일])요일",changed)
        kind=_topic(s)
        if (("내일" in changed and sent+1!=day)
                or (weekday and weekday[0] not in days.display_date(day))
                or re.search(r"오늘|지금|모레|다음주|주말|다른학교|중학교|초등학교|대학교",changed)
                or plans.timing(changed) or _PIN.fullmatch(s)
                or _LATE.search(changed)
                or (_CLASS_END.search(changed) and when not in ("오전 수업 직후","첫 수업 직후"))
                or any(a in changed for place,names in life.PLACES_IN_TEXT.items() if place!="school" for a in names)):
            if current and (kind==current["kind"] or
                            ((_SHIFT.search(s) or _LATE.search(s) or plans.timing(s))
                             and (_WILL.search(s) or _PROPOSAL.search(s)))):
                current={}
            continue
        campus=bool(_SCHOOL.search(s))
        if kind=="walk" and when=="등교 직후":
            when="등굣길"
        accepted=current.get("private") and kind=="talk" and _PRIVATE.search(s)
        if accepted:
            # Accepting a request to talk privately supersedes a public plan.
            previous=current["lines"]
            when=when or current["when"]
        if not kind and current and (when or _PRIVATE.search(s)) and (_SHIFT.search(s) or _WILL.search(s) or _PROPOSAL.search(s)):
            kind=current["kind"]
        if not kind:
            if campus and (_PROPOSAL.search(s) or _SHORT.fullmatch(s)):
                anchor=pair
            continue
        linked=current and (kind==current["kind"] or {kind,current["kind"]}<={"public","confession"})
        if not (campus or previous or linked):
            continue
        private=bool(_PRIVATE.search(reply) or accepted)
        if _CANCEL.search(reply) and not private:
            current={}
            continue
        if linked:
            if current["kind"]=="public":
                kind="public"
            private=private or current["private"]
            when=when or current["when"]
            previous=current["lines"]
        current=dict(kind=kind,when=when or ("등굣길" if kind=="walk" else "등교 직후"),
                     private=private,lines=(previous+pair)[-6:])
    return current


def answer(p,day):
    """Use the same pending topic as the next class when playing offline."""
    topic=thread(p,day)
    lines={
        "public": "애들 앞에선 좀 부끄러워. 우리 둘이 먼저 얘기할까?",
        "confession": "그 얘긴 우리 둘이 있을 때 해 줘. 기다릴게.",
        "study": "응, 나도 막힌 데 표시해 갈게. 그때 같이 풀어 보자.",
        "walk": "응, 교문 앞에서 기다릴게. 같이 들어가자!",
        "item": "응, 그때 보자. 나도 잊지 않고 있을게.",
        "talk": "그때 우리 둘이 얘기하자. 나도 할 말 있어.",
    }
    return life.persona.style(p,lines.get(topic.get("kind"), "응, 학교에서 보자!"))


def due(cast,day):
    if not 2<=day<=days.LAST_DAY or days.free_day(day):
        return []
    return [i for i,p in enumerate(cast)
            if (p.get("school_meet_day")==day and book.enrolled(p)) or thread(p,day)]


def fulfill(p,day):
    if day is None:
        return p
    pending=thread(p,day)
    if p.get("school_meet_day")!=day and not pending:
        return p
    updated=dict(p)
    if p.get("school_meet_day")==day:
        del updated["school_meet_day"]
    if pending:
        updated["school_thread_done"]=day
    return updated


def migrate(cast,plan,day,night,before_class=True):
    """Convert only a recent, untimed school greeting from the old planner.

    Inspect the player's original words. A generated confirmation contains a
    time even when the player supplied none. Never rewrite the message log.
    """
    if not plan or plan.get("place")!="school" or plan.get("day") not in (day,day+1):
        return cast,plan
    slot=plan.get("slot")
    if type(slot) is not int or not 0<=slot<len(cast):
        return cast,plan
    p=cast[slot]
    booked=plan["day"]
    if (not book.enrolled(p) or p.get("school_meet_day") or
            plan.get("time")!=plans.default(days.free_day(booked))):
        return cast,plan
    recent=p.get("messages",())[-12:]
    for index in range(len(recent)-1,-1,-1):
        record=recent[index]
        sent,mine,words=record[:3]
        if not mine:
            continue
        if sent not in (booked-1,booked) or sent>day:
            break
        spot=life.invite_text(words)
        if not spot:
            if plans.timing(words) or life.cancel_invite(words) or life.wants_invite(words):
                break
            continue
        # Only the old school parser could have produced this particular
        # plan. Explicit times, other destinations and map pins stay intact.
        when=target(p,words,sent,night,spot)
        if when is None or when<day or ("내일" in words and booked!=sent+1):
            break
        # The previous planner kept the chosen hour when a location was
        # repeated. A later "학교에서 보자" can confirm an explicit booking.
        if any(r[0]==sent and r[1] and
               (plans.timing(r[2]) or _PIN.fullmatch(re.sub(r"\s+","",r[2])))
               for r in recent[:index]):
            break
        if when==day and (night or not before_class):
            # The original school morning has already passed. Retire the
            # erroneous afternoon appointment without adding a new one.
            return cast,None
        updated=list(cast)
        updated[slot]=schedule(p,when)
        return updated,None
    return cast,plan
