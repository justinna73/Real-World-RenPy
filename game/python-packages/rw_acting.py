"""Translate optional model direction into the game's existing sprite cues."""
import re
import zlib
import rw_school_names as names
import rw_en_ai as en

FACES = {"기본":0, "미소":1, "기쁨":2, "놀람":3, "슬픔":4, "장난":5, "화남":6,
         "수줍":7, "웃음":8, "토라짐":9, "당황":10, "졸림":11, "활짝":12,
         "울상":13, "불평":14, "경악":15, "공포":16}
# Direction and sprite sheet indices differ. Some poses only exist in one PSD.
LAYERS = ((0,1,2,3,4,5,6,7,8,9,3,10,2,4,9,3,3),
          (0,1,2,3,4,5,6,7,8,9,10,9,11,12,13,14,15))
MOODS = "·".join(FACES)
SOLO = ("친구 대사마다 콜론 뒤에 [미소]처럼 표정 하나를 붙인다. "+MOODS+" 중 고른다. 대사 뒤에 붙이지 않는다. "
        "친구가 내 말을 듣거나 행동하며 표정이 바뀌면 나 또는 묘사 줄에도 친구의 표정을 붙여도 된다. "
        "반가우면 기쁨이나 활짝, 난처하면 당황이나 수줍, 부당한 말에는 불평·토라짐·화남처럼 말의 강도에 맞춰 표정을 바꾼다. 표정은 분량에서 빼고 선택·기억에는 쓰지 않는다.")
SCHOOL = ("명단 학생의 대사마다 콜론 직후에만 그 학생의 표정을 [장난]처럼 하나 붙인다. 대사 뒤에는 적지 않는다. "
          +MOODS+" 중 고른다. 사건이 진행되면서 학생별 표정도 자연스럽게 변한다. 다른 줄에는 붙이지 않는다.")
SHORT = "\n첫 줄 대사 바로 앞에 [수줍]처럼 표정을 하나 붙인다. "+MOODS+" 중 직전 말에 맞춰 고른다. 놀람, 기쁨, 서운함, 장난, 화를 미소 하나로 대신하지 않는다."
_ALIASES = {"환호":"기쁨","무서움":"공포","피곤":"졸림","부끄러움":"수줍","수줍음":"수줍","홍조":"수줍",
            "부끄럼":"수줍","놀람!":"놀람","걱정":"슬픔","분노":"화남","화난":"화남","화남!":"화남","삐짐":"토라짐","angry":"화남","happy":"기쁨","embarrassed":"당황","sad":"슬픔","smile":"미소","무표정":"기본"}
_ALIASES.update({"안도":"미소", "안심":"미소", "활짝웃음":"활짝", "환한미소":"활짝",
                 "수줍은미소":"수줍", "환한웃음":"활짝", "투덜":"불평", "relieved":"미소"})
