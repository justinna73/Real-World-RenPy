"""Stable student facts and short scene directions for Real World."""
import re
from pathlib import Path

# The writer can edit these rows in the same Markdown file as the examples.
# Ren'Py uses its file API for packed games. Unit tests load the source file.
KINDS = ("공통", "인물", "학교", "첫만남", "외출", "데이트", "RINE", "분기", "직접")
_rules = {}


def configure(markdown):
    global _rules
    table = {}
    for line in markdown.splitlines():
        parts = [s.strip() for s in line.strip().strip("|").split("|")]
        if len(parts)==2 and parts[0] in KINDS and parts[1]:
            table[parts[0]] = parts[1][:140]
    _rules = table


def direction(kind):
    if not _rules:
        try:
            configure((Path(__file__).resolve().parents[1]/"story_cookbook.md").read_text(encoding="utf-8-sig"))
        except OSError:
            return ""
    return " ".join(_rules.get(k, "") for k in ("공통", kind)).strip()


CLUBS = {
    "방송부": ("짧은 점심 방송을 직접 진행하고 싶다", "학생 사연에서 이름을 빼도 누구인지 티 나지 않는지 확인하러 왔다"),
    "도서부": ("점심에 혼자 읽기 좋은 책을 모으고 있다", "반별 추천 도서 쪽지를 받으러 왔다"),
    "사진부": ("사진 찍히기 싫은 친구도 편한 단체 사진을 찍고 싶다", "학급 사진을 게시해도 되는지 물으러 왔다"),
    "신문부": ("휴대폰으로도 끝까지 읽히는 기사를 쓰고 싶다", "교내 신문에 실을 짧은 인터뷰를 하러 왔다"),
    "체육부": ("운동이 서툰 친구도 뛸 수 있는 종목을 찾는다", "반 대항전에서 바꾸고 싶은 규칙을 물으러 왔다"),
    "미술부": ("학생들이 걸음을 멈추는 그림을 그리고 싶다", "복도에 붙일 포스터 두 장을 들고 의견을 구하러 왔다"),
}
ROOM = "1학년 3반"
_ROOM = re.compile(r"([123])\s*학년\s*(\d{1,2})\s*반")
_GRADE = re.compile(r"(?<!\d)(?:고(?:등학교)?\s*)?([123])\s*학년|고\s*([123])(?!\d)")
_OTHER = re.compile(r"다른\s*(?:고등)?학교|타교|하늘고(?:등학교)?\s*(?:출신|옆|근처|맞은편|가\s*아닌|가\s*아니|에서\s*전학)")


def enrolled(p):
    if not p:
        return False
    if p.get("jiwoo") or p.get("name")=="서지우":
        return True
    if "same_school" in p:
        return p["same_school"] is True
    bio = p.get("bio") or ""
    return "하늘고" in bio and not _OTHER.search(bio)


def grade(p):
    """Prefer a real senior homeroom over a stale default first-year label."""
    if not p or p.get("jiwoo") or p.get("name")=="서지우":
        return 1
    room=_GRADE.search(p.get("homeroom") or "")
    if room and int(room[1] or room[2])>1:
        return int(room[1] or room[2])
    # Some early saves had only an age and a biography, or 1-3 on every
    # student. The generator has always drawn 16-year-olds and 17-year-olds.
    bio=p.get("bio") or ""
    saved=_ROOM.search(bio)
    if not room and saved and int(saved[1])>1:
        return int(saved[1])
    label=re.search(r"(?:^|[.。]\s*|하늘고(?:등학교)?\s*|고등학교\s*)(?:고\s*)?([23])(?:\s*학년|(?=\s*학생))",bio)
    if label:
        return int(label[1])
    return 2 if p.get("age") in (17,"17") else 1


def room(p, rng=None):
    if p.get("jiwoo") or p.get("name")=="서지우":
        return ROOM
    year=grade(p)
    match=_ROOM.search(p.get("homeroom") or "") or _ROOM.search(p.get("bio") or "")
    if match and 1<=int(match[2])<=99:
        return f"{year}학년 {int(match[2])}반"
    choices=[f"{year}학년 {n}반" for n in range(1,9) if n!=3 or year!=1]
    seed=sum((k+1)*ord(c) for k,c in enumerate(p.get("name","")))
    return rng.choice(choices) if rng else choices[seed%len(choices)]


