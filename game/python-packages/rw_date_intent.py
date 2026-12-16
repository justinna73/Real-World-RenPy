"""Purpose of an agreed RINE outing. Only fixed labels cross the save boundary."""
import re

import rw_extra
import rw_persona
import rw_en_ai as en


_PLACES = dict(rw_extra.PLACES, living="거실", bedroom="내 방", school="학교", classroom="교실",
               park="수국공원", playground="별빛 놀이터", river="강변 산책로", station="서울숲역",
               market="빵집 거리", hill="노을 전망대", alley="수국 골목")
_SUBJECTS = ("수학", "영어", "한국사", "국어", "과학", "사회")
_STUDY = ("같이 공부", "시험 공부", "숙제 공부") + tuple(name + " 공부" for name in _SUBJECTS)
# (recognized activity, purpose at the date, past-tense diary fact)
_ACTIVITIES = {
    "문제집 사기": (r"(?:문제집|참고서|교재).{0,8}(?:사[자러고볼야줄]|살래|살까|살거|고르|고를|구매)",
                 "서로 필요한 문제집의 문제와 해설을 비교하고 한 권을 고르는 과정", "같이 살 문제집을 골랐다."),
    "책 사기": (r"(?:(?<!산)책|만화책|소설|서적)(?!상|로).{0,8}(?:사[자러고볼야줄]|살래|살까|살거|고르|고를|구매)",
              "살 책을 고르며 서로 다른 취향과 딱 맞는 한 권을 발견하는 과정", "서로의 취향을 비교하며 살 책을 골랐다."),
    "독서": (r"독서|(?:(?<!산)책(?!상|로)|만화|소설).{0,6}(?:읽|보자|볼까|볼래)", "같은 책을 읽다가 서로 다른 대목에 눈길이 가는 일", "책을 읽고 인상 깊은 대목을 나눴다."),
    "산책": (r"산책(?!로)|걷(?:자|고|기|는|다가|다|하|으)|걸(?:을|어)|한바퀴(?:돌|돌자)|바람쐬",
             "나란히 걸으며 발걸음과 눈길이 달라지는 작은 순간", "함께 걸으며 주변 풍경을 살폈다."),
    "게임": (r"게임(?!센터|장)|겜(?:하|할|해)|오락(?:실|하|할)|아케이드|게임센터|오[xX]워치|오버워치",
             "함께 게임 한 판을 하며 서로의 플레이를 보고 호흡을 맞추는 일", "게임 한 판을 하며 호흡을 맞췄다."),
    "야구 관람": (r"야구(?:장|를?보|를?볼|직관|경기)|직관", "야구 경기의 결정적인 타구 한 번과 각자의 반응", "야구 경기를 보며 함께 응원했다."),
    "수영": (r"수영", "수영장에서 서로의 호흡에 맞춰 한 구간을 헤엄치는 일", "서로 속도를 맞춰 수영했다."),
    "운동": (r"운동(?!장)|달리|뛰(?:자|러|어|고|기)|러닝|런닝|조깅|스트레칭|체력단련",
             "함께 운동하며 몸을 풀고 무리하지 않는 속도를 맞추는 일", "운동하며 서로 속도를 맞췄다."),
    "영화 관람": (r"영화|극장", "영화 한 편을 보고 같은 장면을 다르게 받아들인 이유", "같이 본 영화의 한 장면에 대해 이야기했다."),
    "사진 찍기": (r"사진.{0,7}찍|사진촬영|셀카|인생네컷", "둘만의 사진을 구상하고 찍어 마음에 드는 한 장을 고르는 일", "함께 사진을 찍고 한 장을 골랐다."),
    "간식 먹기": (r"(?:빵(?!집)|디저트|간식|케이크|아이스크림).{0,7}(?:먹|사|고르|고를)|간식타임",
                "함께 먹을 간식을 고르고 서로의 취향을 알아가는 일", "간식을 나눠 먹으며 서로의 취향을 알게 됐다."),
}
_MATCHERS = tuple((label, re.compile(rule)) for label, (rule, _, _) in _ACTIVITIES.items())
_SUBJECT = re.compile("|".join(_SUBJECTS))
_STUDYING = re.compile(r"공부|학습|복습|예습|스터디|문제(?:집)?(?:를|도|좀)?(?:같이|함께)?(?:풀|풀이)|"
                       r"시험(?:공부|준비|대비)|숙제|과제|수행평가|과외|암기|단어외우|오답노트")