# Only consume edge metadata. Words such as "활짝" and "미소" are also normal
# Korean, so an unmarked word inside a sentence is not an acting instruction.
_FACE_WORDS = "|".join(map(re.escape, sorted((*FACES, *_ALIASES), key=len, reverse=True)))
_CUE = r"(?:표정|감정|표정명|mood|expression)\s*[:：=]\s*"
_TAG = r"[\[［(（{【〈<]\s*([^\n\]］)）}】〉>]{1,40}?)\s*[\]］)）}】〉>]"
_START = re.compile(r"^(?:[|｜]\s*)?"+_TAG+r"(?:\s*[|｜:：,，·])?\s*")
_END = re.compile(r"(?:[|｜·]\s*)?"+_TAG+r"(?:\s*[|｜.。])?$")
_WORD = r"(?:"+_FACE_WORDS+r")"
_PREFIX = re.compile(r"^(?P<signal>[|｜]\s*|"+_CUE+r")?(?P<cue>"+_WORD+r")(?P<gap>\s*[,，:：·|｜/]\s*|\.\s+|\s+|$)", re.I)
_SUFFIX = re.compile(r"(?P<signal>"+_CUE+r"|[|｜·/]\s*|(?<=[.?!…。！？~’”])\s*|\s+)(?P<cue>"+_WORD+r")(?:\s*[|｜]|[.。])?$", re.I)
# Keep ordinary Korean nouns, adverbs and quoted titles intact.
_PROSE = re.compile(
    r"^(?:활짝\s*(?:웃|피|펴|열|핀|편|펼|벌|개|갠|트|걷|뜬|폈|반기|열린)|"
    r"(?:미소|웃음)\s*(?:지[었을으어]|짓|질|좀|띤|띄|머금|참|터|소리|보이|잃|이모|가득|번|한|뿐|나[와네온]|때문)|"
    r"장난\s*(?:아|이|치|친|하|같|그만|좀|말|하지|삼|친|한|칠|할|쳐|잘)|"
    r"(?:안도|걱정|불평|분노|경악|당황|삐짐|놀람|기쁨|공포|슬픔|화남)\s*(?:할|하지|하|한|해|좀|말|그만|없이|마|섞|스|대신|때문|영화|소설|게임|한마디|가득|많)|"
    r"기본\s*(?:자세|동작|규칙|문제|메뉴|설정|원칙|점수|중|개념|실력|요금|반찬|준비|색)|"
    r"무표정\s*(?:한|으로|이|짓))")
_ENDING = re.compile(r"(?:요|네|다|까|고|어|아|지|야|래|죠|해|잖아|게|든|자|봐|워|와|돼|데|걸|나|쟤|했어|일까|겠어|[ㅎㅋㅠㅜ])$")


def _marked(value):
    value = re.sub(r"^"+_CUE, "", value.strip(), flags=re.I)
    joined = value.replace(" ", "")
    if en.enabled() and joined.lower() in _EN_CUES:
        return _EN_CUES[joined.lower()]
    if joined in _ALIASES:
        return _ALIASES[joined]
    tokens = re.split(r"[,，/|｜·+;\s]+", value.lower())
    moods = [_ALIASES.get(word, word) for word in tokens]
    return moods[0] if moods and all(m in FACES for m in moods) else ""


def _directions(text, known=()):
    """Choose a single sprite cue and remove repeated edge labels."""
    cue = ""
    for _ in range(8):
        text = text.strip("* \t")
        mark = _START.match(text)
        if mark:
            mood = _marked(mark[1])
            # Strip malformed model tags such as [알수없음], not [봄] or (잠시 후).
            if mood or (text.startswith(("[","［")) and len(mark[1])>1 and
                        mark[1] not in known and mark.end()<len(text) and
                        re.fullmatch(r"[가-힣A-Za-z_]{2,14}", mark[1])):
                cue = cue or mood
                text = text[mark.end():]
                continue
        mark = _END.search(text)
        if mark and _marked(mark[1]):
            cue = cue or _marked(mark[1])
            text = text[:mark.start()]
            continue
        mark = _SUFFIX.search(text)
        if mark:
            head = text[:mark.start()].rstrip()
            word = mark["cue"]
            if (not mark["signal"].isspace() or (_ENDING.search(head) and head.split()[-1] not in ("네","너네")) or re.search(r"[.?!…。！？~’”]$",head) or
                    re.search(r"[\]）)]$",head) or _SUFFIX.search(head)):
                if word not in known or not mark["signal"].isspace():
                    cue = cue or _marked(word)
                    text = head.rstrip(" |｜·")
                    continue
        mark = _PREFIX.match(text)
        if mark:
            bare = not mark["signal"] and mark["gap"].isspace()
            if (bare and (_PROSE.match(text) or mark["cue"] in known or
                          mark["cue"].lower() in ("smile","happy","angry","sad","embarrassed"))):
                break
            if mark["cue"] in known and not mark["signal"] and mark["gap"].strip() in ("",",","，"):
                break
            cue = cue or _marked(mark["cue"])
            text = text[mark.end():]
            continue
        break
    return cue, text.strip("* \t")


