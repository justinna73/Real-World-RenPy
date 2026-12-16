"""Fictional Korean names for new classmates. Jiwoo belongs to the script.

Original hand-curated pools and gameplay weights, under the game's license.
No personal records, third-party name lists or statistics tables are bundled.
We checked typical spellings for the age group and approximate family-name
frequency against these aggregate sources. Individual names are not claims
about gender or exact observed frequencies.

* https://efamily.scourt.go.kr/index.jsp (상위 출생신고 이름 현황)
* https://ireumdamgi.com/ranking/2010-f.html
* https://name-stats.com/ranking/2010/girl
* https://www.census.go.kr/sub/ehpp/eb/ehppeb100m02?bbsId=5Gjs7AfjvtILbzUSfZ0S&pstId=PST_0000000000001732
* https://koreanname.me/surname
"""

_COMMON = tuple("""
가영 가현 가연 가은 가희 가윤 겨울 규리 나경 나래 나라 나영 나연 나윤 나은 나현
다경 다빈 다영 다연 다윤 다은 다인 다현 다혜 다희 다솔 단비 리나 민경 민아 민영
민지 민채 민정 민희 미나 보라 보경 보영 보람 보미 서연 서영 서은 서하 서현 서희
선영 세아 세연 세영 세은 세린 세희 세나 소라 소민 소영 소연 소윤 소율 소은 소정
소진 소현 소희 소원 수경 수아 수연 수영 수지 수진 수정 수빈 수희 슬기 슬아 시아
시연 시은 아라 아린 아영 아현 여름 예나 예림 예린 예빈 예서 예슬 예원 예은 예지
예진 예주 예영 예솔 연아 연서 유나 유리 유진 유빈 유정 유경 유림 유미 유이 유주
유라 유채 윤아 윤지 윤채 윤슬 은경 은별 은비 은서 은아 은영 은지 은채 은진 은정
은혜 은솔 은하 은희 이슬 이나 주아 주은 주희 지아 지연 지영 지은 지유 지혜 지현
지희 지예 지효 채연 채영 채은 채린 채아 채원 채윤 채희 채현 채민 태연 하영 하은
하연 하린 하윤 하경 하나 해린 해인 해나 해원 현아 현주 현지 현정 혜리 혜림 혜민
혜빈 혜원 혜인 혜진 혜정 혜연 혜영 희연 희정 희수 효린 효정 효은 효진 효주 효원
""".split())

_OTHER = tuple("""
가경 가령 가린 가림 가민 가빈 가솔 가엘 가예 가원 가율 가인 가혜 경란 경미 경빈
경서 경아 경은 경하 경혜 경화 경희 고운 고은 규나 규림 규빈 규아 규연 규은 규혜
금비 금아 나리 나린 나미 나봄 나빈 나슬 나엘 나예 나원 나율 나정 나진 나희 다나
다래 다린 다림 다미 다민 다솜 다슬 다애 다엘 다예 다원 다율 다임 다정 다채 다해
단아 단희 도아 도연 도은 도이 도희 라나 라라 라미 라빈 라엘 라연 라영 라윤 라율
라은 라임 려원 려진 로나 로라 로미 로아 로은 로하 로희 루나 루리 루미 루시 루아
리라 리빈 리아 리엘 리연 리예 리원 리윤 리은 리진 리하 마리 마린 마야 매화 문정
문희 미경 미라 미란 미래 미령 미리 미림 미선 미소 미연 미영 미유 미정 미주 미진
미향 미현 미혜 미희 민령 민서 민선 민설 민솔 민예 민주 민하 민혜 민효 별아 별하
보나 보리 보배 보빈 보아 보연 보윤 보은 보현 보혜 보희 봄이 비아 비주 빛나 사나
사라 사랑 사빈 새나 새라 새롬 새린 새미 새별 새봄 새빈 새빛 새은 새하 새희 서경
서나 서라 서란 서령 서리 서린 서림 서미 서빈 서아 서예 서원 서윤 서율 서인 서정
서혜 선경 선미 선빈 선아 선연 선예 선하 선혜 선화 선희 설리 설빈 설아 설영 설윤
설은 설이 설하 설희 세경 세라 세란 세리 세림 세미 세빈 세정 세하 소담 소리 소린
소림 소미 소별 소빈 소예 소이 소향 소혜 솔미 솔비 솔빈 솔아 솔이 솔지 솔희 송아
송연 송이 송하 송희 수련 수림 수미 수안 수애 수예 수윤 수인 슬비 슬빈 슬이 슬혜
슬희 승미 승아 승연 승희 시나 시라 시린 시영 신비 신혜 아람 아름 아리 아림 아미
아민 아빈 아연 아윤 아율 아인 아정 아진 아희 안나 안희 애나 애리 애린 애진 여경
여빈 여울 여원 여은 여진 연경 연미 연빈 연정 연주 연지 연진 연채 연하 연화 연희
영미 영서 영아 영은 영주 영지 영채 영희 예경 예담 예라 예랑 예령 예리 예미 예선
예솜 예아 예윤 예율 예인 예채 예하 예희 우리 유선 유솔 유아 유연 유영 유하 유혜
유희 윤경 윤나 윤미 윤서 윤선 윤영 윤정 윤주 윤진 윤하 윤혜 윤희 은교 은나 은미
은빈 은선 은설 은예 은유 은율 은주 은현 은화 이라 이랑 이레 이린 이솔 이연 이영
이희 인경 인아 인영 인예 인정 인혜 인희 재아 재은 재이 재인 재희 정란 정미 정아
정연 정영 정윤 정은 정인 정혜 정희 제니 제인 주경 주나 주리 주린 주미 주빈 주연
주영 주혜 지나 지선 지애 지윤 지율 진경 진아 진주 진희 채경 채나 채령 채리 채림
채빈 채서 채율 채이 채인 채정 초록 초롱 초아 초연 초원 초은 초희 태리 태린 태미
태은 태희 하늘 하늬 하령 하리 하림 하빈 하서 하솔 하예 하율 하임 하희 한나 한별
해랑 해리 해림 해미 해빈 해솔 해연 해영 해윤 해은 해주 해희 향기 향미 현경 현미
현영 현희 혜경 혜교 혜나 혜란 혜령 혜린 혜미 혜서 혜선 혜윤 혜은 혜주 혜지 혜희
화연 화영 화정 효경 효리 효림 효민 효빈 효서 효선 효아 효연 효영 효인 효지 효현
효희 희경 희나 희라 희림 희선 희아 희영 희원 희은 희주 희진
""".split())

