"""Short Seoul scenes. The caller chooses event indices with Ren'Py's saved RNG."""
import rw_locale
import rw_en_story as en_story
import rw
import rw_persona as persona
import rw_school_text as campus
from datetime import date, timedelta

# Model the fictional school's calendar on Seoul's 가재울고, NEIS 2026.
# https://school.zzxxccvv.com/s/서대문구-가재울고등학교/schedule/2026
# July 21 is the closing ceremony. Classes resume on August 14.
START = date(2026, 3, 3)
SUMMER_START = (date(2026, 7, 22) - START).days + 1
LAST_DAY = (date(2026, 8, 13) - START).days + 1
_DAYS_OFF = {
    date(2026, 5, 1): "노동절",
    date(2026, 5, 4): "학교 재량휴업일",
    date(2026, 5, 5): "어린이날",
    date(2026, 5, 24): "부처님 오신 날",
    date(2026, 5, 25): "부처님 오신 날 대체공휴일",
    date(2026, 6, 3): "지방선거일",
    date(2026, 6, 6): "현충일",
    date(2026, 7, 17): "제헌절",
}


def school_date(day):
    return START + timedelta(days=day-1)


def display_date(day):
    value = school_date(day)
    weekday = "월화수목금토일"[value.weekday()]
    return f"{value.month}월 {value.day}일 {weekday}요일"


def _weekend(day):
    return school_date(day).weekday() >= 5


def summer(day):
    return SUMMER_START <= day <= LAST_DAY


def free_day(day):
    return summer(day) or _weekend(day) or school_date(day) in _DAYS_OFF


# Independent rotations keep a whole morning from repeating over the semester.
_WAKE = (
    "눈을 뜨니 창문 틈으로 들어온 빛이 베개를 딱 반으로 가르고 있었다.",
    "수도꼭지를 틀자마자 찬물이 튀었다. 세수는 순식간에 끝났다.",
    "빵 굽는 냄새가 올라왔다. 아래층 빵집은 오늘도 알람보다 부지런하다.",
    "토스트가 튀어 오르는 소리에 놀라 들고 있던 접시를 놓칠 뻔했다.",
    "옆집 강아지가 짧게 두 번 짖었다. 곧이어 엘리베이터가 내려갔다.",
    "목이 말라서 일어났다가 그대로 냉장고 앞에서 한참을 멍하니 서 있었다.",
    "이불 끝이 바닥에 닿았다. 끌어올리려다 나까지 바닥으로 내려왔다.",
    "창을 열고 기지개를 켜다가 맞은편 옥상에서 빨래를 널던 아주머니랑 눈이 마주쳤다.",
    "아침부터 제천에서 사진이 왔다. 안경점 유리문에 동네 고양이가 코를 붙이고 있다.",
    "알람을 끄려다 손이 미끄러졌다. 덕분에 침대 밑 먼지까지 닦았다.",
    "전자레인지에 밥을 돌려 놓고 이 분 동안 눈을 감았다. 꿈까지 꾼 것 같다.",
    "잠결에 팔을 뻗었더니 머리맡에 쌓아 둔 만화책이 와르르 쏟아졌다.",
    "아직 해가 건물 위로 올라오기 전이다. 골목에서 빗자루질 소리가 난다.",
    "부엌으로 가다가 거울에 비친 머리를 봤다. 한쪽만 용케 저렇게 뜨네.",
    "새벽에 한 번 깼다가 눈을 딱 한 번만 더 감았다. 한 시간이 지나 있었다.",
    "식탁 위 귤을 하나 깠다. 반으로 갈랐는데 한쪽에 달랑 두 조각만 남았다.",
    "우유를 따르다 식탁에 한 방울 흘렸다. 닦다 보니 싱크대까지 반짝반짝해졌다.",
    "가까운 데서 기차 소리가 나서 눈을 떴다. 휴대폰에서 여행 영상이 재생 중이었다.",
    "빨래 건조대에 걸어 둔 수건이 밤새 다 말랐다. 한 장을 꺼내 얼굴에 파묻었다.",
)
_TO_SCHOOL = (
    "가방을 메고 계단을 두 칸씩 내려갔다. 오늘은 신호도 한 번에 건넜다.",
    "현관에서 운동화 끈을 두 번 묶고 학교로 향했다.",
    "오늘은 큰길로 가 볼까. 등교하는 애들 사이에 슬쩍 섞여 걸었다.",
    "식탁에 올려 둔 교통카드를 챙겨 학교 가는 골목으로 접어들었다.",
    "엘리베이터가 꼭대기에 멈춰 있었다. 계단으로 내려가니 아래층 애들도 뒤따라왔다.",
    "어깨에 가방을 걸쳤다. 학교 가는 길에 이발소 아저씨랑 고개를 숙여 인사했다.",
    "집을 나서자마자 등교하는 애들이 한꺼번에 쏟아져 나왔다. 버스가 막 도착했나 보다.",
    "넥타이를 매만지며 집을 나섰다. 오늘은 종 치기 전에 여유가 좀 있겠다.",
    "문을 잠그고 세 걸음, 다시 돌아가서 손잡이를 한 번 더. 됐다, 학교 가자.",
    "골목 어귀를 돌자 교복 입은 내 그림자가 길게 따라붙었다.",
    "뒤축을 구겨 신었다가 아빠 목소리가 들리는 것 같아서 제대로 고쳐 신고 나왔다.",
    "교실 열쇠를 누가 먼저 받아 가나 볼까. 신발을 꿰자마자 뛰어나갔다.",
    "길 건너편 빵집 시계가 이 분 빠르다는 걸 이젠 안다. 천천히 등굣길에 올랐다.",
)
_FREE = (
    "오늘은 알람을 다시 맞출 필요가 없다. 오랜만에 프라이팬을 꺼냈다.",
    "편한 티셔츠를 골라 입고 바깥 공기를 쐬러 나왔다.",
    "일단 늦은 아침부터 먹고 나서 어디로 갈지 정할까.",
    "창문을 활짝 열고 음악을 틀었다. 첫 곡이 끝날 때쯤 외출 준비도 끝났다.",
    "집 앞에 나가서 뭐라도 하나 사 먹어야겠다. 동전까지 탈탈 털어 주머니에 넣었다.",
    "양말을 찾아 신으면서 휴대폰으로 버스 시간을 확인했다.",
    "머리를 대충 말리고 신발을 꺼냈다. 오늘은 발이 편한 걸로.",
    "나가기 전에 물 한 병을 가방 옆 주머니에 꽂았다.",
    "시간이 이렇게 남는데, 오늘은 한 번도 안 가 본 길로 가 볼까?",
    "햇살이 바닥에 닿은 자리에 앉아 천천히 아침을 먹었다.",
    "쓰레기를 버리러 현관까지 갔다가 아예 외출할 채비를 했다.",
)