_EXAM = re.compile(r"시험|중간고사|기말고사|모의고사|내신")
_OFFER = re.compile(
    r"하자|하쟈|할래|할까|할랭|할생각|도와줄래|도와줘|알려줄래|외우자|외울래|외워볼|할수있|해보|해줄|해줘|해볼|어때|가자|가쟈|가볼|갈래|갈까|놀자|만나자|만날래|만날까|"
    r"보자|볼래|볼까|사자|살까|살래|걷자|걸을래|걸을까|뛰자|읽자|읽을까|읽을래|풀자|풀까|풀래|고르자|"
    r"찍자|찍을래|찍을까|먹자|먹을까|먹을래|데이트|가서|만나서|하러|사러|보러|먹으러|찍으러|읽으러|놀러|뛰러")
_NO = re.compile(
    r"취소|없던걸로|아니야|미루자|말자|말아|하지마|가기싫|싫어|싫다|싶지않|못가|못만나|못해|못하|못할|"
    r"안(?:해|가|갈|할|하|만나|볼|읽|살|할래|돼|될|되)|안(?:공부|먹|뛰|찍)|하지않|할수없|갈수없|어렵겠|다음에하자")
_REPLACE = re.compile(r"(?:하지|가지|보지)?말고(?!사)|대신(?:에)?|아니고")
_FOLLOW = re.compile(
    r"도서관|도서실|교실|공원|강변|한강|빵집|야구장|우리집|학교|역에서|서울숲|오락실|영화관|"
    r"몇시|(?:[0-9]+|한|두|세|네|다섯|여섯|일곱|여덟|아홉|열)시|오전|오후|[0-9]+:[0-9]+|"
    r"어디서|언제|거기서|그때|내일|모레|방과후|수업끝나|그렇게하자|그러자|그래|좋아|알겠|응|오케이|콜")
_SMALL = re.compile(r"했|하고있|하는중|잘해|잘하|잘봤|싫어해|좋아해|끝났|재밌|힘들|어려워|열심히해|잘봐|바빠")
_QUESTION = re.compile(r"뭐할|뭐하|어떤거|무슨공부|어떤공부|무슨과목|어느과목|어디서(?:볼|만날)|어디(?:로)?갈")


def is_study(intent):
    return intent in _STUDY


def _label(s, study_context=False):
    # A book purchase is a different activity from working through the book.
    for label, pattern in _MATCHERS[:2]:
        if pattern.search(s):
            return label
    subject = _SUBJECT.search(s)
    if _STUDYING.search(s) or (subject and (study_context or re.search(r"같이|해보|가르쳐|알려|도와|풀자|하자|할래|할까", s))):
        if subject:
            return subject[0] + " 공부"
        if _EXAM.search(s):
            return "시험 공부"
        if re.search(r"숙제|과제|수행평가", s):
            return "숙제 공부"
        return "같이 공부"
    if _EXAM.search(s) and re.search(r"준비|대비|공부", s):
        return "시험 공부"
    for label, pattern in _MATCHERS[2:]:
        if pattern.search(s):
            return label
    return ""


def _text(raw):
    return re.sub(r"\s+", "", raw) if isinstance(raw, str) else ""