def school_rule(p):
    """Shared grounding for story, RINE and profile requests."""
    if not p:
        return ""
    facts=" 주인공은 하늘고 1학년 3반 남학생. "+p.get("name","친구")+" 학생은 "
    if not enrolled(p):
        return facts+"다른 학교 "+room(p)+" 여학생이다. 두 사람은 같은 학교나 같은 반이 아니다."
    facts+="하늘고 "+room(p)+" 여학생이다."
    if visit(p):
        return facts+(" 주인공보다 학년이 높은 선배다." if grade(p)>1 else " 같은 학년 다른 반이다.")+(
            " 교내에서는 등하교·휴식·동아리·약속 등 만날 이유가 있을 때만 마주친다. 같은 반 수업·자리·짝·담임을 공유하지 않는다.")
    return facts+" 같은 반이다."


_CLASSMATES = re.compile(
    r"(?:우리(?:둘|두사람)?(?:는|가|도|같이)?|너(?:와|랑|하고|도|랑나는)|너랑나|둘이|주인공과|나랑|나와)?"
    r"같은반(?:친구|짝|이|인|맞|이야|에서|이라|으로|에앉)|"
    r"(?:오늘도|내|네|우리반|다시|우린|너랑|나랑|너는|넌)(?:바로)?(?:짝꿍|옆자리(?:에앉|친구|야|지|고|였))|"
    r"(?:같이|함께)(?:수업(?:을)?듣|수업을받|같은수업)|"
    r"(?:우린|우리는|우리가|너랑|나랑|너와|나와)(?:서로)?(?:짝꿍|같은담임|한반이)")
_DENIAL = re.compile(r"같은반(?:은|이|도|친구가)?아니|같은반이었으면|같은반이면|짝꿍이아니")


def conflict(p,text):
    """Reject first-person contradictions, not visits to someone else's room."""
    if not p or not isinstance(text,str):
        return False
    own=room(p)
    year=grade(p)
    guest=not enrolled(p) or own!=ROOM
    for line in re.split(r"[.!?。！？\n]",text):
        line=re.sub(r"\s+","",line)
        if guest and _CLASSMATES.search(line) and not _DENIAL.search(line):
            return True
        if year>1 and re.search(r"(?:우리둘|우린|우리(?:는|가)|나랑|너랑)(?:은|는|도|다|둘다)?(?:동급생|같은학년|둘다1학년|동갑)",line):
            return True
        if re.search(r"^(?:나는|난|내가|저는|전)(?:하늘고)?(?:[123]학년(?:\d+반)?)?남학생",line):
            return True
        name=re.escape(p.get("name") or "친구본인")
        claim=re.search(r"(?:^|[:：·])(?:나는|난|나도|내가|저는|저도|전|"+name+r"(?:이|가|는|은))(?:올해|이제)?(?:하늘고(?:등학교)?)?(?=고[123]|[123]학년)(?:고)?([123])(?:학년)?(?:(\d+)반)?(?=학생|여학생|이야|이니까|야|이고|인데|이에요|이라|$)",line)
        if claim and (int(claim[1])!=year or claim[2] and own!=f"{year}학년 {int(claim[2])}반"):
            return True
        age=re.match(r"(?:나는|난|내가|저는|전)(?:올해|이제)?(?:만)?(1[5678])(?:세|살)",line)
        if age and p.get("age") and str(p["age"])!=age[1]:
            return True
    return False


def enroll(p, rng=None, others=()):
    """Fill gaps once. Loading the same old save never rerolls a school or club."""
    if p.get("jiwoo") or p.get("name")=="서지우":
        return dict(p, age=16, same_school=True, homeroom=ROOM, club=p.get("club",""))
    bio = p.get("bio") or ""
    seed = sum((k+1)*ord(c) for k,c in enumerate(p["name"]))
    canonical = room(p,rng)
    club = p.get("club") or next((name for name in CLUBS if name in bio), "")
    if not club:
        # Preserve a pre-existing club named in older, freeform biographies.
        match = re.search(r"([가-힣]{2,6}부)(?:원|에서|에 | 소속| 활동|에선)",bio)
        if match:
            club=match[1]
        else:
            pool=[c for c in CLUBS if all(c!=other.get("club") for other in others)] or list(CLUBS)
            club=rng.choice(pool) if rng else pool[seed%len(pool)]
    updated=dict(p,same_school=enrolled(p),homeroom=canonical,club=club)
    if bio and enrolled(p):
        # Correct a legacy school introduction without deleting personal history.
        bio=re.sub(r"(^\s*|하늘고(?:등학교)?\s*)[123]\s*학년(?:\s*\d{1,2}\s*반)?",
                   lambda m:m[1]+canonical,bio)
        if visit(updated):
            bio=re.sub(r"(?:주인공(?:과|의|이랑)\s*)?같은\s*반\s*(?:짝꿍|친구|짝)|주인공의\s*짝꿍", "같은 학교 친구",bio)
            bio=re.sub(r"(\d반)\s*짝(?:꿍)?(?=[.。 ,]|$)", r"\1 학생",bio)
        updated["bio"]=bio
    return updated