def morning(day, hero, plan_name, spot, last):
    """The phone already has the appointment. Keep the morning to two beats."""
    if rw_locale.english():
        return en_story.morning(day)
    if day < 2:
        return []
    special = {
        2: ("잠옷이 어제 아침 벗어 둔 자리에 그대로 있었다. 이 집에서 치워 줄 사람은 나 하나다.",
            "등교 전에 가방 밑을 한 번 확인했다. 구둣주걱은 얌전히 신발장 옆에 있었다."),
        3: ("달걀말이 한 조각이 남아 있었다. 금요일까지 버틸 줄 알았는데.",
            "빈 반찬통을 찍어 아빠한테 보냈다. 답장이 오기 전에 얼른 학교로 나섰다."),
        SUMMER_START: ("교복을 다 입고 나서야 책상 위 방학 생활 안내문이 눈에 들어왔다.",
                       "여름방학 첫날이다. 넥타이 매기 전에 알아챈 게 어디야."),
        LAST_DAY: ("책상 위 달력에 커다랗게 ‘개학 전날’이라고 적혀 있다.",
                   "하루 남았으면 아직 방학이지. 내일 입을 교복을 미리 걸어 두고 집을 나섰다."),
    }
    if day in special:
        a,b = special[day]
    else:
        a = _WAKE[(day-4)%len(_WAKE)]
        if free_day(day):
            occasion = "여름방학" if summer(day) else _DAYS_OFF.get(school_date(day),"주말")
            b = occasion + ". " + _FREE[day%len(_FREE)]
        else:
            b = _TO_SCHOOL[day%len(_TO_SCHOOL)]
    return [("bedroom","N",a),("bedroom","N",b)]