# Anonymous silhouettes do not have facial layers. The class parser also
# remembers these labels within a stream to correct narration and summaries.
_EXTRA = re.compile(r"^(?:친구\s*[ABC]|남학생|반친구)(?:\s*[\(（][가-힣]{2,4}[\)）])?(?:\s*[:：,·|]\s*|\s+(?="+_WORD+r"\b))")
_EXTRA_NAME = re.compile(r"^(?:[\[［(（]\s*([가-힣]{2,4})(?:\s*[,，·|]\s*"+_WORD+r")?\s*[\]］)）]\s*[:：,·|]?\s*|"
                         r"([가-힣]{2,4})\s*[:：|]\s*|([가-힣]{2,4})\s*(?:[,，·]\s*|\s+)?(?=[\[［(（]|"+_WORD+r"[\s.:：|,]))")


def extra_line(body, known=()):
    text = body.strip("* ")
    for _ in range(5):
        old = text
        text = _EXTRA.sub("", text)
        mark = _EXTRA_NAME.match(text)
        if mark:
            word = next(v for v in mark.groups() if v)
            if word not in known and (mark[1] or mark[2] or names.plausible(word)):
                text = text[mark.end():]
        text = _directions(text,known)[1]
        if old == text:
            break
    return text


def split(role, body, known=()):
    """Consume metadata before text sanitization removes the brackets."""
    if known:
        known = names.protected(known)
    base = role.partition(":")[0]
    if base in ("Mboy", "Mboy2", "Mboy3"):
        return role, extra_line(body, known)
    mood, text = _directions(body, known)
    if mood and role in ("F","P","N","0","1","2"):
        role += ":" + mood
    return role, text


def reply(raw):
    if en.enabled():
        raw = en.normalize_chunk(raw)
    first, sep, rest = raw.strip().partition("\n")
    first = re.sub(r"^친구\s*[:：]\s*", "", first.strip("* "))
    who, text = split("F", first)
    return who, text+sep+"\n".join(split("", line)[1] for line in rest.splitlines())

