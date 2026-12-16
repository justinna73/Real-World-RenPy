"""Choose one background for each line of a visit. Save the returned stage."""
import rw_locale
import rw_en_story as en_story
import re
import unicodedata


# Opening landmarks, followed by the ordered stops. Each stop has a phrase
# for the writer, a line for the local script and terms indicating arrival.
_ROUTES = {
    "library": (
        r"대출대|반납대|검색대|서가사이|책장사이|안내데스크",
        ("아늑한 독서 공간",
         "책장 끝을 돌아서자 책 한 권씩 펴 놓기 좋은 자리가 나란히 비어 있었다.",
         r"독서(?:공간|코너|자리|의자)|책읽는자리|열람(?:석|실)|책을?펼|책을?펴놓|책한권씩펴|시집|책갈피|안락의자"),
    ),
    "pool": (
        r"수영레인|레인끝|출발대|기록표|입장권|매표소|탈의실",
        ("실내 물미끄럼틀 앞",
         "물소리가 한층 크게 들리는 쪽으로 가니 굽이진 물미끄럼틀이 천장까지 닿을 듯했다.",
         r"워터슬라이드|물미끄럼틀|워터슬라이더|실내슬라이드|미끄럼틀"),
    ),
    "arcade": (
        r"집게|인형뽑기|농구(?:골대|게임|공)|골대|인형기계|동전교환",
        ("둘이 함께 북을 치는 리듬 게임기 앞",
         "박자를 따라 기계 사이를 빠져나가자 커다란 북 두 개가 나란히 놓여 있었다.",
         r"드럼|리듬게임|북채|북(?:을|이|소리|두개|치|앞|게임|두드)|연주버튼"),
    ),
    "cinema": (
        r"매표|매점|로비|포스터|예매|표를?끊|티켓창구|상영관밖",
        ("풍경이 스크린에 펼쳐진 상영관 안",
         "상영관에 들어서자 스크린 가득 펼쳐진 풍경이 어두운 좌석 위까지 빛을 비췄다.",
         r"객석|좌석|상영관(?:에|안|으로)|스크린|자막|상영이?시작|영화가?시작|엔딩크레딧"),
    ),
    "aquarium": (
        r"유리터널|수중터널|터널안|가오리|상어|열대어|대형수조",
        ("펭귄들이 모여 있는 수조 앞",
         "모퉁이를 돌자 펭귄 한 마리가 얼음 끝에서 물속으로 미끄러졌다.",
         r"펭귄|극지관|빙판위|얼음위"),
        ("빛을 머금은 해파리 전시실",
         "조금 더 안쪽으로 들어가니 푸른빛을 머금은 해파리들이 천천히 떠올랐다.",
         r"해파리|젤리피시|젤리피쉬"),
    ),
    "fun": (
        r"매표소|정문|광장|찻잔|티컵|바이킹|롤러코스터|기념품점",
        ("장식이 화려한 회전목마 앞",
         "음악을 따라 걷다 보니 금빛 장식 사이로 회전목마의 말들이 하나씩 모습을 드러냈다.",
         r"회전목마|목마(?:가|의|와|에|를|앞|한마리)|말안장|마차"),
        ("놀이공원이 내려다보이는 대관람차 곤돌라 안",
         "대관람차에 올라 문이 닫히자 발아래로 조금 전까지 걷던 길이 보였다.",
         r"대?관람차|곤돌라|놀이공원이?한눈에|발아래로?놀이공원"),
    ),
    "stadium": (
        r"타석|마운드|응원석|응원단장|홈런|타구|담장|투수|타자|매표소",
        ("간식 가게가 이어진 구장 안쪽 통로",
         "관중석 뒤 통로로 나오자 간식 가게들이 줄지어 있었다. 고소한 냄새가 먼저 발을 붙들었다.",
         r"간식|매점|먹거리|노점|푸드코트|핫도그|치킨|팝콘|떡볶이|어묵|튀김"),
        ("경기장 전체가 보이는 상단 관중석",
         "계단을 끝까지 올라가자 내야와 외야가 한눈에 들어왔다.",
         r"상단|상층|위층|윗층|맨윗줄|높은관중석|상부관중석|꼭대기|내야와외야|구장이?한눈에"),
    ),
    "botanical": (
        r"화분|식물도감|온실입구|벤치|야자수|나비|나뭇잎에",
        ("연못 위에 놓인 작은 다리",
         "잎이 우거진 길을 지나자 연못 위로 작은 다리가 놓여 있었다.",
         r"연못|수련|연꽃|징검다리|나무다리|구름다리|물위의?다리|작은다리|보행교|잉어"),
        ("나무 꼭대기와 눈높이가 맞는 공중 산책로",
         "경사로를 따라 공중 산책로에 오르니 아까 올려다본 나무 꼭대기가 코앞이었다.",
         r"스카이워크|공중(?:산책로|길|데크|통로)|하늘(?:길|다리|산책로)|나무(?:꼭대기|위로)|수관길"),
    ),
    "museum": (
        r"로비|안내데스크|매표|팸플릿|입장권|기념품점|정문",
        ("벽에 그림 액자가 걸린 전시실",
         "전시실에 들어서니 벽을 따라 늘어선 액자마다 다른 빛이 들었다.",
         r"액자|회화|유화|전시실|그림앞|그림이?걸|초상화|벽에걸린|캔버스"),
        ("야외 조각이 놓인 옥상 정원",
         "옥상 정원으로 통하는 문을 밀자 잔디 위로 조각상의 긴 그림자가 드리워졌다.",
         r"옥상|야외조각|조각(?:상|정원|공원)|조형물|루프톱|루프탑"),
    ),
    "beach": (
        r"백사장|파라솔|물놀이|서핑|모래성|해수욕장입구",
        ("조가비가 보이는 갯바위 물웅덩이 옆",
         "모래가 끝나는 곳에 갯바위가 드러났다. 얕은 물웅덩이마다 작은 조개껍데기가 반짝였다.",
         r"갯바위|물웅덩이|조수웅덩이|조개|조가비|소라(?:게|껍)|고둥|게한마리|바위틈|바위사이"),
        ("빨간 등대 앞",
         "물가를 따라 조금 더 걸으니 빨간 등대가 보였다.",
         r"등대|방파제|등탑"),
    ),
}


