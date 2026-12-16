"""First encounters and optional closing dialogue. The game owns all rewards."""
import re

import rw_locale
import rw_en_story as en_story
import rw_en_ai as en
import rw
import rw_first_encounter as encounters


def encounter(place, hero, person, index, fitness):
    """Use the same pre-increment encounter index when resuming a local scene."""
    if rw_locale.english():
        return first(en_story.first_script(place, encounters._kind(place, index, fitness)), place,
                     rw_locale.place(place), hero, dict(person, name=rw_locale.name(person["name"])))
    return first(encounters.script(place, index, fitness), place, rw.PLACES.get(place, ""),
                 hero, person)


def first_note(place, index, fitness):
    if rw_locale.english():
        return en_story._FIRST[encounters._kind(place, index, fitness)][0]
    return encounters.note(place, index, fitness)


def encounter_prompt(place, index, fitness):
    return encounters.direction(place, index, fitness)


def first_endings(place, index, fitness):
    """Supply these as generated= to rw_choices.endings for authored meetings."""
    if rw_locale.english():
        return en_story.first_endings(encounters._kind(place, index, fitness))
    return endings(encounters.branches(place, index, fitness))

def first(source,loc,place,hero,person):
    rows=[]
    for line in source.splitlines():
        if not line.strip():
            continue
        speaker,body=line.strip().split(' ',1)
        if speaker.partition(':')[0] not in ('N','P','D','F'):
            raise ValueError("첫 만남 대사에 알 수 없는 화자가 있어요.")
        text=body.format(place=place,hero=hero,name=person["name"])
        rows.append((loc,speaker,text))
    return rows


def options(raw):
    result=[]
    for line in en.normalize_chunk(raw).splitlines():
        match=re.fullmatch(r'선택\s*[:：]\s*([^|]{1,42})\|([^|]{1,85})',line.strip('* '))
        if match:
            left,right=(rw.filtered(rw.acting.split("",v.strip())[1]) for v in match.groups())
            if en.enabled() and not all(map(en.english_text, (left, right))):
                continue
            if rw.count(left) and rw.count(right) and left not in [item[0] for item in result]:
                result.append((left,right))
    return result[:4]


# One complete line per ending. The dialogue stream can break between options.
# Labels describe the writing; the model cannot set a score or alter game state.
TONES = ("다가가기", "이어가기", "밀어내기")
INSTRUCTIONS = """
하나의 작은 사건을 실제로 겪고, 마지막에는 둘 사이에 아직 대답하지 않은 말이나 망설이는 행동 하나를 남긴다.
본문 뒤, 기억 바로 앞에 아래 형식으로 세 줄을 정확히 한 줄씩 쓴다. 각 줄은 같은 순간에서 갈라진 별개의 결말이다.
선택: 다가가기|주인공 대사|친구의 첫 대답|눈에 보이는 행동|친구의 끝말|일어난 일
선택: 이어가기|주인공 대사|친구의 첫 대답|눈에 보이는 행동|친구의 끝말|일어난 일
선택: 밀어내기|주인공 대사|친구의 첫 대답|눈에 보이는 행동|친구의 끝말|일어난 일
세 대사 모두 바로 앞 사물이나 사건을 구체적으로 짚어야 한다. 다가가기는 상대가 애쓴 점을 알아줘서 마음을 연다.
이어가기는 사건 자체를 마저 풀어 평소처럼 지낸다. 밀어내기는 상대의 노력이나 마음을 가볍게 여겨 섭섭해한다.
정중한 거절은 밀어내기로 쓰지 않는다. 세 결말에서 서로 다른 일이 실제로 일어나야 한다.
주인공 대사는 26자, 나머지 칸은 각각 40자 안팎으로 쓴다. 행동은 주인공 시점의 한 문장이다.
일어난 일은 그 결말에서만 기억할 구체적 사실 한 가지다. 본문의 기억에는 결말을 미리 쓰지 않는다.
태그, 번호, 관계 수치, 설정 변경, 연애 확정, 새 약속, 선물 증정, 뻔한 작별 인사는 쓰지 않는다."""

_FORBIDDEN = re.compile(
    r"직접\s*입력|호감도|친밀도|(?:오늘|지금)부터\s*(?:우리\s*)?(?:사귀|일\s*일|1일)|"
    r"사귀(?:자|기로|어|고|는|자고)|헤어지자|선물을?\s*(?:건넸|줬|받았)|"
    r"(?:내일|다음\s*주).{0,14}(?:만나|가자|보기로|보자)|약속(?:했다|을 잡았다)|"
    r"(?:주인공|친구|묘사|나|선택|기억)\s*[:：]|^\s*(?:대사|행동|일어난 일|친구의 끝말)$")


def endings(raw, person=None, hero=""):
    """Read only complete branches, in the same layout as rw_choices.endings."""
    agent = rw.agents.CharacterAgent(person, hero) if person and person.get("name") else None
    result = []
    for line in en.normalize_chunk(raw).splitlines():
        found = re.match(r"^선택\s*[:：]\s*(.*)$", line.strip("* \t"))
        if not found:
            continue
        fields = found[1].split("|")
        if len(fields)>6:
            # A few models append a separate "|미소" field to a spoken line.
            merged=[]
            for field in fields:
                who, words = rw.acting.split("F",field)
                if not words and who.startswith("F:") and len(merged) in (3,5):
                    merged[-1]+=" ["+who[2:]+"]"
                else:
                    merged.append(field)
            fields=merged
        if len(fields) != 6:
            continue
        parts=[rw.acting.split("F" if i in (2,4) else "", s.strip()) for i,s in enumerate(fields)]
        tone, caption, reply, action, last, fact = (rw.filtered(t).strip("* ") for _,t in parts)
        if tone not in TONES or not 2 <= len(caption) <= 32:
            continue
        texts = (caption, reply, action, last, fact)
        if en.enabled() and not all(map(en.english_text, texts)):
            continue
        if any(not rw.count(t) or len(t) > 70 or _FORBIDDEN.search(t) or rw.agents.mechanics(t) for t in texts):
            continue
        if len(set(texts[:4])) < 4 or (agent and
                (agent.confused(reply) or agent.confused(last) or not agent.safe_event(fact))):
            continue
        if any(tone == x[1] or caption == x[0] for x in result):
            continue
        first_cue, last_cue = {
            TONES[0]: ("미소", "기쁨"), TONES[1]: ("기본", "미소"), TONES[2]: ("당황", "슬픔"),
        }[tone]
        first_cue = parts[2][0].partition(":")[2] or first_cue
        last_cue = parts[4][0].partition(":")[2] or last_cue
        result.append((caption, tone, (("F:"+first_cue, reply), ("N", action), ("F:"+last_cue, last)), fact))
        if len(result) == 3:
            break
    return result
