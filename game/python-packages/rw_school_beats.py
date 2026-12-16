"""Short school scenes that continue a RINE exchange. No save or stat changes."""
import rw_locale
import rw_en_story as en_story
import rw_storybook as book


def _rows(*lines):
    return [("classroom", role, text) for role, text in lines]


def _particle(word, consonant, vowel):
    return word + (consonant if (ord(word[-1]) - ord("가")) % 28 else vowel)


# Only use fixed, authored cues. Never copy a message into a spoken line.
def _topic(hook, options):
    for role, text in reversed(hook.get("lines") or ()):
        if role in ("P", "F"):
            for cue in options:
                if cue in text:
                    return cue
    return ""


def _quiet(hook):
    return hook.get("private", False) or any(
        role == "F" and any(word in text for word in ("둘이서만", "우리끼리", "부끄러", "공개는 싫", "부담스러"))
        for role, text in hook.get("lines") or ())


def opening(p, hook, day):
    """Always play this prelude. Continue with AI or with offline(), never both."""
    if rw_locale.english():
        return en_story.opening(p, hook, day)
    who = _particle(p["name"], "이", "가")
    when = hook.get("when", "등교 직후")
    kind = hook.get("kind")
    entrance = (
        "아직 조회 전이었다. " + who + " 교실 문 옆에서 내 쪽으로 손을 흔들었다.",
        "복도에 실내화 끄는 소리가 길게 울렸다. 교실 앞에서 " + who + " 내 걸음에 맞춰 나란히 섰다.",
        "교실 문을 미는데 반대쪽에서 누가 먼저 열어 줬다. " + who + " 손잡이를 잡고 웃었다.",
    )[day % 3]
    if when == "등굣길":
        entrance = "등굣길에 나란히 걷던 " + who + " 교실 문 앞에서 걸음을 멈췄다. 나도 어깨에 멘 가방을 내렸다."
    if book.visit(p):
        entrance = "조회 전, "+book.room(p)+" "+who+" 약속대로 1학년 3반 앞 복도에서 나를 기다렸다."
        if when=="등굣길":
            entrance="등굣길에 만난 "+book.room(p)+" "+who+" 갈림길인 계단 앞에서 걸음을 늦췄다."
    delayed = {
        "첫 수업 직후": ("1교시 끝나고", "첫 수업을 마치는 종이 울렸다. 선생님이 나가시자"),
        "오전 수업 직후": ("오전 수업 끝나자마자", "오전 마지막 수업이 끝났다. 급식실로 뛰어가는 애들 틈에서"),
        "쉬는 시간": ("쉬는 시간에", "쉬는 시간을 알리는 종이 울렸다. 교실이 떠들썩해진 사이에"),
        "점심시간": ("점심시간에", "점심시간이 됐다. 급식 줄을 서려고 모여든 애들 사이로"),
    }.get(when)
    if kind == "public":
        first = (("F:당황", "애들부터 부르지 말고 나 먼저 봐 줘. 응?") if _quiet(hook)
                 else ("F:수줍", "어제 그 얘기, 진짜 애들 앞에서 할 거야?"))
    elif kind == "confession":
        first = ("F:수줍", "어제 네가 할 말 있다고 했잖아. 나 그거 아직도 궁금해.")
    elif kind == "walk":
        first = ("F:장난", "오늘은 네가 앞장서 봐. 난 자꾸 익숙한 길로만 가더라.")
    elif kind == "study":
        first = ("F:미소", "어제 얘기한 거, 우리 어디부터 같이 볼까?")
    elif kind == "item":
        first = ("F:미소", "아, 맞다. 우리 어제 챙기기로 한 거 있잖아.")
    else:
        first = ("F:미소", "어제는 글로 얘기하다가 말았잖아. 지금 잠깐 괜찮아?")
    if not delayed:
        return _rows(("N", entrance), first)
    time, cut = delayed
    reminder = ("F:기본", time + " 여기서 보자. 어제 그 얘기 있잖아.")
    if kind == "public":
        reminder = ("F:수줍", time + " 나랑 먼저 얘기해 줘. 애들부터 부르지 말고." if _quiet(hook)
                    else time + " 진짜 애들 앞에서 할 거야? 나 벌써 떨리는데.")
    if book.visit(p):
        return _rows(("N",entrance),reminder,
                     ("N",cut+" 복도에 나가니 자기 반에서 돌아온 "+who+" 나를 보고 손을 들었다."))
    return _rows(("N", entrance), reminder, ("N", cut + " " + who + " 내 옆으로 다가왔다."))


