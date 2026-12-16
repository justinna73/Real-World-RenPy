"""On-camera participants. Inspect only revealed lines, never a future speaker."""
import re
from functools import lru_cache
import rw_storybook as book
import rw_en_ai as en

# Restrict searches to a whole Korean name plus a possible spoken suffix.
# In particular, drawing an eraser (지우개) must never summon 지우.
@lru_cache(maxsize=64)
def _name(name, short):
    names = [name]
    if short and len(name) > 2:
        names.append(name[1:])
    return re.compile(r"(?<![가-힣])(?:" + "|".join(map(re.escape, names)) +
                      r")(이(?:가|는|도|랑|를|와|한테|에게)|에게|한테|하고|까지|"
                      r"랑|씨|[가이은는도야아를을와과의만])?(?![가-힣])")


_MEDIA = re.compile(
    r"RINE|라인(?:에|으로|을)|메시지|메세지|답장|문자|알림|단톡|채팅|"
    r"휴대폰 속|통화|전화|사진 속|영상 속|화면 속", re.I)
_REMOTE = re.compile(
    r"어제|그제|지난|내일|작년|"
    r"아까|그때|다음에|기억(?:이|에|속)|떠올|생각(?:이 났|났다|했)|꿈속|"
    r"얘기를|이야기를|오면|온다면|온다고|올까|왔다면|있다면|있었으면|"
    r"보낸|보내 준|두고 간|남기고 간|적어 둔|집에서|집에 있는|어디 있", re.I)
_ABSENT = re.compile(
    r"결석|아직.{0,6}(?:안|못) ?왔|오지 않았|오지 못했|오지 않|안 왔|못 왔|"
    r"보이지 않|안 보였|자리에 없|여기 없|^없(?:었|다|는)")
_LEFT = re.compile(
    r"나갔|나가 버렸|떠났|사라졌|자리를 (?:떴|비웠|뜬)|교실을 (?:나섰|나선|빠져나|나가고)|"
    r"돌아갔|뛰어갔|멀어졌|하교했|먼저 갔|먼저 간 뒤|집에 갔|자기 반으로 갔")
_HERE = re.compile(
    r"다가|다녀왔|들어(?:왔|와|오)|걸어[왔와오]|뛰어[왔와오]|찾아[왔와오]|"
    r"나타[났나]|합류|끼어|도착|마주|나란히|옆(?:자리|에|으로|에서)|맞은편|"
    r"앞(?:에서|에 |으로)|뒤(?:에 |에서)|고개|눈(?:을|이|썹|길)|목소리|손(?:을|이|에|으로|짓)|"
    r"얼굴|어깨|팔꿈치|입(?:을|꼬리)|표정|미소|웃|찡그|끄덕|흔들|멈춰|"
    r"앉|섰|서 있|기댔|숙[여였]|몸을|내밀|건네|건넸|받아|넘겨|가리[키켰]|왔|만났|"
    r"쳐다|바라|보였|보인다|보며|돌아[봤보]|돌아섰|불렀|부르|불러|"
    r"말(?:했|을 |하)|묻|물었|대답|속삭|외[치쳤]|들었|올렸|내려놓|꺼[냈내]|"
    r"쓰고 있|적었|그렸|그려|집어|펼[쳤치]|폈|두드|밀었|툭|달려|뻗|잡았|쥐|"
    r"줄을 서|같이|함께|우리 쪽|쪽으로|책상에|거기 있|여기 있|기다리|기다렸|^있(?:다|었다|네|어)(?:$|\s)")
_GROUP_LEFT = re.compile(r"(?:다들|일행|우리|셋|둘|모두).{0,22}(?:흩어졌|흩어진 뒤|헤어졌|돌아갔)")
_ADDRESS = re.compile(r"^(?:너(?:도|는|한테)?|이거|저기|잠깐|여기|이쪽|같이|괜찮|왜 그래|어때|해 ?볼래)")
_LIVE = re.compile(r"^(?:(?:여기|거기|우리 옆에|저기) (?:있|오|서 |앉|와 )|(?:지금 )?(?:손을? 들|손을? 흔들|오고 있|다가오|기다리고 있))")
_GENERIC = re.compile(r"(?:여자애|여학생|여자아이|여자 아이|한 소녀)(?:가|는|도|를)?(?![가-힣])")
_REFERENCE = re.compile(r"^(?:빈 ?자리|이름|사진(?:을|이| 속)|흔적|준 |빌려준 |쓰던 |남긴 |그렸던 |적었던 |했던 |말했던 )")
_ERASING = re.compile(r"^지우는\s*(?:중|게|건|것|걸|법|데|동안|바람에)")