# Each episode opens at the gate. Only the remaining lines are in the classroom.
_LESSONS = (
    (
        ("N", "현관 신발장 앞에서 운동화 끈을 묶는데 누가 내 가방을 툭툭 쳤다."),
        ("Mboy", "너 지금 그거 알아? 왼발만 실내화다. 오른발은 운동화 다시 신었는데?"),
        ("N", "내가 책상 옆에서 한쪽 실내화를 갈아 신는 동안 뒤에 앉은 녀석이 한참을 웃었다."),
        ("P", "말해 준 건 고마운데, 넌 아까부터 왜 왼발을 책상 밑에 숨겨?"),
        ("Mboy", "…나는 양말. 하나는 내 거고 하나는 우리 아빠 거야."),
        ("N", "바짓단 아래로 골프 치는 곰돌이가 보였다. 가만 보니 나머지 한쪽에는 골프공까지 있었다."),
    ),
    (
        ("N", "오늘 아침엔 운동장에서 공 차는 소리가 안 났다. 애들이 전부 본관 앞 분실물 책상을 둘러싸고 있었다."),
        ("Mteacher", "자, 선생님이 아까 운동장에서 가져온 축구공. 이 반 거 맞지? 여기 삼 반이라고 써 있는데."),
        ("P", "선생님, 그 밑에 작게 써 있는 건 뭐예요?"),
        ("N", "선생님이 안경을 벗고 공을 코앞까지 가져갔다."),
        ("Mteacher", "어디 보자. …이거 선생님이 고등학교 다닐 때 우리 반 공인데?"),
        ("N", "선생님은 뿌듯한 얼굴로 그 공을 교탁 위에 모셔 두셨다. 바람이 빠져서인지 데굴데굴 굴지도 않았다."),
    ),
    (
        ("N", "교문에 붙은 급식표에 ‘학생이 고른 메뉴’라는 빈칸이 생겼다. 오늘이 투표일이다."),
        ("Mboy2", "떡볶이, 돈가스, 제육. 하나만 고르라고? 이걸 어떻게 골라."),
        ("P", "좋아하는 거부터 하나씩 지워 봐."),
        ("Mboy2", "그럼 제일 덜 좋아하는 게 남잖아."),
        ("P", "그치. 그건 내가 찍을 거야. 넌 나머지 둘 중에 골라."),
        ("N", "용지를 반으로 접다가 뒷장에 메뉴가 네 개 더 있는 걸 발견했다. 옆을 보니 벌써 가방에서 지우개를 꺼내고 있다."),
    ),
    (
        ("N", "학교 담장에 햇빛이 딱 반만 들었다. 반은 따뜻하고 반은 서늘한 벽을 손으로 짚으며 걸었다."),
        ("Mteacher", "지금 교실에서 제일 긴 게 뭔지 적어 볼까? 자는 쓰지 말고."),
        ("N", "옆에서는 벌써 교탁부터 사물함까지 몇 걸음인지 세고 있었다. 나는 답을 네 글자로 적었다."),
        ("P", "수업 시간."),
        ("N", "선생님이 내 공책을 들어 반 전체에 보여 주셨다."),
        ("Mteacher", "정답으로 칠게. 이따 청소 시간에 한번 더 물어보자."),
    ),
    (
        ("N", "학교 앞 횡단보도에 서니 누군가 주머니에서 박하사탕을 꺼내 건넸다. 매일 아침 깃발을 들어 주시는 할아버지였다."),
        ("Mgrandpa", "학생, 오늘도 잘 다녀와. 사탕 껍질은 나한테 주고 가."),
        ("N", "수업 도중 가방에서 똑같은 사탕이 세 알 더 나왔다. 뒤에서 작은 목소리가 들렸다."),
        ("Mboy3", "너도 모았냐? 난 저거 하나씩 받아서 집에 가면 동생 줘."),
        ("P", "동생 몇 살인데?"),
        ("Mboy3", "여덟 살. 저거 주면 현관에서 형 오셨습니까 하고 신발까지 정리해 준다?"),
        ("N", "나는 웃으며 사탕 하나를 더 건넸다. 오늘은 가방까지 들어 주려나."),
    ),
    (
        ("N", "현관 거울 위에 방송반에서 붙인 종이가 있었다. 점심에 듣고 싶은 곡을 적어 내란다."),
        ("Mboy2", "야, 신청자 이름 꼭 써야 된대. 나 이거 나오면 애들이 놀릴 것 같은데."),
        ("P", "어떤 곡인데?"),
        ("Mboy2", "어릴 때 보던 만화 끝나고 나오는 노래. 앞 소절밖에 기억 안 나."),
        ("N", "내가 뒷소절을 이어 불렀다. 그 녀석은 놀란 얼굴로 내 이름을 자기 이름 옆에 붙여 썼다."),
        ("D", "혼자서는 기억도 못 하는 노래를 누가 시작하니까 끝까지 다 부를 수 있었다. 제천에서도 서울에서도 다들 같은 시각에 같은 채널을 보고 컸나 보다."),
    ),
    (
        ("N", "등굣길에 안경 다리가 헐거워져서 자꾸 한쪽 귀를 붙드는 녀석과 마주쳤다."),
        ("Mboy3", "너희 집 안경점 한다며. 이거 새로 맞춰야 될까?"),
        ("P", "이리 줘 봐. 나사 하나 풀렸네. 아빠가 가방에 작은 드라이버 넣어 줬는데."),
        ("N", "한 번 돌리니 안경 다리가 제자리에 붙었다. 눈을 깜박이던 녀석이 고개를 세차게 흔들어 봤다."),
        ("Mboy3", "됐다! 너 이거 또 해 줄 수 있어?"),
        ("P", "뭘 또 해?"),
        ("N", "도시락 가방에서 낡은 안경집이 나왔다. 어머니 안경도 봐 드릴 수 있겠냐며 그제야 존댓말을 쓴다."),
    ),
    (
        ("N", "학교 화단 한쪽에 작은 팻말이 생겼다. 어제까지만 해도 이름을 모르던 나무가 오늘부턴 모과나무다."),
        ("Mteacher", "창밖에 보이는 걸 딱 하나 골라 그려 봐. 딱 오 분만 줄게."),
        ("N", "창문에 매달린 매듭을 그렸다. 그 옆에는 운동장으로 내려가는 계단을 세 칸 그렸다."),
        ("Mteacher", "그 밑으로는 계단이 더 없니?"),
        ("P", "제 자리에서는 저기까지밖에 안 보여요."),
        ("N", "선생님이 무릎을 구부려 내 눈높이까지 내려오셨다. 같이 창밖을 보던 선생님이 빈 종이를 한 장 더 주셨다."),
        ("Mteacher", "그럼 이번엔 내 자리에 가서 그려 봐. 여기 앉아 보니까 나도 그리고 싶은 게 좀 생긴다."),
    ),
)