def _romance(p, hook):
    if hook["kind"] == "public":
        name = _particle(p["name"], "이", "가")
        lines = [
            ("N", "문 쪽으로 한 걸음 다가갔을 뿐인데 지나가던 두 명이 고개를 돌렸다."),
            ("F:당황", "잠깐만. 너 지금 저기 애들한테 가려고 그랬어?"),
            ("P", "아직 한 발도 안 뗐는데 어떻게 알았어?"),
            ("F:장난", "오른발이 벌써 저기 가 있거든."),
            ("N", "발을 도로 당겼다. " + name + " 내 귀에만 들리게 목소리를 낮췄다."),
        ]
        if p.get("dating"):
            lines.append(("F:수줍", "우리 이미 사귀는데, 왜 또 내가 이렇게 떨리냐."))
        lines.append(("F:수줍", "네 마음은 고마워. 근데 다들 나 쳐다보면 난 아무 말도 못 해. 우리끼리 먼저 얘기하자."
                      if _quiet(hook) else "나한테 먼저 귀띔 좀 해 줘. 그래야 나도 마음의 준비를 하지."))
        return _rows(*lines)
    return _rows(
        ("N", "복도 끝 창가로 자리를 옮겼다. 그제야 교실에서 떠드는 소리가 조금 멀어졌다."),
        ("P", "말이 이상하게 나와도 한 번만 못 들은 척해 주라."),
        ("F:장난", "연습 한 번까지는 봐줄게. 자, 나 지금 딴 데 본다?"),
        ("N", "그 말대로 시선은 창밖에 뒀는데, 귀 끝이 조금씩 빨개졌다."),
        ("F:수줍", "근데 있잖아. 나 너랑 사귀고도 이런 순간엔 되게 긴장돼." if p.get("dating")
         else "…아, 안 되겠다. 네 얼굴 보고 들을래."))


def offline(p, hook, day):
    """The topical continuation. A confession pauses before the player's decision."""
    if rw_locale.english():
        return en_story.offline(p, hook, day)
    kind = hook.get("kind")
    if kind in ("public", "confession"):
        return _romance(p, hook)
    if kind == "study":
        subject = _topic(hook, ("수학", "영어", "국어", "과학", "한국사", "사회"))
        cue = _topic(hook, ("오답 노트", "문제집", "프린트", "숙제", "과제", "교과서")) or "문제"
        return _rows(
            ("N", ("복도 창턱에 " if book.visit(p) else "책상에 ") + (subject + " " if subject else "") + _particle(cue, "을", "를") + " 펼쳐 놓고 둘이 나란히 고개를 숙였다."),
            ("F:기본", "각자 헷갈리는 데 한 군데만 짚자. 하나, 둘, 셋."),
            ("N", "손가락 끝이 똑같은 줄에서 부딪쳤다."),
            ("P", "이러면 누가 누구한테 가르쳐 줘?"),
            ("F:장난", "넌 앞에서부터 읽어 봐. 난 뒤에서부터 짚을게. 중간에서 만나자."),
            ("N", "한 줄씩 맞춰 보니 둘 다 괄호 속 한마디를 빼먹었다. 같은 자리에 동그라미가 두 개 생겼다."),
            ("F:웃음", "이건 시험 볼 때도 네 손가락부터 생각나겠다."))
    if kind == "item":
        item = _topic(hook, ("문제집", "연습장", "교과서", "필통", "샤프", "볼펜", "노트", "우산", "책",
                             "쪽지", "편지", "키링", "선물")) or "물건"
        return _rows(
            ("N", "어제 얘기한 " + _particle(item, "이", "가") + " 가방 맨 앞 주머니에서 나왔다."),
            ("F:미소", "나 오늘 아침에 가방 지퍼 세 번은 열어 본 것 같아."),
            ("P", "잊어버릴까 봐?"),
            ("F:웃음", "응. 그러다 실내화 두고 올 뻔했어."),
            ("N", "물건을 건네고도 둘 다 가방 안쪽까지 한 번씩 살폈다."),
            ("P", "우리 이제 진짜 다 챙긴 거지?"),
            ("F:장난", "잠깐, 너부터. 필통 열어 놓고 어디 가려고?"))
    if kind == "walk":
        return _rows(
            ("P", "조금만 더 걸을까? 저쪽 끝 창문까지만."),
            ("N", "교실을 따라 난 복도에서 잠깐 발소리만 들렸다. 내가 한 걸음 늦추자 옆에서도 한 박자 늦췄다."),
            ("F:장난", "우리 이러다 저 창문까지 하루 종일 걸리겠다."),
            ("P", "난 네가 천천히 가길래 맞춘 건데."),
            ("F:웃음", "나도! 그럼 돌아갈 때는 각자 속도로 가자."),
            ("N", "복도 끝에서 돌아설 땐 둘이 또 똑같은 발을 내디뎠다."))
    if _topic(hook, ("미안", "서운", "다퉜", "사과", "오해", "화났")):
        return _rows(
            ("N", "문에서 조금 비켜섰다. 둘이 동시에 입을 열었다가 동시에 멈췄다."),
            ("P", "네 얘기부터 들을게. 어제는 글이 자꾸 엇갈려서."),
            ("F:기본", "맞아. 두 줄 쓰고 나면 넌 벌써 그 앞에 거에 답하고 있고."),
            ("N", "이번엔 한마디가 끝날 때마다 조금씩 기다렸다. 생각보다 할 말이 더 있었다."),
            ("F:미소", "난 네가 왜 그렇게 말했는지 이제 좀 알 것 같아."),
            ("P", "나도. 어제 그냥 넘겼으면 계속 신경 쓰였을 거야."))
    return _rows(
        ("N", "주변이 조금 조용해질 때까지 기다렸다. 그 사이에 가방끈을 괜히 두 번 고쳐 멨다."),
        ("P", "어제 마지막에 점 세 개 떴다 사라진 거, 나 봤거든."),
        ("F:놀람", "그거 보였어? 세 번쯤 썼다 지웠는데."),
        ("P", "응. 나도 뭐라고 더 보내려다가 그냥 오늘 물어보려고."),
        ("F:기본", "지금은 천천히 얘기해도 돼? 중간에 좀 막힐 것 같아."),
        ("N", "고개를 끄덕였다. 한참 뜸을 들이던 말이 한 번 나오기 시작하니, 이번엔 지울 일이 없었다."),
        ("F:미소", "이렇게 얘기하길 잘했다."))