def _parse(raw, old=""):
    s = _text(raw)
    if not s:
        return ""
    changed = _REPLACE.split(s)
    s = changed[-1]
    if not s or _NO.search(s):
        return ""
    # The activity before 'after' is a time reference, as in "공부 끝나고 산책하자".
    s = re.split(r"끝나(?:고|면)|끝난뒤|마치(?:고|면)|다하고|다한뒤", s)[-1]
    if "내일" in s and _SMALL.search(s.partition("내일")[0]):
        s = "내일" + s.partition("내일")[2]
    if re.search(r"어제|지난번|했(?:잖|어|다|던|지|었|네)", s):
        return ""
    if _SMALL.search(s) and not _OFFER.search(s):
        return ""
    label = _label(s, is_study(old))
    planned = _OFFER.search(s) or re.search(r"(?:우리|같이|함께|둘이).*(?:싶|할|해|하|놀|공부|산책|운동)", s)
    if label and (planned or old or len(changed)>1 or re.search(r"내일.*(?:같이|함께|에서|하자|하기|하러)", s)):
        if label == "같이 공부" and is_study(old) and len(changed)==1:
            return old
        return label
    if old and len(changed)==1 and _FOLLOW.search(s) and not label:
        return old
    return ""


def infer(words, prior=""):
    """Read a live invitation, optionally with one previous offer or pending label."""
    previous = prior if isinstance(prior, str) else ""
    if previous in _STUDY or previous in _ACTIVITIES:
        old = previous
    else:
        old = en.activity(previous) if en.has_words(previous) and not re.search("[가-힣]",previous) else _parse(previous)
    if en.has_words(words) and not re.search("[가-힣]",words):
        return en.activity(words, old)
    if not old and _QUESTION.search(_text(previous)):
        answer = _text(words)
        if answer and not _NO.search(answer) and not _SMALL.search(answer):
            return _label(_REPLACE.split(answer)[-1], "공부" in previous or "과목" in previous)
    return _parse(words, old)


def _purpose(intent):
    if is_study(intent):
        return {"같이 공부": "같이 공부", "시험 공부": "시험 공부", "숙제 공부": "숙제와 과제"}.get(intent, intent)
    return intent if intent in _ACTIVITIES else ""


def direction(place, intent):
    purpose = _purpose(intent)
    if not purpose:
        return ""
    target = _PLACES.get(place, "약속 장소")
    if is_study(intent):
        action = ("약속한 공부를 바로 시작한다. 교재의 구체적인 문제 하나를 놓고 서로 다른 풀이를 맞춰 본다. "
                  "한 사람이 막힌 대목을 다른 사람이 힌트로 풀어 주고 역할을 바꿔 본다. "
                  "책 구경이나 취미 얘기로 빠지지 않는다.")
    else:
        action = _ACTIVITIES[intent][1] + "에 집중한다."
    return (f"\nRINE에서 정한 목적은 ‘{purpose}’이고 장소는 {target}. " + action +
            " 선택지는 방금 한 활동에서 자연스럽게 잇는다. 이미 고른 대사 뒤라면 처음부터 다시 시작하지 말고 "
            "그 말에 대한 상대의 반응과 같은 활동의 뒷이야기를 쓴다.")


def fact(place, intent):
    if not _purpose(intent):
        return ""
    if is_study(intent):
        event = {"같이 공부": "둘이 공부하며 막힌 문제를 같이 풀었다.",
                 "시험 공부": "시험 공부를 하며 헷갈린 문제를 함께 짚었다.",
                 "숙제 공부": "숙제를 함께 풀어 봤다."}.get(intent, intent + "를 하며 풀이를 비교했다.")
    else:
        event = _ACTIVITIES[intent][2]
    return _PLACES.get(place, "약속 장소") + "에서 " + event