def affiliation(p):
    if not p.get("homeroom"):
        return ""
    return " · ".join(s for s in ("하늘고" if enrolled(p) else "다른 고등학교",room(p),p.get("club")) if s)


def facts(p):
    terms=[affiliation(p)]
    if p.get("club") in CLUBS:
        terms.append(CLUBS[p["club"]][0])
    if p.get("met_place") and p.get("met_day"):
        terms.append("첫 만남 "+str(p["met_day"])+"일 "+p["met_place"])
    return " / ".join(x for x in terms if x)


def compatible(text,p):
    if conflict(p,text) or re.search(r"남학생|남고생",text):
        return False
    if any(c in text and c!=p.get("club") for c in CLUBS):
        return False
    if enrolled(p) and _OTHER.search(text) or not enrolled(p) and "하늘고" in text:
        return False
    if any(int(m[1] or m[2])!=grade(p) for m in _GRADE.finditer(text)):
        return False
    return all("%s학년 %d반"%(m[1],int(m[2]))==room(p) for m in _ROOM.finditer(text))


def visit(p):
    return bool(enrolled(p) and room(p)!=ROOM)


def on_campus(p):
    """Bare old script cast entries had a name/slot only, no school fields."""
    return bool(p and (enrolled(p) or not any(k in p for k in ("same_school","bio","homeroom","age"))))


_LESSON = re.compile(
    r"(?:수업|조회|[1-8]교시|종례)(?:이|가|을|를)?(?:다시)?(?:시작|이어졌|듣는|받는|한창|중이|진행)|"
    r"(?:국어|영어|수학|과학|사회|음악|미술|한국사|체육|역사|물리)(?:수업|시간)(?!이?끝|직후|후에)|"
    r"(?:지금은|이제|오늘|벌써|^)[1-8]교시(?:다|였다|야|수업|에는|에들어)|"
    r"(?:수업시작|시작종|수업종|예비종)(?:이|이울|소리)|"
    r"(?:교과|담임|수학|국어|영어)?선생님(?:이|께서)?(?:교실로?|교실에|앞문으로)?(?:들어오|들어왔|출석을부르|수업을)|"
    r"종이울리자(?:수업|선생님|다들자기자리)|(?:수업시간|수업중|수업내내|수업도중)(?!이?끝|직후|후에)")
_BREAK = re.compile(
    r"쉬는시간|점심시간|조회전|방과후|등굣길|등교직후|교문앞|"
    r"(?:[1-8]교시|수업|조회|종례|시간)(?:을|를|이|가)?(?:끝|마치|마친|마쳤|직후|후에)|"
    r"선생님(?:이|께서)?(?:교실을?)?나가|동아리시간")


def in_lesson(text, prior=False):
    """Only narrative stage directions change the physical period."""
    line=re.sub(r"\s+","",text)
    start=list(_LESSON.finditer(line))
    end=list(_BREAK.finditer(line))
    if end and (not start or end[-1].start()>=start[-1].start()):
        return False
    return bool(start) or prior


_VISITOR_SEAT = re.compile(
    r"(?:내|네|제|너의|나의|우리|자기|자신의)?(?:옆자리|옆책상|뒷자리|앞자리|짝꿍|짝궁|옆에앉|옆에나란히앉)|"
    r"(?:내|제|자기|자신의)(?:자리|책상|사물함)(?:로|에|에서|으로|을|를)|"
    r"(?:같은반|한반|같은교실)(?:이|인|친구|에서|으로)|"
    r"(?:같이|함께)(?:수업|수학|국어|영어|모둠)|(?:교과서|교재)를?(?:펴|펼)|"
    r"담임(?:쌤|선생님)?(?:이|께서)?(?:출석|우리반)|(?:같은|우리)(?:조|모둠)(?:가|이|에서|끼리|로|엘)|"
    r"우리반(?:에서같이|이니까|짝|수업|창문|담임|책상|칠판|자리)")


def visitor_seat(text):
    return bool(_VISITOR_SEAT.search(re.sub(r"\s+","",text)))


def entrance(p):
    if visit(p):
        return CLUBS.get(p.get("club"), ("","복도에서 마주쳐 어제 빌린 책 얘기를 꺼냈다"))[1]
    return "같은 반에서 하던 일을 잠시 멈추고 합류한다"


def audience(cast, slots):
    return "교내·"+"·".join(cast[i]["name"] for i in slots)


def shared_with(who, name):
    return who.startswith("교내·") and name in who.split("·")[1:]


def public_profile(p):
    """Group scenes never get a private chat transcript, date history or dating flag."""
    public=dict(p,events=[])  # Common school facts come from the group timeline.
    public.pop("dating",None)
    public.pop("met_place",None)
    return public