def choices(p, hook):
    if rw_locale.english():
        return en_story.choices(p, hook)
    kind = hook.get("kind")
    if kind not in ("public", "confession"):
        return []
    result = [("private", "우리 둘만 듣게 말할게." if kind == "public" else "이리 와 봐. 너한테만 할 얘기야."),
              ("later", "오늘은 여기까지만 할까? 서두르기 싫어.")]
    if kind == "public":
        result.append(("public", "그래도 다 같이 듣는 게 좋지 않을까?" if _quiet(hook)
                       else "지금 여기서 다 같이 들어도 괜찮아?"))
    else:
        result.append(("ask", "나도 네 마음이 궁금해. 지금 말해 줄래?"))
    return result


def resolve(p, hook, key):
    """Private summary and a tone only. The caller owns relationship progression."""
    if rw_locale.english():
        return en_story.resolve(p, hook, key)
    caption = dict(choices(p, hook)).get(key)
    if caption is None:
        return [], "", "이어가기"
    first = ("P", caption)
    dating = p.get("dating", False)
    if key == "private":
        rows = _rows(first,
            ("N", "애들이 떠드는 소리에 묻힐 만큼만 작게 말했다."),
            ("P", "나 너랑 사귀는 거 참 좋아. 아침에 네 얼굴 보니까 또 말하고 싶더라." if dating
             else "나 너 좋아해. 대답부터 듣고 싶은 건 아니고, 일단 네가 알아 줬으면 해서."),
            ("F:수줍", "아, 어떡해. 나 지금 웃는 거 안 멈춰지는데."),
            ("F:미소", "나도 좋아해. 이번엔 내가 먼저 말하려고 했는데." if dating
             else "직접 말해 줘서 고마워. 나도 내 마음을 좀 생각해 볼게."))
        fact = ("교실 앞에서 둘만 들리게 서로 좋아한다고 말했다." if dating else
                "교실 앞에서 조용히 마음을 전했고 상대는 생각할 시간을 갖기로 했다.")
        return rows, fact, "다가가기"
    if key == "later":
        return (_rows(first, ("F:미소", "응. 네가 지금 굳이 멋있는 말 찾느라 애쓰지 않아도 돼."),
                      ("N", "꼭 쥐고 있던 손을 폈다. 손바닥에 손톱자국이 네 개나 남아 있었다."),
                      ("F:장난", "봐, 너도 꽤 떨렸지?")),
                "학교에서 긴장을 풀고 마음을 전하는 건 잠시 미뤘다.", "이어가기")
    if key == "ask":
        return (_rows(first, ("F:수줍", "난 네가 나 보자마자 웃을 때 좋아. 지금도 그랬어." if dating
                              else "너랑 이렇게 얘기하는 거 좋아해. 그게 어떤 마음인진 조금 더 생각해 보고 싶어."),
                      ("P", "응. 그 얘기 듣고 싶었어.")),
                "학교에서 서로 어떤 순간이 좋은지 얘기했다." if dating else
                "마음을 물었고 상대는 아직 관계를 정하지 않고 생각해 보기로 했다.", "이어가기")
    if _quiet(hook):
        return (_rows(first, ("F:불평", "내가 어제도 얘기했잖아. 다들 보는 앞에서는 싫다고."),
                      ("N", "내가 한 걸음 다가서자 그만큼 거리가 다시 벌어졌다."),
                      ("P", "…미안. 안 할게."),
                      ("F:기본", "다음엔 내가 처음 얘기할 때 들어 줘.")),
                "공개 고백을 다시 권해 상대가 불편해했다. 사과하고 멈췄다.", "밀어내기")
    return (_rows(first, ("F:수줍", "응. 근데 대답은 나중에 둘이서 할래."),
                  ("N", "한 번 더 눈을 맞추고 고개를 끄덕인 걸 확인했다. 뒤쪽 애들까지 돌아봤다."),
                  ("P", "나 너랑 사귀어서 진짜 좋아!" if dating else "나, 너 좋아해!"),
                  ("N", "어디선가 작게 박수가 났다. 둘이 눈을 마주치곤 동시에 웃어 버렸다.")),
            "학교에서 먼저 동의를 구하고 다들 듣는 앞에서 마음을 전했다. 답은 둘만 있을 때 듣기로 했다.", "다가가기")
