"""In-person activities. The guest's saved everyday outfit is never mutated."""
import re
import rw_en_ai as en

GESTURES = (
    ("손잡기", "우리 손잡을까?"), ("포옹", "잠깐 안아도 돼?"),
    ("뽀뽀", "볼에 뽀뽀해도 돼?"), ("키스", "키스해도 돼?"),
)
ACTIVITIES = (
    ("clothes", "옷 바꾸기", "gui/gifts/jersey.svg"),
    ("music", "음악 듣기", "gui/gifts/headphones.svg"),
    ("gift", "선물 주기", "gui/bag/present.svg"),
    ("game", "오X워치", "gui/gifts/pad.svg"),
)
TRACKS = {
    "피아노": ("잔잔한 피아노", "여기, 이 부분 좋아. 조금만 더 듣자."),
    "활기": ("신나는 노래", "이거 박자 맞추기 은근 어렵다. 같이 해 볼래?"),
    "개그": ("장난스러운 곡", "잠깐, 왜 네가 고개 끄덕이는 거랑 딱 맞아?"),
    "밤": ("밤의 멜로디", "이 노래 들으니까 창밖도 좀 다르게 보인다."),
}


def outfit(kit, index):
    return "원피스" if index == 2 else ("후드티", "바람막이")[kit]


def scene(kit, current, purpose, track, fact):
    details = ["오늘 함께 할 일은 " + purpose] if purpose else []
    if fact:
        details.append(fact)
    details.append("네가 입고 있는 옷은 " + outfit(kit, current))
    if track in TRACKS:
        details.append("함께 듣는 음악은 " + TRACKS[track][0])
    return ". ".join(details)


def requested(words, kit, current):
    """Only route explicit requests, leaving questions and recollections to chat."""
    if en.has_words(words) and not re.search("[가-힣]", words):
        return en.home_action(words,kit,current)
    s = re.sub(r"[\s.!?~…ㅋㅎ]", "", words)
    if re.search(r"싫|말자|말고|마$|안돼|않|안입|안갈|하지마|나중|다음에|어제|내일", s):
        return None
    if re.search(r"(?:옷|원피스|후드(?:티)?|바람막이|재킷|자켓)", s) and re.search(
            r"(?:갈아입|입어|입을|갈아신|바꿔|바꾸|바꿀)(?:어|을)?(?:봐|볼래|보자|줄래|줘|래|자|까|수있어|주라|줄수있어)?$", s):
        if re.search(r"수건|수영복|속옷|벗|노출|교복|목도리|강제|억지", s):
            return None
        if "원피스" in s:
            target = 2
        elif re.search(r"후드|바람막이|재킷|자켓", s):
            if ("후드" in s) != (kit == 0):
                return None
            target = 3
        elif re.search(r"다른옷|옷좀|갈아입|옷(?:을)?바", s):
            target = 5 - current
        else:
            return None
        return ("clothes", target)
    if re.search(r"(?:틀어|들려)(?:줘|줄래|볼까|보자|봐|주라|줄수있어)$", s):
        for hint, key in (("피아노", "피아노"), ("신나|신나는", "활기"), ("웃긴|재밌는", "개그"), ("밤의|밤노래", "밤")):
            if re.search(hint, s):
                return ("music", key)
        if "노래" in s or "음악" in s:
            return ("music", None)
    if re.search(r"오X워치(?:한판|같이|한게임)*(?:할까|하자|할래|해볼래)$", s, re.I):
        return ("game", None)
    return None