# Shared staging is tied to the actual location. Exercises can be solved on a
# notebook or a phone so a park meeting never turns into an indoor scene.
_SEATS = {
    "library": "도서관 입구에서 먼저 와 있던 그 애가 필통을 흔들었다. 나도 가방에서 문제집을 꺼내 보였다.",
    "living": "거실 탁자를 소파 쪽으로 바짝 당겼다. 필통 두 개만 올려도 벌써 비좁았다.",
    "school": "학교 자습실 창가에 자리가 두 개 남아 있었다. 의자를 붙이고 나란히 앉았다.",
    "classroom": "책상 두 개를 붙였다. 틈 사이로 연필이 자꾸 굴러들어 갔다.",
    "park": "공원 그늘 아래 탁자를 손수건으로 훔쳤다. 공책 위로 꽃잎 하나가 내려앉았다.",
    "river": "강변 벤치에 나란히 앉아 무릎에 공책을 폈다. 바람에 넘어가는 쪽을 필통으로 눌렀다.",
}
# One error, a chance to notice it together, and an opening for the player.
_EXERCISES = {
    "수학 공부": (
        "수학 문제 4번, 나랑 답 같아? 난 마이너스 삼인데.",
        "난 삼. 잠깐만, 우리 둘 다 마지막 줄까지 똑같은데?",
        "두 풀이를 포개듯 붙였다. 괄호 하나 앞에 나만 못 본 짧은 빼기 표시가 있었다.",
        "괄호 앞에 이거. 안에 있는 두 항 다 부호를 바꿔야 해.",
        "아, 그럼 내가 한쪽만 바꿨구나. 네 답이 맞네.",
        "같은 모양의 식을 하나 더 찾아서 답만 손으로 가렸다."),
    "영어 공부": (
        "영어 듣기 전에 이것 좀 봐 줘. 아이 엠 보링. 이러면 나 심심하단 거지?",
        "그럼 네가 재미없는 사람이라고 소개한 셈인데.",
        "눈이 동그래졌다. 나는 책에서 어미가 다른 두 단어를 나란히 짚었다.",
        "아, 내가 느끼는 거니까 보어드! 방금 나 혼자 엄청 솔직해질 뻔했네.",
        "이 문장은 확실히 외웠다. 시험 때 네 표정부터 떠오를 것 같아.",
        "다음 쪽엔 똑같이 헷갈리는 표현이 두 개 더 있었다."),
    "국어 공부": (
        "국어 문제에 ‘안’이랑 ‘않’이 나왔어. 나 맨날 여기서 멈춘다?",
        "앞에 들어가는 건 빼고 읽어 보자. ‘안 먹었다’에서 ‘안’을 없애면?",
        "빈칸 위에 손가락을 올렸다. 아래쪽 ‘먹지 않았다’에도 똑같이 해 봤다.",
        "‘먹었다’는 되는데 ‘먹지 았다’는 이상하잖아. 아, 이래서 구분이 되는구나.",
        "그래. 이번엔 네가 헷갈릴 만한 문장 하나 내 봐.",
        "공책 귀퉁이에 평소 자주 쓰는 문장이 하나 적혔다."),
    "과학 공부": (
        "과학 문제인데, 얼음이 물에 떠 있잖아. 다 녹으면 수면이 더 올라갈까?",
        "잠깐. 난 올라간다고 했는데 네 그림엔 선이 그대로네?",
        "종이에 물컵을 그렸다. 물속에 잠긴 얼음만 연필로 까맣게 칠했다.",
        "떠 있을 때 밀어낸 물의 무게가 이미 이 얼음 무게만큼이래.",
        "아, 녹아서 물이 돼도 그만큼이구나. 이제 그림 읽히네.",
        "이번에는 컵 바닥에 가라앉는 물체가 그려진 문제를 골랐다."),
    "한국사 공부": (
        "한국사 연표 덮고 해 보자. 한글을 만든 해랑 세상에 알린 해, 둘 중 언제가 1446년일까?",
        "어, 그때 만든 거… 가 아니라 반포했을 때지?",
        "작은 쪽지 두 장을 뒤집었다. 하나는 1443, 하나는 1446이었다.",
        "맞아. 난 두 개를 한 장에 써 놔서 계속 헷갈렸나 봐.",
        "그럼 한 쌍씩 따로 적어 놓고 순서를 섞어 보자.",
        "쪽지 여섯 장을 접어 섞고 각자 한 장씩 뽑았다."),
    "사회 공부": (
        "사회 시간에 기회비용 얘기했잖아. 포기한 걸 전부 더하는 거야?",
        "빵이랑 주스 중 하나만 살 돈이면, 둘 다 포기하는 건 아니잖아.",
        "보기 세 개 옆에 오늘 먹고 싶은 간식을 하나씩 그려 봤다.",
        "아, 안 고른 것 중에 제일 아쉬운 하나만 따지는 거구나.",
        "응. 난 방금 그린 빵이 제일 아쉽다.",
        "단순했던 보기 아래에 조건이 하나 더 붙은 문제가 기다리고 있었다."),
}