def _cue(text, actor, name, unique, anonymous):
    """+1 joins, -1 leaves, 0 keeps the previous blocking."""
    if en.has_words(text):
        change=en.avatar_cue(text, actor, name, unique, anonymous)
        if change:
            return change
    pattern = _name(name, unique)
    change = 0
    for clause in re.split(r"[.!?…。\n]+", text):
        if not clause.strip() or _MEDIA.search(clause) or (actor == "N" and _REMOTE.search(clause)):
            continue
        for match in pattern.finditer(clause):
            suffix = match.group(1) or ""
            before = clause[:match.start()].strip()
            after = clause[match.end():].lstrip(" ,·:，")
            if _REFERENCE.match(after) or _ERASING.match(clause[match.start():]):
                continue
            if actor != "N":
                address = suffix in ("", "씨", "도", "는", "은", "이도", "이는") and (
                    _ADDRESS.match(after) or (not before and clause[match.end():].startswith(",")))
                if suffix in ("야", "아") or address or (_LIVE.match(after) and not _REMOTE.search(clause)):
                    change = 1
                continue
            if _ABSENT.search(after) or _LEFT.search(after):
                change = -1
            elif _HERE.search(after) or (not after and _HERE.search(before)):
                change = 1
            elif not after and ("쪽은" in before or "나를 불렀다" in text):
                change = 1
        if anonymous and actor == "N" and _GENERIC.search(clause) and _HERE.search(clause):
            change = 1
    return change


def step(cast, slots, staged, role, text, partner=None, anonymous=False):
    """Keep active seats in their original order through changes of speaker."""
    allowed = tuple(i for i in slots if isinstance(i, int) and 0 <= i < min(3, len(cast)) and cast[i])
    visible = [i for i in staged if i in allowed]
    actor = role.partition(":")[0]
    speaker = int(actor) if actor in ("0", "1", "2") else partner if actor == "F" else None
    if actor == "D":
        return visible
    if actor == "N" and _GROUP_LEFT.search(text):
        visible = []
    for i in allowed:
        name = cast[i]["name"]
        unique = all(j == i or not p or p["name"][1:] != name[1:] for j, p in enumerate(cast))
        cue = 1 if i == speaker else _cue(text, actor, name, unique, anonymous and len(allowed) == 1)
        if cue == 1 and i not in visible:
            visible.append(i)
        if cue == -1 and i in visible:
            visible.remove(i)
    return visible


def school(rows, pos, slots, cast):
    """Recover the stage from the played prefix after a save or an aside.
    Witnesses keep the event memory even after their on-camera exit.
    """
    slots=[i for i in slots if 0<=i<min(3,len(cast)) and book.on_campus(cast[i])]
    visitors={i for i in slots if book.visit(cast[i])}
    current, heard, previous, lesson = [], set(), None, False
    for location, role, text, *_ in rows[:pos+1]:
        if location != previous:
            current = []
            previous = location
            lesson = False
        if location in ("school", "classroom"):
            if visitors and role.partition(":")[0] in ("N","Mteacher"):
                lesson=(en.lesson if en.enabled() else book.in_lesson)(text,lesson)
            allowed=[i for i in slots if i not in visitors] if lesson else slots
            if visitors and role.partition(":")[0]=="N" and book.visitor_seat(text):
                allowed=[i for i in allowed if i not in visitors or i in current]
            current = step(cast, allowed, current, role, text)
            heard.update(current)
    return current, [i for i in slots if i in heard]


def position(index, count):
    """Reserve a distinct seat for each on-screen participant, including the guest."""
    return {1: (.5,), 2: (.2, .8), 3: (.2, .5, .8), 4: (.13, .38, .62, .87)}[count][index]