def school_event(day, hero, cast, slots, episode):
    """Assemble a complete school day without changing the cast or saved RNG.

    A/B/C are local parts, never save slots. Friends keep their actual slot
    numbers, even when just the third contact joins. Other roles stay NPCs.
    """
    if rw_locale.english():
        return en_story.school_event(day, hero, cast, slots, episode)
    if day < 2 or free_day(day):
        return []
    idx = episode % len(_LESSONS)
    selected = tuple(dict.fromkeys(s for s in slots if 0 <= s < min(3,len(cast)) and rw.book.on_campus(cast[s])))
    # Rotate only on school days. Shift the orders at different intervals so
    # returning to a familiar episode never repeats the same whole school day.
    n = sum(not free_day(d) for d in range(2,day))
    if not selected:
        if day == SUMMER_START-1:
            return [
                ("school","N","교문을 지나며 달력을 한 번 더 봤다. 방학식 날인데 내 가방은 이번 학기 들어 제일 가벼웠다."),
                ("classroom","Mteacher","자, 사물함에 있는 거 다 챙겼지? 책이든 체육복이든 개학 때까지 여기 두고 가면 안 된다."),
                ("classroom","P","아. 그래서 애들이 아침부터 쇼핑백을 들고 왔구나."),
                ("classroom","N","내 사물함을 열자 체육복 위로 문제집 세 권과 실내화 주머니가 한꺼번에 쏟아졌다."),
                ("classroom","Mboy2","나 쇼핑백 하나 남는데 줄까? 대신 조건이 있어."),
                ("classroom","P","무슨 조건?"),
                ("classroom","Mboy2","집까지 내 미술 작품 좀 같이 들어 줘. 양쪽에 손잡이를 달았더니 혼자선 팔이 안 닿아."),
                ("classroom","N","첫 등굣날엔 가방 뒤에 구둣주걱이 매달려 있었다. 한 학기 만에 짐도, 같이 갈 사람도 늘었다."),
            ]
        # A brief arrival and one self-contained episode. Offset the entrance
        # by a beat each cycle so the 94 school days have different pairings.
        entrances = (
            "오늘은 종보다 먼저 교문을 넘었다.",
            "교문에서 친구랑 손바닥을 마주쳤다.",
            "운동장에 흰 줄이 새로 그어졌다.",
            "등굣길에 참새 두 마리가 따라왔다.",
            "교문 앞에서 운동화 끈을 고쳐 맸다.",
            "현관 거울에 넥타이를 비춰 봤다.",
            "운동장을 가로질러 계단을 올랐다.",
            "교문에서 선생님께 꾸벅 인사했다.",
        )
        k = (n+n//12)%len(entrances)
        rows = [("school","N",entrances[k])]
        if n%2:
            lead = (
                "교실에 들어가자마자 수업이 시작됐다. 선생님이 분필 한 자루를 다 쓰고 나서야 종이 울렸다.",
                "첫 시간 내내 손가락에 묻은 잉크가 신경 쓰였다. 종이 울리자마자 손부터 씻고 자리로 돌아왔다.",
                "아침 수업이 끝나자마자 애들이 우르르 운동장으로 몰려갔다. 축구공이 벌써 저 멀리 날아갔다.",
                "첫 시간을 마친 선생님이 창문을 열어 두고 가셨다. 바람에 반 애들이 나눠 받은 유인물이 팔랑거렸다.",
                "아침부터 주번이라 칠판을 두 번이나 닦았다. 한 시간이 지나고 나서야 겨우 손에 묻은 분필 가루를 털었다.",
                "조회 때 뒤집힌 옷깃을 바로잡아 준 애가 수업이 끝날 무렵엔 넥타이까지 옆으로 비뚤어져 있었다.",
                "칠판에 적힌 마지막 문제를 간신히 다 풀었다. 선생님이 수고했다고 손을 들어 보이시고 교실을 나가셨다.",
                "오전 수업이 끝나자 앞자리에서 작은 하품이 시작됐다. 그게 맨 뒷줄까지 오는 데 십 초도 안 걸렸다.",
            )[k]
            rows.append(("classroom","N",lead))
        block = (campus.BREAK if n%2 else campus.LESSON)[n%12//2]
        peers = ("Mboy","Mboy2","Mboy3")
        roles = {part:peers[(idx+i)%3] for i,part in enumerate("ABC")}
        return rows+[("classroom",roles.get(a,a),s) for a,s in block]
    if any(rw.book.visit(cast[i]) for i in selected):
        import rw_club_scene
        if any(cast[i].get("school_meet_day")==day for i in selected):
            # The scheduled greeting is already on screen. No second arrival
            # at the school gate and no intervening class with the visitor.
            return rw_club_scene.scene(day,hero,cast,selected,episode)
        opening = ("학교에 도착하니 중앙 계단까지 볕이 들었다.", "학교 앞에서 신호를 기다리며 교복 깃을 폈다.",
                   "신발장 문을 닫자 위층에서 종소리가 났다.", "정문을 지날 때쯤 운동장에서 호루라기가 울렸다.")
        return [("school","N",opening[n%len(opening)])]+rw_club_scene.scene(day,hero,cast,selected,episode)
    # Keep both speaking parts in each short cut. A third classmate gets
    # the callback to the opening, independent of its local A/B/C label.
    flight, travel, coins = (campus.LESSON[k] for k in (1,2,4))
    drink, snack = (campus.LUNCH[k] for k in (0,4))
    pairs = (
        (("N","과학 시간에 종이가 한 장씩 돌았다."),flight[1],*flight[3:5],
         ("N","내 필통을 빼고 던지자 종이가 빙 돌아 내게 왔다."),*flight[6:]),
        (("N","점심 메뉴에 요구르트가 있었다."),*drink[1:5],
         ("N","뚜껑이 반만 뜯어졌다. 빨대 두 개가 동시에 내 쪽으로 왔다."),*drink[6:8]),
        (("N","영어 시간에 길을 묻고 답하는 연습을 했다."),*travel[1:3],*travel[4:7],
         ("N","내가 앞장섰다. 이발소는 선생님이 가위질로 대신해 주셨다.")),
        (("N","점심을 먹고 오니 칠판에 삼각김밥과 점선 세 개가 그려져 있었다."),*snack[1:6],
         ("N","나는 김밥 하나를 더 그렸다."),*snack[7:]),
        (("N","수학 시간, 선생님이 동전을 꺼내셨다."),*coins[1:5],
         ("N","나는 지우개 두 개에 점을 찍어 뒤집어 봤다."),*coins[6:8],
         ("N","그 뒤론 다들 내 지우개를 빌려 가서 틀린 답을 못 지웠다.")),
    )
    # Interleave periods. A different passing detail accompanies each
    # rotation, even when the same episode and cast are picked again.
    if len(selected) == 3:
        pool = pairs
    else:
        pool = [section for group in zip(pairs,campus.BREAK[1:],campus.AFTER) for section in group]
        pool.append(campus.AFTER[-1])
    middle = pool[n%len(pool)]
    moments = (
        "복도에 나가니 옆 반 아이들이 창틀에 턱을 괴고 있었다.",
        "분필 가루를 털어 내니 손바닥에 하얀 줄이 남았다.",
        "창문을 조금 열었더니 커튼이 옆자리까지 부풀어 올랐다.",
        "복도에서 마주친 선배가 내 넥타이를 바로잡아 줬다.",
        "칠판 한쪽에 누가 오늘 날짜를 만화처럼 그려 놨다.",
        "시계를 보니 초침이 갈 때마다 빛이 반짝거렸다.",
        "뒤에서 넘어온 유인물 모서리에 웃는 얼굴이 있었다.",
        "누가 창가에 둔 물병이 햇빛을 받아 반짝거렸다.",
        "아래층에서 피아노 음계가 한 옥타브씩 올라왔다.",
        "책상 밑에서 주운 지우개에 우리 반 번호가 적혀 있었다.",
        "누가 손을 흔들길래 나도 흔들었더니 내 뒤를 가리켰다.",
        "옆 반에서 터진 웃음소리에 우리 반도 덩달아 웃었다.",
        "칠판지우개 두 개를 털고 나니 소매까지 하얘졌다.",
        "교실 문을 열 때마다 뒤에 붙인 시간표가 팔랑거렸다.",
        "내 책상 다리 밑에 받쳐 둔 종이가 또 삐져나왔다.",
        "운동장 쪽에서 들려오던 호루라기 소리가 뚝 멎었다.",
        "물 마시러 가는 길에 복도 거울 앞에서 머리를 눌렀다.",
        "공책 귀퉁이에 그린 낙서가 벌써 뒷장까지 이어졌다.",
        "어디선가 날아온 종이비행기가 내 책상에 착륙했다.",
    )
    gate = 2 if idx in (0,4) else 1
    rows = [("school" if i < gate else "classroom", actor, line)
            for i,(actor,line) in enumerate(_LESSONS[idx])]
    closing = day == SUMMER_START-1
    if not closing:
        rows.append(("classroom","N",moments[(n+n//len(pool))%len(moments)]))
    for section,actors in ((middle,selected[:-1] or selected), (campus.ENDING[idx],selected[-1:])):
        parts = {"A":"Mboy3", "B":"Mboy", "C":"Mboy2"}
        roles = dict.fromkeys(role for role,_ in section if role in parts)
        parts.update((key,str(s)) for key,s in zip(roles,actors))
        for role,line in section:
            actor = parts.get(role,role)
            if actor in ("0","1","2"):
                line = persona.style(cast[int(actor)],line)
            rows.append(("classroom",actor,line))
    if closing:
        rows.insert(-len(campus.ENDING[idx]),("classroom","Mteacher",
            "방학식 끝났다고 그냥 가지 말고 사물함 좀 비우고 가자. 특히 우유 넣어 둔 사람!"))
    return rows


def school(day, hero, plan_name, spot, last, index):
    return school_event(day,hero,(),(),index)


def ending(day, hero, study, fitness, money, cast):
    """Close the final evening using only the current save's relationships."""
    if rw_locale.english():
        return en_story.ending(day, hero, study, fitness, money, cast)
    rows = [
        ("living", "N", display_date(day) + " 밤. 냉장고에서 달걀말이를 꺼냈다. 이번엔 내가 만들어 둔 거다."),
        ("living", "P", "아빠, 이거 봐요. 이제 저도 가운데에 당근 넣을 줄 알아요."),
        ("living", "N", "사진을 보냈더니 아버지가 바로 답을 보내셨다. ‘다음엔 네가 부쳐 줘라. 두 줄.’"),
        ("bedroom", "N", "바퀴 달린 의자에 앉아 공책을 폈다. ‘1학년 3반 " + hero + "’. 첫 장엔 아직도 학교에서 집까지 가는 길이 그려져 있었다."),
    ]
    if study >= 5 and fitness >= 5:
        growth = "공책 뒤쪽엔 풀어 낸 문제들이 빼곡했다. 그 옆엔 조금씩 길어진 달리기 코스도 그려 놨다."
    elif study >= 5:
        growth = "삼월에 별표까지 쳐 둔 문제가 보였다. 연필을 집으려다 말았다. 이제는 암산으로도 풀리네."
    elif fitness >= 5:
        growth = "봄엔 숨이 차서 쉬어 갔던 언덕. 이제는 거기서부터 달리기 시작하는데."
    else:
        growth = "처음엔 이 한 장을 주머니에 넣고 다녔다. 지금은 눈 감고도 집 앞 골목을 그릴 수 있다."
    rows.append(("bedroom", "D", growth + f"\n공부 {study}  ·  운동 {fitness}  ·  지갑에 남은 돈 {money:,}원"))
    partners = [p["name"] for p in cast if p.get("dating")]
    if len(partners) == 1:
        note = "RINE 맨 위에 뜬 이름, " + partners[0] + ". 처음 만났던 날의 나한테 우리가 사귀게 된다고 하면 믿을까?"
    elif partners:
        note = ", ".join(partners) + ". 지금 사귀고 있는 " + ("두" if len(partners) == 2 else "세") + " 사람. RINE 대화창을 하나씩 열어 보니 처음 말을 걸 때마다 긴장했던 게 생각났다."
    elif cast:
        note = "사귀는 사람은 없어도, 웃긴 걸 보면 바로 보내 주고 싶은 친구가 생겼다. RINE을 열고 아버지의 답장을 자랑했다."
    else:
        note = "RINE을 닫고 아버지에게 답장을 썼다. ‘추석에 내려가면 세 줄 해 드릴게요. 엄마 것도.’"
    rows.extend([
        ("bedroom", "D", note),
        ("bedroom", "N", "공책을 뒤집고 이번엔 우리 집에서 학교로 가는 길을 그렸다. 한 장이 모자라 옆 장까지 펼쳤다."),
        ("bedroom", "P", "내일은 조금 일찍 나가야겠다. 돌아서 가는 길이 더 좋으니까."),
    ])
    return rows


_OUTINGS = {
    "school": (
        (
            ("F:장난", "내가 여기서 눈 감고 한 바퀴 돌면 어디가 정문인지 맞힐 수 있을까?"),
            ("P", "지금 정문 바로 앞에서?"),
            ("N", "한 바퀴를 돈 뒤 자신 있게 뻗은 손끝은 어김없이 분식집을 가리켰다."),
            ("F:놀람", "아니, 냄새가 이쪽에서 너무 세게 나는데? 잠깐만. 한 번만 더 해 볼게."),
        ), (
            ("F:기본", "교문 앞에서 이거 주웠어. 이름이 너무 작게 적혀 있는데 읽을 수 있겠어?"),
            ("N", "손바닥 위의 연필은 손톱만 한 크기였다. 어쩐지 익숙한 글씨다."),
            ("P", "…내 건데? 얘는 벌써 두 번째 집 나가네."),
            ("F:기쁨", "진짜? 길도 잘 찾네, 주인한테 돌아오게 나한테 먼저 오고."),
        ), (
            ("F:미소", "저기 게시판에 ‘{hobby} 같이 할 사람’이라고 붙여 두면 몇 명이나 남을까?"),
            ("P", "일단 한 명."),
            ("F:놀람", "너도 관심 있었어?"),
            ("P", "해 본 적 없어도 받아 주면."),
            ("F:장난", "그럼 너 오늘부터 총무 해. 나는 가르치는 사람!"),
        )
    ),
    "hill": (
        (
            ("F:기본", "전망대에서 자기 집 찾기. 먼저 찾는 사람이 이기는 거야."),
            ("N", "지붕 셋이 나란히 붙은 골목을 찾아 손가락으로 짚었다."),
            ("P", "저기. 저 빨간 지붕 뒤가 우리 집이야."),
            ("F:장난", "그 손가락 그대로 있어 봐. 너 지금 저기 바로 앞에 있는 버스 정류장 가리키고 있어."),
        ), (
            ("F:미소", "해 지기 직전에 저 건물 창문이 한 칸씩 켜지는 거 봤어?"),
            ("P", "진짜네. 저기 열두 번째 집은 왜 이렇게 빨라?"),
            ("N", "해가 잠깐 구름 뒤로 숨었는데도 열두 번째 집만 반짝였다."),
            ("F:기쁨", "아, 거긴 진짜 불을 켰나 봐. 괜히 저 집이 반갑다."),
        ), (
            ("F:기본", "바람 때문에 머리가 자꾸 눈을 가려. 여기 한 발만 옆으로 와 볼래?"),
            ("N", "옆으로 붙어 서자 내 교복 자락만 펄럭였다."),
            ("P", "지금 나 바람막이야?"),
            ("F:미소", "응. 덕분에 이제 보여. 저쪽 산 능선에 달 걸린 거."),
        )
    ),
    "station": (
        (
            ("F:기본", "저 노선도 보고 딱 듣기 좋은 이름 하나씩 골라 보자. 난 뚝섬."),
            ("P", "난 서울숲. 사람이 엄청 많을 것 같다가 끝에서 갑자기 조용해져."),
            ("N", "역 이름을 낮게 읊어 보던 입꼬리가 올라갔다."),
            ("F:미소", "그러네. 나 끝에 숲 할 때마다 꼭 작게 말하게 돼."),
        ), (
            ("F:장난", "저 출구 계단 몇 칸인지 알아? 나는 알아."),
            ("P", "나는 내려가면서 셀 테니까 넌 밑에서부터 올라와 봐."),
            ("N", "중간에서 눈이 마주치자 숫자가 한꺼번에 꼬였다."),
            ("F:화남", "아, 너 일부러 거기서 열일곱 두 번 말했지! 이젠 나도 모르겠잖아."),
        ), (
            ("F:기쁨", "이번에 바뀐 지하철 안내 방송 들었어? 나 그 차이 알아냈다."),
            ("P", "어떤 게 다른데?"),
            ("F:기본", "다음 역 말하기 전에 숨 들이마시던 소리가 없어졌어."),
            ("N", "나란히 서서 다음 안내를 기다렸다. 정작 들린 건 내 옆에서 잔뜩 숨을 참다 터진 웃음소리였다."),
            ("F:장난", "내가 안 쉬면 더 잘 들릴 줄 알았지."),
        )
    ),
    "park": (
        (
            ("F:미소", "수국공원에 수국이 아직 안 폈네. 여기 사진에는 계단이 안 보일 만큼 많았는데."),
            ("P", "지금 한 장 찍어 두자. 나중에 꽃 피면 똑같은 데서 또 찍게."),
            ("N", "공원 입구 바닥에 박힌 별 하나를 기준으로 나란히 발끝을 맞췄다."),
            ("F:기쁨", "기억해. 넌 별 왼쪽, 난 오른쪽. 다음에 헷갈리면 오늘 사진 보여 줄 거야."),
        ), (
            ("F:기본", "분수 물줄기 잘 봐. 가운데 것만 박자가 조금 늦거든?"),
            ("N", "세 번째까지는 잘 맞더니 네 번째에 가운데 물줄기가 푹 주저앉았다."),
            ("P", "아이고, 쟤 혼자 지쳤나 봐."),
            ("F:장난", "너랑 나 벤치에 앉자마자 저러는 거 보니까 쟤도 잠깐 쉬고 싶은가 봐."),
        ), (
            ("F:놀람", "방금 저 새가 뭐라고 한 것 같지 않아?"),
            ("P", "내 귀에는 자꾸 ‘집에 가’로 들리는데."),
            ("N", "나무 뒤에서 새가 같은 소리로 다시 세 번 울었다."),
            ("F:장난", "나는 ‘가지 마’ 같은데. 지지 말고 우리 한 바퀴만 더 돌까?"),
        )
    ),
    "playground": (
        (
            ("F:기쁨", "모래 위에 누가 벌써 사방치기 그려 놨어. 저기 조약돌 하나만 던져 줘."),
            ("N", "돌멩이가 금 한가운데에 똑 떨어졌다."),
            ("P", "이거 다시 던지는 거지?"),
            ("F:장난", "응. 근데 너 어릴 때도 딱 그 말투로 한 번만 더 하자고 그랬을 것 같아."),
        ), (
            ("F:기본", "저 그네 두 개 중에 한쪽이 끽끽 소리가 나. 어느 쪽 탈래?"),
            ("P", "내가 소리 나는 쪽 탈게. 누가 오면 바로 알게."),
            ("N", "딱 한 번 발을 굴렀다. 놀이터 울타리 너머에서 강아지가 따라 울었다."),
            ("F:기쁨", "잠깐만, 쟤 꼬리 봐! 네가 앞으로 갈 때마다 같이 흔들어."),
        ), (
            ("F:미소", "저 모래성 멋있지 않아? 누가 돌멩이로 계단까지 만들었어."),
            ("P", "문이 없는데. 어디로 들어가지?"),
            ("N", "한참을 쪼그려 앉아 반대편을 들여다보니 나뭇잎 하나가 문처럼 달려 있었다."),
            ("F:장난", "그냥 밀고 가면 되네. 근데 우리 언제부터 저 집 들어갈 생각이었어?"),
        )
    ),
    "market": (
        (
            ("F:미소", "빵집마다 딱 하나만 시식할 수 있대. 너는 뭐 골랐어?"),
            ("P", "소보로. 이건 위에 붙은 거 하나도 안 흘리고 먹는 방법이 있어."),
            ("N", "한입에 쏙 넣자마자 바삭한 부스러기가 교복 앞섶을 따라 떨어졌다."),
            ("F:장난", "그 방법 언제 보여 주는 건데? 나 지금부터 보면 돼?"),
        ), (
            ("F:기본", "쇼윈도 안에 저 동물 빵 뭐 닮았어?"),
            ("P", "코가 긴 토끼?"),
            ("N", "진열대가 한 바퀴 돌아 가격표에 적힌 이름이 보였다. 고슴도치였다."),
            ("F:기쁨", "아, 길게 나온 게 코가 아니라 등 쪽이었어! 우리 둘 다 거꾸로 본 거네."),
        ), (
            ("F:놀람", "저기 봐. 오늘 빵 이름 짓기 일 등이면 일주일 동안 아침마다 빵 하나씩 준대."),
            ("P", "아침에 늦잠 자는 사람을 위한 빵이라… ‘딱 오 분만’ 어때?"),
            ("N", "응모함 앞에 붙은 쪽지 몇 장을 보고 우리는 얼른 펜을 내려놨다."),
            ("F:장난", "우리까지 합쳐서 일곱 명이네. 칠 등까지 한 개씩 나눠 주면 안 되나?"),
        )
    ),
    "river": (
        (
            ("F:기본", "다리 밑에 들어가면 발소리 울리는 거 알아? 자, 나랑 오른발부터."),
            ("N", "일부러 크게 두 걸음 내디뎠다. 반대편에서 한 박자 늦게 두 걸음이 돌아왔다."),
            ("P", "우리 뒤에 둘이 더 걷는 것 같아."),
            ("F:장난", "그럼 조금 더 천천히 걷자. 뒤에 오는 애들도 강 좀 보게."),
        ), (
            ("F:미소", "저 오리들 한 줄로 가는 거 보여? 나 맨 뒤에 있는 쟤가 자꾸 신경 쓰여."),
            ("P", "자꾸 혼자 옆으로 새네. 우리 따라 걷고 있는 건가?"),
            ("N", "발걸음을 멈추자 오리도 멈췄다. 두 걸음 물러서니 녀석도 빙글 돌아왔다."),
            ("F:놀람", "우리한테 길 물어보러 온 거 아냐? 나한테 물어봐도 물속은 잘 모르는데."),
        ), (
            ("F:기본", "여기 표지판에 바람이 얼마나 부는지 나온대. 지금은 초속 몇 미터 같아?"),
            ("P", "머리카락이 눈 찌를 정도. 지금은… 눈 감아야 될 정도."),
            ("N", "고개를 숙인 사이 옆에서 키득거리는 소리가 났다."),
            ("F:장난", "눈 떠 봐. 저기 ‘점검 중’이래. 오늘은 네 앞머리가 대신 일해야겠다."),
        )
    ),
}

# The game supplies the introduction before a first encounter.
_CAMEOS = {
    ("school", 1): ("Mboy", "야, 아까 가방 열고 뛰던데 뭐 흘린 거 없어? 잘 찾아봐.",
                    "주머니를 뒤적이는데 한발 앞서 가던 {name}의 손이 눈앞에 불쑥 나타났다."),
    ("hill", 1): ("Mgrandpa", "거기 서 있으면 내 그림자밖에 안 나올 텐데. 옆으로 좀 비켜 줄까?",
                  "사진을 찍으시던 할아버지가 좋은 자리를 내주셨다. 옆에서 {name}의 손끝이 멀리 빌딩 하나를 짚었다."),
    ("station", 0): ("Mboy4", "아, 이제 보이네. 고마워요! 대학 들어온 지 한 달 됐는데 아직도 지하철 갈아타는 게 제일 어려워요.",
                     "노선도 앞에서 비켜 드리길 잘했다. 대학생이 떠난 뒤에도 {name}의 시선은 한참 그쪽에 머물렀다."),
    ("park", 2): ("Mgrandma", "저 위에 조그만 놈 보이지? 내 강아지가 산책만 나오면 저 녀석하고 말다툼을 해.",
                  "할머니 곁에서 강아지가 고개를 갸웃했다. 옆을 보니 {name}도 딱 같은 각도로 고개를 기울이고 있었다."),
    ("playground", 1): ("Maunt", "어머, 학생들 그네 탈 거야? 우리 애가 여기다 모래를 잔뜩 올려놨네. 잠깐만, 털어 줄게.",
                        "아주머니가 그네를 휙 뒤집자 모래가 쏟아졌다. 빈 그네 두 개가 나란히 흔들렸다."),
    ("market", 0): ("Maunt", "학생들, 여기 막 구운 거야. 바구니에 든 건 하나씩 맛보고 가.",
                    "앞치마를 두른 아주머니가 집게를 건넸다. 쟁반에 작은 빵이 빼곡했다."),
    ("market", 2): ("Mboy5", "학생들도 하나씩 받아요. 제가 아침에 구운 빵인데 아직 이름이 없어서요.",
                    "밀가루가 묻은 손으로 직원이 응모권을 한 장씩 나눠 줬다. 뒷면을 읽던 {name}의 눈이 동그래졌다."),
    ("river", 0): ("Mgrandpa", "그쪽은 자전거가 쌩쌩 달려서 정신없어. 이 아래로 내려와 봐. 걷기엔 여기가 좋아.",
                   "산책 나온 할아버지가 알려 주신 길로 내려갔다. 발밑에 다리 그늘이 길게 뻗어 있었다."),
}


def outing(place, name, hobby, index, new):
    if rw_locale.english():
        return en_story.outing(place, name, hobby, index, new)
    variants = _OUTINGS[place]
    idx = index % len(variants)
    rows = []
    cameo = _CAMEOS.get((place, idx))
    if cameo and not new:
        speaker, speech, action = cameo
        rows.append((place, speaker, speech))
        rows.append((place, "N", action.format(name=name)))
    for actor, line in variants[idx]:
        rows.append((place, actor, line.format(hobby=hobby)))
    return rows