_REVIEW = (
    ("어디까지 풀었어? 난 여기서부터 두 개가 다 맞는 것 같아.",
     "나랑 정반대네. 난 두 개 다 틀린 것 같은데.",
     "한 줄씩 번갈아 읽다가 동시에 멈췄다. 문제 끝에 조그맣게 ‘옳지 않은 것’이라고 적혀 있었다.",
     "잠깐. 너도 ‘않은’에 밑줄 그어 놓고 그냥 지나간 거야?",
     "더 웃긴 건 두 번이나 그었다는 거지.",
     "보기 옆에 틀린 이유까지 두 줄로 적고, 같은 유형을 하나 더 골랐다."),
    ("해설 가려 봐. 네가 한 풀이인데 네 말로 다시 설명할 수 있어?",
     "여기서 이 조건을 쓰고, 그다음에… 어라.",
     "입으로 말하니 건너뛴 한 줄이 바로 보였다. 연필 끝이 빈칸에 멈췄다.",
     "첫 줄에 있는 숫자 하나 아직 안 썼어. 그걸 어디에 넣을까?",
     "아, 여기구나! 그래서 바로 다음 줄이 이렇게 되는 거네.",
     "빈칸을 채우고 공책을 돌렸다. 옆 페이지에는 똑같이 한 줄이 비어 있었다."),
)


def _study(place, intent, day):
    start = _SEATS.get(place, "둘이 나란히 앉아 공책을 폈다. 한쪽에 각자 오늘 풀 분량을 써 놓았다.")
    intro = {"시험 공부": "시험 범위에서 제일 많이 틀린 쪽부터 보자. 내 건 접힌 데가 다 거기야.",
             "숙제 공부": "숙제는 각자 풀고, 막힌 문제만 같이 보자. 답부터 말해 주면 반칙이야.",
             "같이 공부": "오늘 같이 공부하기로 했으니까, 서로 막힌 문제 딱 하나씩 맡아 주자."}.get(intent)
    result = [("N", start)]
    if intro:
        result.append(("F:미소", intro))
    exercise = _EXERCISES.get(intent, _REVIEW[day % len(_REVIEW)])
    result.extend(zip(("F:기본", "P", "N", "F:놀람", "P", "N"), exercise))
    result.append(("F:미소", "그럼 다음 문제는 어떻게 할까? 이번엔 누가 먼저 설명해 볼래?"))
    return result


def _book(place, intent):
    if place == "library":
        start = "도서관 검색대에서 소장 도서를 찾았다. 사기 전에 여기서 먼저 펼쳐 보기로 했다."
    else:
        start = "휴대폰에 서점 미리보기를 띄웠다. 작은 화면을 가운데 놓고 둘이 어깨를 붙였다."
    if intent == "문제집 사기":
        return [("N", start), ("F:기본", "문제집 하나만 사려고. 근데 이 두 권, 표지만 다르고 똑같은 거 아냐?"),
                ("P", "맨 뒤에 해설부터 보자. 난 혼자 풀다가 막히면 거기부터 보거든."),
                ("N", "같은 단원을 펼쳐 봤다. 한쪽은 풀이가 다섯 줄, 다른 쪽은 그림까지 반 페이지였다."),
                ("F:당황", "잠깐, 난 그림 보고서야 왜 저렇게 푸는지 알았어."),
                ("P", "그런데 얇은 쪽은 문제를 매일 조금씩 풀게 나눠 놨네."),
                ("F:미소", "우리라면 해설이 긴 거랑 매일 풀기 좋은 거, 어느 쪽이 더 나을까?")]
    return [("N", start), ("F:미소", "우리 책 사기 전에 첫 문장만 보고 골라 볼까? 제목은 내가 가려 줄게."),
            ("P", "첫 번째 거. 집에 오니까 모르는 강아지가 자고 있었다는 거."),
            ("F:장난", "너 두 번째 건 아직 듣지도 않았잖아."),
            ("N", "다른 책은 그 강아지 입장에서 쓴 것처럼 시작했다. 낯선 사람이 자기 집에 들어왔다는 첫 줄이었다."),
            ("P", "이거 나란히 놓고 보면 한 사건인데?"),
            ("F:웃음", "난 한 권만 살 건데 어떡해. 누구 얘기부터 들어 볼까?")]