# Untagged lines from older saves, partial streams and models ignoring the
# requested format still have context. Never roll a random emotion on redraw.
_SPEECH = (
    ("공포", r"무서워|소름 돋|저 소리 뭐야|귀신이|겁나서 못|등골이 오싹|불 좀 켜 줘"),
    ("경악", r"말도 안 돼[!?]|뭐라고[!?]{2}|세상에!|이게 무슨 일이야[!?]|그걸 어떻게 알았어[!?]"),
    ("졸림", r"졸려|잠이 와|하아암|하품|눈이 감겨|졸았|깜빡 잠들|잠이 쏟아"),
    ("울상", r"울 것 같|눈물 나|울고 싶|울컥|눈물 날|코끝이 찡"),
    ("화남", r"말 함부로|그런 말 하지|말이 심|화났어[.!]|진짜 화나|기분 나빠|선 넘|사과해[.!]|무시하지 마"),
    ("토라짐", r"섭섭|서운하네|삐졌|조금 서운|맨날 나만"),
    ("불평", r"또 나야|왜 나만|너무하네|불공평|속상하더라|말 좀 심|상처받|마음이 상"),
    ("활짝", r"고마워,? 진짜|너무 행복|진짜 좋다"),
    ("당황", r"아차|당황|어버버|그런 뜻이 아니|못 들은 걸로|잘못 보냈|아니[, ]*잠깐|잠깐만[!?]|어[,.… ]*어[!?]|어떡해[!?]|아니거든!"),
    ("수줍", r"부끄|쑥스|민망|얼굴.{0,4}빨개|(?:나도|네가|니가|너가|널|너무|벌써) 보고 싶(?:어|었)|얼굴이 뜨거|눈 못 마주|심장.{0,5}뛰|설레|설렜|두근|그렇게 보지 마|너니까|너라서"),
    ("웃음", r"하하|아하하|ㅋㅋㅋ|푸하|빵 터"),
    ("토라짐", r"흥[,.!…]|삐졌|치사해|너무해|됐어,? 몰라|안 놀아"),
    ("장난", r"농담|장난이|놀려|놀리려고|메롱|들켰|비밀이|맞혀|맞춰 봐|속았|히히|후후|킥킥|ㅋㅋ"),
    ("화남", r"화가 나|화났어!|화나네|그만해|진짜 싫|짜증|하지 말랬|너무하잖아|됐거든"),
    ("슬픔", r"미안|속상|슬퍼|걱정돼|아쉽|아쉬워|서운|울 것|힘들|눈물|괜찮아\?"),
    ("놀람", r"깜짝|설마|진짜[!?]|정말[!?]|어떻게 알|뭐라고|대박|헉|말도 안 돼|[!?][!?]|^(어|헐|뭐|응)[!?]"),
    ("기쁨", r"기쁘|신나|신난|축하|드디어|진짜 좋|고마워!|해냈|만세|됐다!|해냈어|성공!|좋아!|와[!,]|너무 좋|하하|아싸|최고|재밌다"),
    ("미소", r"고마|반가|괜찮아[.!]|좋아|잘했|다행|좋겠다|같이 가|맘에 들어|마음에 들어|덕분|기대돼|응[,!]|ㅎㅎ"),
)
_ACTION = (
    ("공포", r"겁에 질|새파랗게 질|무서워서|겁먹"),
    ("경악", r"경악|입을 다물지 못"),
    ("졸림", r"하품|꾸벅꾸벅|눈이 감"),
    ("울상", r"울상|눈물이 맺|훌쩍"),
    ("불평", r"투덜|불평"),
    ("활짝", r"활짝 웃|환하게 웃"),
    ("수줍", r"(?:볼|얼굴|귀끝|귓불|뺨).{0,7}(?:붉|빨개|달아|가렸)|고개를 숙|시선을 피|수줍|쑥스럽"),
    ("당황", r"당황|허둥|말을 더듬|손사래|안절부절"),
    ("장난", r"윙크|장난|씰룩|씨익|키득|한쪽 눈을 감|씩 웃"),
    ("화남", r"노려|발끈|눈을 흘|눈살을 찌푸|화가 난"),
    ("슬픔", r"시무룩|울먹|눈물|풀이 죽|한숨|어깨가 처|고개를 떨"),
    ("놀람", r"움찔|깜짝|눈이 커|눈을 (?:동그랗|크게)|화들짝|입을 떡|깜빡"),
    ("웃음", r"웃음을 터|웃음이 터|소리 내어 웃|깔깔|배를 잡고 웃"),
    ("토라짐", r"토라|입술을 삐죽|볼을 부풀"),
    ("기쁨", r"활짝|환하게|신이 나|박수를"),
    ("미소", r"미소|살짝 웃|빙긋|방긋|고개를 끄덕|웃었다|웃으며|웃는다"),
    ("기본", r"진지|표정을 지|웃음을 거|입을 다물"),
)
_PRAISE = re.compile(r"(?:너(?:는|랑|도)?|넌|네가|오늘따라).{0,10}(?:귀엽|귀여|예쁘|예뻐|멋있|멋지)|너랑 있으면|(?:네가|너를|널) 좋아(?:해|했|[.!?]|$)|보고 싶었어")
_LISTEN = (("수줍", _PRAISE), ("미소", re.compile(r"고마워|덕분에|잘했어|같이 가자|괜찮아[.]")),
           ("슬픔", re.compile(r"무서웠어|속상했|힘들었|울고 싶|다쳤어|아팠어")))