# Give authored dates a cue between beats rather than cutting midway
# through a problem, swimming a lap, or watching a film.
_LOCAL_CUTS = {
    ("library","공부"): (1,"창가 탁자에 문제집 두 권을 펼쳤다. 그 애가 틀린 문제마다 붙여 둔 노란 쪽지가 보였다."),
    ("cinema","영화 관람"): (1,""),
    ("arcade","게임"): (1,"리듬 게임기 옆에 불이 번쩍였다. 화면 속 두 캐릭터가 동시에 이쪽을 보며 손을 흔들었다."),
    ("pool","수영"): (1,"미끄럼틀 옆으로 짧은 수영 구간이 보였다. 이쪽은 물살이 잔잔했다."),
    ("stadium","야구 관람"): (5,"공수 교대 시간에 간식을 사러 나왔다. 줄을 기다리면서도 둘 다 자꾸 중계 화면을 올려다봤다."),
}


def local_cut(place, intent, pos):
    key = "공부" if (intent or "").endswith("공부") else intent
    cue = _LOCAL_CUTS.get((place,key))
    if cue:
        target, bridge = cue
        if rw_locale.english():
            bridge = ""
        return (2, bridge or transition(place,2)) if pos >= target else (1, "")
    return None


def direction(place):
    """Append to either half's generation request. Never expose file names."""
    route = _ROUTES.get(place)
    if not route:
        return ""
    second = route[1][0]
    after = ("선택에 먼저 반응한 뒤 후반 중간에 " + route[2][0] + "에 도착해 이야기를 마친다."
             if len(route) == 3 else "선택 뒤에도 그곳에서 계속 이야기한다.")
    return ("\n장소 이동은 현재 쓰는 부분에만 반영한다. 전반은 두 사람이 만나는 데서 시작해 중간에 "
            + second + "에 도착한다. " + after +
            " 이동할 때 눈앞에 보이는 것을 한 줄로 묘사한다. 지난 이동을 반복하지 않는다.")


def transition(spot, new_stage):
    """Optional authored narration for an offline move, once per stage."""
    if rw_locale.english():
        return en_story.transition(spot, new_stage)
    route = _ROUTES.get(spot)
    return route[new_stage-1][1] if route and 2 <= new_stage <= len(route) else ""


_FUTURE = re.compile(r"나중에|다음에|이따가?|언젠가|가볼까|가볼래|가보자|갈래|갈까|갈거|가고싶|가자(?:$|[.!?…])|갈예정|아직멀")
_AT_SCENE = re.compile(r"도착|들어서|다다르|다가서|보였|눈앞|걸어오|나타났|펼쳐졌|문이닫")
_WALK = re.compile(r"모퉁이|걸음을?옮|따라걸|계단을?(?:올|내)|가다보니|길을?지나|통로를?지나|발길을?돌")


def step(place, phase, pos, total, body, current, first=False):
    """Return a monotone one-based stage for a zero-based displayed row.

    total is only the currently buffered row count. Never infer that a tiny
    initial chunk is the end of the outing. Carry current across the choice.
    """
    route = _ROUTES.get(place)
    if not route:
        return 1
    stage = max(1, min(len(route), int(current or 1)))
    if phase not in ("out", "end") or stage == len(route):
        return stage
    after = phase == "end"
    if not after and (pos <= 0 or stage >= 2):
        return stage
    text = re.sub(r"\s+", "", unicodedata.normalize("NFC", body or ""))
    target = route[stage][2]
    previous = route[0] if stage == 1 else route[stage-1][2]
    arrived = bool(_AT_SCENE.search(text))
    planned = bool(_FUTURE.search(text)) and not arrived
    # A direct sighting is stronger than line progress. A suggestion to visit
    # somewhere later is not an arrival, even if it contains the right noun.
    if re.search(target, text) and not planned:
        return stage + 1
    size = max(pos+1, total or 0)
    if after:
        # The first player line usually finishes a thought from the old view.
        # Reserve the last two beats for a short ending after a skipped page.
        if stage == 1:
            due = pos >= 1 or size <= 2
        else:
            due = pos >= max(1, min(9, size//2))
        must_move = size >= 2 and pos >= size - (len(route)-stage)
    else:
        # Delay the default cut while the first meeting is introducing people.
        minimum = 4 if first and size >= 8 else 2
        due = pos >= max(minimum, min(13 if first else 10, size//2))
        must_move = False
    if must_move:
        return stage + 1
    if planned or re.search(previous, text):
        return stage
    if due or (pos >= 1 and _WALK.search(text)):
        return stage + 1
    return stage
