"""Anonymous classmate labels. Alias scratch space belongs to one class scene."""
import re

import rw_names


def protected(names):
    values = {name for name in names if name}
    return values | {name[1:] for name in values if len(name) == 3}


# Bare words need stronger evidence than names supplied in a speaker label.
# Do not apply the full feminine name list to prose: it includes words such
# as 우리, 소리, 하늘 and 연주. Avoid matching names inside words like 도미노.
_COMMON = frozenset("""
미노 민호 민혁 민석 민우 민규 민재 민수 민준 민성 민찬 민기 민철 민영
도윤 도현 도훈 지훈 지호 지혁 지환 지한 지후 준호 준혁 준서 준영 준우 준수
현우 현준 현수 현호 현빈 현민 동현 태현 태호 태준 태민 시우 승현 승준 승호 승민
재민 재현 재훈 재영 성민 성호 성준 정우 정훈 영호 영수 철수 철민 강민 유준 우진 진우 은우 민규 태민 선우 동훈 건우
""".split())
_SURNAMES = "".join(rw_names.SURNAMES)
_NAMED = re.compile(r"(?<![가-힣A-Za-z])(["+_SURNAMES+r"]?(?:"+"|".join(sorted(_COMMON))+r"))")
_HEADER = re.compile(r"^친구\s*([AB])\s*(?:[\(（\[［]\s*([가-힣]{2,4})\s*[\)）\]］])?\s*[:：]\s*(.*)$")
_NESTED = re.compile(r"^(?:친구\s*[AB]\s*[:：]\s*)?(?:[\[［(（]\s*)?([가-힣]{2,4})"
                     r"(?=[\]］)）,:：·|，]|\s*[\[［(（]|\s+(?:미소|장난|기쁨|놀람|당황|수줍|불평|활짝|안도)\b)")
_INTRO = re.compile(r"^(?:나는|난|내 이름은)\s+([가-힣]{2,3}?)(?:이?야|이?라고 (?:해|불러))(?:[.!…]+|$)\s*")
_NAMETAG = re.compile(r"^([가-힣]{2,4})\s*[:：]\s*(.+)$")
_EXPLICIT = re.compile(r"친구\s*([AB])\s*[(（\[［]\s*([가-힣]{2,4})\s*[)）\]］]")
_PART = re.compile(r"(?:이(?:에게|한테|랑|도|가|는|를|와|의|만|야|다)?|가|는|은|랑|하고|을|를|한테|에게|와|과|의|도|만|아|야|였다|인데|라고|이라고|라는|이라는|한테서|에게서|밖에|부터|까지|처럼|씨)?(?![가-힣A-Za-z])")
_PARTICLE = {"이":"가","은":"는","을":"를","과":"와","이라고":"라고","이라는":"라는","아":"","야":""}


def plausible(word):
    return (word in _COMMON or
            len(word) == 3 and word[0] in _SURNAMES and
            (word[1:] in _COMMON or word[1:] in rw_names.GIVEN_NAMES))


def _register(aliases, known, word, letter=None):
    if not word or word in known or word in aliases or len(aliases)>=20:
        return
    short = word[1:] if len(word)==3 and word[0] in _SURNAMES else word
    letter = letter or aliases.get(short) or ("B" if "A" in aliases.values() else "A")
    aliases[word] = letter
    if short not in known:
        aliases.setdefault(short,letter)


def prepare(lines, known, aliases):
    """Collect explicit metadata before reading later references in this chunk."""
    result=[]
    for raw in lines:
        line=raw.strip("* \t")
        for match in _EXPLICIT.finditer(line):
            _register(aliases,known,match[2],match[1])
        match=_HEADER.match(line)
        if match:
            letter, _, body=match.groups()
            tag=_NESTED.match(body.strip("* "))
            if tag and plausible(tag[1]):
                _register(aliases,known,tag[1],letter)
            line="친구"+letter+":"+body
        result.append(line)
    # Recover a model that starts using the invented name as a speaker.
    for i, line in enumerate(result):
        tag=_NAMETAG.match(line)
        if tag and tag[1] not in known and (plausible(tag[1]) or tag[1] in aliases):
            _register(aliases,known,tag[1])
            if tag[1] in aliases:
                result[i]="친구"+aliases[tag[1]]+":"+tag[2]
    return result


def anonymize(text, known, aliases, role=""):
    """Replace name mentions, including Korean vocatives, never substrings."""
    text=_EXPLICIT.sub(lambda m:"친구 "+m[1],text)
    if role in ("Mboy","Mboy2"):
        intro = _INTRO.match(text)
        if intro and (plausible(intro[1]) or intro[1] in aliases or text.startswith("내 이름은")):
            _register(aliases, known, intro[1], "A" if role=="Mboy" else "B")
            text = text[intro.end():]
    for found in _NAMED.finditer(text):
        if _PART.match(text,found.end()) and found[1] not in known:
            _register(aliases,known,found[1])
    if not aliases:
        return text
    pattern=r"(?<![가-힣A-Za-z])("+"|".join(map(re.escape,sorted(aliases,key=len,reverse=True)))+r")("+_PART.pattern+r")"
    def mask(m):
        name,part=m.groups()
        if name in known:
            return m[0]
        if len(part)>1 and part.startswith("이") and part not in ("인데","이라고","이라는"):
            part=part[1:]
        return "친구 "+aliases[name]+_PARTICLE.get(part,part)
    text=re.sub(pattern,mask,text)
    text=re.sub(r"친구\s*([AB])\s+친구\s*\1",r"친구 \1",text)
    if role in ("Mboy","Mboy2"):
        own = "친구 A" if role=="Mboy" else "친구 B"
        text = re.sub(r"^(?:나는 |난 |내 이름은 )?"+own+r"(?:야|이야|라고 해|라고 불러)[.!]?\s*", "", text)
        text = re.sub("^"+own+r"(?:\s*[,，:|]\s*|\s+)(?=\S)", "", text)
    return text