_EN_CUES = {
    "neutral":"기본", "smiling":"미소", "happy":"기쁨", "joy":"기쁨", "surprised":"놀람",
    "sad":"슬픔", "teasing":"장난", "playful":"장난", "angry":"화남", "shy":"수줍",
    "blush":"수줍", "blushing":"수줍", "laughing":"웃음", "pouting":"토라짐", "flustered":"당황",
    "sleepy":"졸림", "grinning":"활짝", "crying":"울상", "annoyed":"불평", "shocked":"경악", "scared":"공포",
}
_EN_SPEECH = (
    ("공포", r"i'm scared|that's terrifying|creeps me out"),
    ("경악", r"you did what|no way[!?]{2}|oh my (?:god|gosh)!"),
    ("졸림", r"yawn|so tired|fell asleep|sleepy|dozed off"),
    ("울상", r"i might cry|in tears|tearing up"),
    ("화남", r"that's (?:rude|mean)|don't talk to me like that|i'm (?:angry|mad)|too far|stop it!"),
    ("불평", r"that (?:really )?hurt|not fair|unfair|out of line"),
    ("토라짐", r"you forgot|i'm disappointed|you always do that"),
    ("당황", r"oh no|wait a second[!?]|oops|wrong (?:person|chat)|i didn't mean"),
    ("수줍", r"i miss you|i like you|blush|embarrass|butterflies|heart's racing|flustered"),
    ("웃음", r"\b(?:hahaha|aha+h+a+|lol|lmao)\b|can't stop laughing"),
    ("장난", r"\bhaha\b|kidding|just teasing|caught me|it's a secret|guess what"),
    ("슬픔", r"i'm sorry|i'm worried|i'm sad|i feel awful|i'm upset"),
    ("놀람", r"really\?|wait, what|how did you know|seriously\?|\bwhoa\b"),
    ("활짝", r"made my day|so happy|i love it!"),
    ("기쁨", r"awesome|we did it|yay|congrats|congratulations|can't wait|thanks!|great!"),
    ("미소", r"thank|nice|i'm glad|i'd love|sounds good|well done"),
)
_EN_ACTION = (
    ("수줍", r"blush|cheeks?.{0,14}(?:pink|red)|looked away"),
    ("화남", r"glare|scowl|clenched"),
    ("웃음", r"laugh|giggl"),
    ("활짝", r"grin|beam"),
    ("미소", r"smil|nod"),
    ("슬픔", r"frown|sigh|downcast"),
    ("당황", r"stammer|flustered|startled"),
)
_EN_LISTEN = (("수줍", r"you're (?:cute|pretty|beautiful)|i like you|i miss you"),
              ("미소", r"thanks|thank you|well done|let's go"), ("슬픔", r"i'm hurt|i'm sad|i'm upset"))


def infer(text, kind, prior):
    """kind is speech, action or listen. A quiet line can let a big beat settle."""
    if en.has_words(text):
        rules = _EN_ACTION if kind=="action" else _EN_LISTEN if kind=="listen" else _EN_SPEECH
        for mood, pattern in rules:
            if re.search(pattern, en.norm(text)):
                return mood
    rules = _ACTION if kind=="action" else _LISTEN if kind=="listen" else _SPEECH
    for mood, pattern in rules:
        if re.search(pattern, text):
            return mood
    if kind!="speech":
        return prior
    if prior in ("수줍","웃음","기쁨","장난","활짝"):
        return "미소"
    if prior=="미소" and not re.search(r"진지|근데|그런데|사실|잠깐", text):
        return prior
    return "기본"

def target(role, speaker, onstage, cast, text, cue):
    if speaker in onstage:
        return speaker
    if role not in ("N","P") or not onstage:
        return None
    if len(onstage)==1 and cue in FACES:
        return onstage[0]
    if role=="N" and re.match(r"^(?:나[는도]|내[가 ]|선생님|친구 [ABC])", text):
        return None
    if len(onstage)==1:
        return onstage[0]
    named=[]
    for i in onstage:
        name=cast[i]["name"]
        if name in text or len(name)>2 and name[1:] in text or en.enabled() and en.mentions(name,text):
            named.append(i)
    return named[0] if len(named)==1 else None