_SCENES = {
    "독서": (
        "N 나란히 앉아 같은 책을 펼쳤다. 읽다가 궁금한 게 생기면 거기서 멈추기로 했다.",
        "F:기본 이 사람은 왜 열쇠를 들고 다니면서 맨날 뒷문으로 다니지?",
        "P 안에서 누가 기다리고 있어서? 들어가기 싫은가 봐.",
        "N 첫 장부터 거꾸로 넘겨 보니 앞문 옆에 작은 종이 하나 그려져 있었다.",
        "F:놀람 종이 울려서 그런 거 아냐? 안에 자는 사람이 있나 봐.",
        "P 난 첫 장을 그렇게 오래 봐도 그게 안 보였어.",
        "F:미소 답이 바로 다음 쪽에 있는 것 같은데, 먼저 맞혀 볼래?"),
    "산책": (
        "N 나란히 걷다 갈림길에 섰다. 한쪽은 햇볕이 들고 다른 쪽은 나무 그늘이 길었다.",
        "F:장난 우리 오늘은 길 고를 때 가위바위보 하지 말자. 너 맨날 주먹 내잖아.",
        "P 어, 지금도 이러고 있었는데.",
        "N 쥐었던 손을 펴자 손바닥 위로 조그만 그림자가 지나갔다. 나뭇가지에 새 두 마리가 앉았다.",
        "F:미소 쟤들 따라가 볼까? 어디까지 가나.",
        "N 마침 두 마리가 서로 반대 방향으로 날아갔다.",
        "F:웃음 …그러니까, 우리 어느 쪽으로 걸을까?"),
    "게임": (
        "N 동전을 반씩 나눠 쥐고 둘이 같이 할 만한 게임을 찾아봤다.",
        "N 협동 게임을 골랐다. 둘이 동시에 발판을 밟아야 문이 열리는데 계속 한 박자씩 어긋났다.",
        "F:당황 나 방금 분명히 셋에 눌렀는데!",
        "P 혹시 넌 셋 하고 누른 거야? 난 셋 할 때 눌렀어.",
        "N 이번엔 숫자 대신 서로 고개를 끄덕이는 순간을 보고 눌렀다. 처음으로 문이 열렸다.",
        "F:기쁨 됐다! 잠깐, 문 하나 더 있는데?",
        "P 이번엔 발판 하나가 계속 움직여.",
        "F:장난 움직이는 쪽은 누가 맡을래?"),
    "야구 관람": (
        "N 야구장 외야로 높이 뜬 공이 날아갔다. 자리에서 일어난 사람들 사이로 공이 사라졌다.",
        "F:놀람 넘어갔어? 나 진짜 하나도 안 보여!",
        "P 잠깐만. 저기 외야수 글러브 봐.",
        "N 외야수가 팔을 쭉 뻗은 채 공을 꺼내 보였다. 양쪽 응원석에서 서로 다른 탄성이 터졌다.",
        "F:웃음 나 홈런인 줄 알고 이미 팔 다 들었는데.",
        "P 난 그거 보고 따라 일어났어.",
        "F:장난 이번엔 네가 맞혀 봐. 다음 타구는 어떻게 될까?"),
    "수영": (
        "N 가볍게 어깨를 풀었다. 저쪽에서 튀는 물방울이 여기까지 날아왔다.",
        "N 수영장 벽을 짚고 나란히 서서 저쪽 끝까지 천천히 가 보기로 했다.",
        "F:미소 먼저 도착한 사람은 물장구 금지. 지난번에 물 엄청 먹었거든.",
        "P 그럼 아예 같이 도착하자. 출발은 네가 해.",
        "N 옆에서 푸른 물거품이 올라왔다. 돌아보느라 한 번 느려졌다가 다시 속도를 맞췄다.",
        "F:놀람 어? 거의 동시에 닿았다. 너 중간에 나 기다렸어?",
        "P 네가 보일 만큼만 천천히 가 봤어.",
        "F:기쁨 돌아갈 때는 누가 앞에서 속도를 맞춰 볼까?"),
    "운동": (
        "N 제자리에서 발목을 풀고 운동화 끈을 한 번 더 묶었다.",
        "F:미소 오늘은 대화가 끊기지 않을 정도로만 가볍게 뛰자.",
        "P 그거 좋다. 근데 왜 벌써 날 앞질러 가?",
        "N 한 바퀴도 채 돌기 전에 둘 다 숨이 찼다. 이번엔 먼저 걷고 열 걸음씩만 뛰었다.",
        "F:장난 여덟, 아홉, 열. 이제야 너한테 대답할 수 있겠어.",
        "P 나도 할 말 좀 모아 뒀는데.",
        "F:미소 한 번 더 뛸까? 아니면 걸으면서 그 얘기부터 들을까?"),
    "영화 관람": (
        "N 예매한 표를 꺼내 좌석을 확인했다. 뒤에서 세 번째 줄, 둘 다 좋아하는 통로 쪽이었다.",
        "N 영화가 끝나고 조명이 들어왔다. 옆자리에서 아직도 엔딩 음악에 맞춰 손끝이 움직였다.",
        "F:기본 맨 마지막에 주인공이 버스를 그냥 보내잖아. 너도 그럴 줄 알았어?",
        "P 난 탈 줄 알았어. 처음부터 계속 그 버스만 기다렸잖아.",
        "N 앞줄 사람들이 빠져나가고 스크린 아래에 마지막 이름이 사라졌다.",
        "F:미소 난 첫 장면에 있던 정류장 시계가 생각났어. 그땐 시곗바늘이 안 움직였거든.",
        "P 아, 그래서 마지막에 시계만 그렇게 오래 잡았구나.",
        "F:장난 네가 감독이면 마지막에 뭘 보여 주고 싶어?"),
    "사진 찍기": (
        "N 휴대폰을 세워 두고 자동 촬영을 눌렀다. 나란히 서자마자 찰칵 소리가 났다.",
        "F:당황 잠깐만, 나 아직 머리 묶고 있었는데!",
        "P 난 왜 한쪽 발만 바닥에 있지?",
        "N 사진을 확대하자 그제야 하나가 더 보였다. 둘 다 허둥대면서도 서로를 보고 웃고 있었다.",
        "F:미소 이거 지우려다가 멈췄어. 생각보다 마음에 들어서.",
        "P 그럼 이번엔 열 초로 놓고 한 장 더 찍자.",
        "F:장난 나도 널 따라 할래. 이번엔 어떤 표정 할 거야?"),
    "간식 먹기": (
        "N 간식 봉투를 열었다. 반으로 잘라 온 빵 두 조각 사이로 크림이 밀려 나왔다.",
        "F:장난 어느 쪽이 더 맛있는지 맞혀 봐. 겉은 똑같이 생겼거든.",
        "P 이쪽. 크림 색이 살짝 더 노래.",
        "N 한 입 베어 물자 레몬 향이 확 퍼졌다. 맞은편에서도 동시에 눈을 질끈 감았다.",
        "F:웃음 아, 내 것도 레몬이야! 그럼 다른 맛은 어디 갔지?",
        "N 봉투 바닥에서 반듯하게 포장한 작은 빵이 하나 더 나왔다.",
        "F:미소 이건 먼저 맛볼래? 아니면 아까처럼 반씩 먹을까?"),
}


def offline(place, intent, person, day):
    """A local scene, ending at a question. No rewards or fictional inventory writes."""
    if en.enabled():
        import rw_en_story
        return rw_en_story.intent(place,intent,person,day)
    if is_study(intent):
        lines = _study(place, intent, day)
    elif intent in ("책 사기", "문제집 사기"):
        lines = _book(place, intent)
    elif intent in _SCENES:
        lines = [row.split(" ", 1) for row in _SCENES[intent]]
    else:
        return []
    return [(place, role, rw_persona.style(person or {}, text) if role.startswith("F:") else text)
            for role, text in lines]