GIVEN_NAMES = _COMMON + _OTHER
_GIVEN = frozenset(GIVEN_NAMES)
_WEIGHTS = dict(
    김=215, 이=147, 박=84, 최=47, 정=44, 강=24, 조=22, 윤=21, 장=20, 임=18,
    한=16, 오=15, 서=15, 신=15, 권=14, 황=14, 안=14, 송=14, 전=13, 홍=12,
    고=10, 유=10, 문=9, 손=9, 양=9, 류=8, 배=8, 백=7, 허=7, 남=6,
    심=6, 노=5, 하=5, 나=4, 성=4, 차=4, 주=4, 구=4, 우=4, 곽=4,
    민=3, 진=3, 지=3, 엄=3, 변=3, 채=2, 방=2, 원=2, 천=2, 공=2,
    함=2, 염=2, 여=2, 현=2, 반=1, 옥=1, 육=1, 설=1, 기=1, 추=1,
)
SURNAMES = tuple(_WEIGHTS)
_FAMILY_BAG = tuple(s for s, weight in _WEIGHTS.items() for _ in range(weight))

# Avoid accidental wordplay and the protagonist's fixed classmate.
_AVOID = frozenset("고소영 고아라 구하라 이효리 김연아 박보영 김태희 신세경 송혜교 전지현 이영애 김혜수 손예진 오나라".split())


def valid(fullname):
    """Accept only names that can be rolled by this generator."""
    return (isinstance(fullname, str) and len(fullname) == 3
            and fullname[0] in _WEIGHTS and fullname[0] != fullname[1]
            and fullname[1:] not in ("도유", "도윤", "지우")
            and fullname[1:] in _GIVEN and fullname not in _AVOID)


NAMES = [s + given for given in GIVEN_NAMES for s in SURNAMES if valid(s + given)]


def pick(rng, excluded_names=()):
    """Prefer distinct given names, relaxing that rule only on exhaustion."""
    if isinstance(excluded_names, str):
        excluded_names = (excluded_names,)
    excluded = set(excluded_names or ())
    used = {name[-2:] for name in excluded if isinstance(name, str)}
    for _ in range(48):
        given = rng.choice(_COMMON if rng.randrange(4) else _OTHER)
        if given not in used:
            full = rng.choice(_FAMILY_BAG) + given
            if valid(full):
                return full
    candidates = [name for name in NAMES if name[1:] not in used]
    if not candidates:
        candidates = [name for name in NAMES if name not in excluded]
    if not candidates:
        raise ValueError("사용할 수 있는 이름을 모두 사용했어요.")
    return rng.choice(candidates)