# Stable per turn. Reopening the phone or reloading a save must not reroll.
_ACCENTS = (
    (r"너무해|좀 심|무시|또 나만|맨날 나만|기분 나쁘|화났|말 함부로", ("불평","화남","토라짐")),
    (r"마음이 상|마음에 걸|섭섭|서운|속상|아쉽|기다렸는데", ("슬픔","토라짐","울상")),
    (r"(?:^|너 |널 |네가 |벌써 |나도 )보고 싶|두근|설레|부끄|쑥스럽|좋아해|네 생각|입 맞|손잡", ("수줍","미소","당황")),
    (r"하하|ㅋㅋ|농담|장난|재밌|들켰|비밀|놀리|맞혀|바보", ("장난","웃음","활짝")),
    (r"좋아[.!~]|신나|신난|드디어|고마워|반가|해냈|이겼|기대|좋지|신기|최고|진짜 좋", ("기쁨","활짝","미소")),
    (r"헉|깜짝|진짜[?]|정말[?]|설마|어떡해|어라|뭐야[!?]|어떻게 알았", ("놀람","당황","경악")),
    (r"무서워|소름 돋|저 소리 뭐야|오싹", ("공포","경악","놀람")),
    (r"졸려|하품|피곤|잘 자|좋은 꿈", ("졸림","미소")),
)


def accent(text, mood, previous, beat):
    if mood not in ("기본","미소") and mood != previous:
        return mood
    # Limit repeats but don't switch emotional direction on a held pose.
    accents = _ACCENTS
    if en.has_words(text):
        accents = (
            (r"so mean|unfair|hurt|too far", ("불평","화남","토라짐")),
            (r"miss you|blush|butterflies|heart's racing", ("수줍","미소","당황")),
            (r"hah|laugh|teasing|guess what|kidding|lol", ("장난","웃음","활짝")),
            (r"glad|thanks|awesome|did it|excited|love it|happy", ("기쁨","활짝","미소")),
            (r"really\?|how did you|whoa|what\?!", ("놀람","당황","경악")),
            (r"tired|sleep|good night", ("졸림","미소")),
        )
    for pattern, options in accents:
        if not re.search(pattern, text, re.I):
            continue
        if mood not in ("기본","미소") and mood not in options:
            return mood
        value=zlib.crc32((str(beat)+text).encode("utf-8"))
        if value % 100 < (85 if previous==mood else 65):
            candidates=[m for m in options if m!=previous and m!=mood]
            if candidates:
                return candidates[(value // 100) % len(candidates)]
        break
    return mood


def resolve(role, text, cue, old_face, beat=None):
    previous = next((name for name, index in FACES.items() if index==old_face), "기본")
    kind = {"N":"action", "P":"listen"}.get(role, "speech")
    if kind!="listen" and any(w in text for w in ("꽈당","쿠당탕","철퍼덕")):
        return FACES["놀람"], "꽈당"
    mood = cue if cue in FACES else infer(text, kind, previous)
    # A model can default to [기본] or [미소] on every line. A clear change
    # in the speaker's words should still register after a neutral beat.
    if kind=="speech" and ((cue in ("기본","미소") and (beat is not None or previous in ("기본","미소")))
                           or (beat is not None and cue==previous=="기쁨")):
        inferred=infer(text,kind,previous)
        if inferred not in ("기본","미소"):
            mood=inferred
    if beat is not None and kind=="speech" and cue in ("","기본","미소","기쁨"):
        mood=accent(text,mood,previous,beat)
    return FACES[mood], motion(mood, previous)

def motion(mood, prior):
    if mood==prior:
        return ""
    return "" if mood in ("기본","미소") else mood
