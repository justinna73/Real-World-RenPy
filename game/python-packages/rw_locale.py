"""Shared language choice. Never serialize the UI preference into a save."""
import re

_english = False


def set_english(enabled):
    global _english
    _english = bool(enabled)


def english():
    return _english


PLACES = dict(living="Living Room", bedroom="My Room", school="Haneul High", park="Hydrangea Park",
              classroom="Class 1-3", playground="Starlight Playground", river="Riverside Walk",
              station="Seoul Forest Station", market="Bakery Street", hill="Sunset Lookout",
              alley="Hydrangea Lane", library="Starlight Library", pool="Swimming Pool",
              arcade="Arcade", botanical="Conservatory", cinema="Cinema", stadium="Ballpark",
              museum="Art Museum", aquarium="Aquarium", fun="LotX World", beach="Beach",
              gift="Gift Shop", shop="Gift Shop")


def place(key):
    if key in PLACES:
        return PLACES[key]
    import rw
    import rw_extra
    for slug, label in {**rw.PLACES, **rw_extra.PLACES}.items():
        if key == label:
            return PLACES.get(slug, label)
    return key


# The game stores Korean IDs. A language change must not split a contact in two.
_FAMILY = dict(zip("김이박최정강조윤장임한오서신권황안송전홍유고문손양배백허남심노하곽성차주우구류나진지엄원민천채",
                   "Kim Lee Park Choi Jung Kang Cho Yoon Jang Lim Han Oh Seo Shin Kwon Hwang Ahn Song Jeon Hong Yoo Ko Moon Son Yang Bae Baek Heo Nam Shim Noh Ha Kwak Sung Cha Joo Woo Koo Ryu Na Jin Ji Eom Won Min Chun Chae".split()))
_GIVEN = {"지우":"Jiwoo", "봄":"Bom", "유정":"Yujeong", "대성":"Daesung", "재성":"Jaesung",
          "한결":"Hangyeol", "도윤":"Doyoon", "채민":"Chaemin"}
_ONSETS = "g kk n d tt r m b pp s ss _ j jj ch k t p h".split()
_VOWELS = "a ae ya yae eo e yeo ye o wa wae oe yo u wo we wi yu eu ui i".split()
_ENDS = "_ k k k n n n t l k m l l p l m p p t t ng t t k t p t".split()


def romanize(text):
    def syllable(ch):
        n = ord(ch) - 0xac00
        if not 0 <= n < 11172:
            return ch
        return (_ONSETS[n//588]+_VOWELS[n//28%21]+_ENDS[n%28]).replace("_", "")
    return "".join(syllable(ch) for ch in text).capitalize()


def given(text):
    if not re.fullmatch(r"[가-힣]{2,4}", text or ""):
        return text
    return _GIVEN.get(text[1:]) or romanize(text[1:])


def name(text):
    if not re.fullmatch(r"[가-힣]{2,4}", text or ""):
        return text
    return given(text) + " " + _FAMILY.get(text[0], romanize(text[0]))


_MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
_WEEK = dict(zip("월화수목금토일", "Mon Tue Wed Thu Fri Sat Sun".split()))


def dates(text):
    def date(m):
        month, day, weekday = m.groups()
        return (_WEEK[weekday]+", " if weekday else "") + _MONTHS[int(month)-1]+" "+day
    text = re.sub(r"(?<!\d)(1[0-2]|0?[1-9])월\s*(\d{1,2})일(?:\s*([월화수목금토일])요일)?", date, text)
    text = re.sub(r"([월화수목금토일])요일", lambda m: _WEEK[m[1]], text)
    text = re.sub(r"(\d시)\s*반",r"\1 30분",text)
    return re.sub(r"(오전|오후)\s*(\d{1,2})시(?:\s*(\d{1,2})분)?",
                  lambda m: m[2]+(":"+m[3].zfill(2) if m[3] else "")+(" AM" if m[1]=="오전" else " PM"), text)
