"""Render UI strings last, after the game has used the original IDs and role cues."""
from functools import lru_cache
import re

import rw_locale as loc
import rw_en_catalog as catalog
import rw_en_ui as ui


korean = re.compile("[가-힣]").search

_LINES = {
    "서울  /  열여섯의 봄": "SEOUL  /  SPRING AT SIXTEEN",
    "좋아, 내일 학교에서 보자!": "See you at school tomorrow!",
    "응, 그럼 다음에 학교 가는 날 보자!": "Okay! See you next time we're at school.",
    "알겠어. 아침에 따로 안 기다릴게.": "Okay. I won't wait for you in the morning.",
    "알겠어. 그럼 다음에 보자!": "Okay. Another time, then!",
    "내일은 개학이잖아. 학교에서 보자!": "School starts again tomorrow. See you there!",
    "집은 아직 좀 어색해. 밖에서 만나는 건 어때?": "I'm not ready for a home visit yet. Let's meet out somewhere?",
    "거긴 다음에 가자. 가까운 데서 만나는 게 어때?": "Let's save that one. How about somewhere closer?",
    "먼저 잡은 약속 있잖아. 그건 어떻게 할 거야?":"You've already got plans. What about those?",
    "좋아, 문제집 챙겨서 지금 갈게!":"Sure, let me grab my workbook. Be right there!",
    "좋아! 지금 갈게. 도착하면 벨 누를게.":"Okay! I'm on my way. I'll ring the bell when I get there.",
    "내일 개학이잖아. 일찍 일어나야겠다!":"School starts again tomorrow. Better get up early!",
    "좋아. 그럼 공부할 거 챙겨 갈게!":"Okay, I'll bring my books!",
    "좋아. 이따 만나면 그렇게 하자!":"Sounds good. Let's do that when we meet!",
    "내일 좋아! 어디서 만날까?":"Tomorrow works! Where should we meet?",
    "나 지금 시간 돼. 어디서 만날까?":"I'm free now. Where should we meet?",
    "이발소 찾았어? 지도에 콧수염 그려 놓은 데 ㅋㅋ 집엔 잘 들어갔지?":"Did you find the barber shop? The mustache on my map, haha. Get home okay?",
    "벌써 수요일이네. 아버지가 두고 가신 달걀말이, 진짜 다 먹었어?":"Wednesday already. Did you really finish all those egg rolls your dad left?",
    "방학 마지막 밤이네. 아직 안 자?":"Last night of summer break. Still up?",
    "우리 손잡을까?":"Can we hold hands?",
    "잠깐 안아도 돼?":"Can I hug you?",
    "볼에 뽀뽀해도 돼?":"Can I kiss you on the cheek?",
    "키스해도 돼?":"Can I kiss you?",
    "지금 입고 있는 게 그 옷이야.":"That's the one I'm wearing!",
    "어때? 이 색도 나한테 잘 어울려?":"What do you think? Is this color my thing?",
    "여기, 이 부분 좋아. 조금만 더 듣자.":"This is my favorite part. Let's keep listening.",
    "이거 박자 맞추기 은근 어렵다. 같이 해 볼래?":"It's tricky to keep the beat. Want to try together?",
    "잠깐, 왜 네가 고개 끄덕이는 거랑 딱 맞아?":"Wait, how are you nodding right on the beat?",
    "이 노래 들으니까 창밖도 좀 다르게 보인다.":"This song makes the view outside feel different.",
    "오늘은 여기까지만 할게. 편히 쉬어.":"That's it for tonight. Get some rest.",
    "학교 앞":"School entrance", "1학년 3반 앞":"Outside Class 1-3", "하늘고 복도":"School hallway",
    "친구 A":"Friend A", "친구 B":"Friend B", "우리 집":"My place", "네 집":"Your place",
    "하늘고":"Haneul High", "다른 고등학교":"Another school", "오X워치":"OX Watch",
    "왠지 좋은 느낌이다.":"I've got a good feeling about this.",
    "음… 이게 아닌가?":"Hmm… was that the right thing to say?",
    "왠지 잘못 선택한 것 같다.":"I think I made the wrong choice.",
    "내일":"Tomorrow", "오늘":"Today", "한결":"Hangyeol", "지우":"Jiwoo", "서지우":"Jiwoo Seo", "서울":"Seoul",
}


@lru_cache(maxsize=1)
def terms():
    import rw_tension as t
    data = catalog.register()
    data.update(_LINES)
    data.update(zip(t._MISS, (
        "Everything okay? I keep thinking about what I asked you.",
        "I was a bit hurt when you didn't reply. Busy lately?",
        "Maybe I got carried away. Got time to chat?",
        "I've typed this twice. Did I say something wrong?",
        "I feel awkward texting again. When would be a good time?")))
    data.update(zip(t._COLD, (
        "I acted like it was fine. It wasn't. Got a minute?",
        "You brushed me off the other day. What was that about?",
        "I tried laughing it off. It didn't work. Can we talk?",
        "I keep thinking about what you said. Did I misunderstand?",
        "We didn't finish talking. I was a little hurt. Is now okay?")))
    data.update(zip(t._UPSET["silence"] + t._UPSET["cold"], (
        "Waiting all that time for an answer hurt. When can we talk?",
        "I know replies can take a while. I just feel like I'm always starting over. Do you?",
        "That meant a lot to me. Could you please take it seriously?",
        "Remember when I went quiet? Something you said hurt. Can I explain?")))
    data.update(zip(t._OPEN, (
        "Hey! If you're free. I've walked past this door three times.",
        "Can we talk here? They won't hear us.",
        "Usually I have so much to tell you. Today it's hard to start.",
        "The more I think about it, the less I know what you meant.",
        "Got a minute before class starts?")))
    return data


def _name(text, people, hero):
    for person in people:
        full = person.get("name", "")
        if full and full in text:
            text = text.replace(full, loc.name(full))
    if hero and korean(hero):
        text = text.replace(hero, loc.romanize(hero))
    return text


def render(text, people=(), hero=""):
    if not loc.english() or not korean(text):
        return text
    data = terms()
    raw = text.strip()
    if "OpenGameArt" in raw and "나눔고딕" in raw:
        return (text.replace("캐릭터 원화", "Character art")
                .replace("글꼴", "Font").replace("나눔고딕", "Nanum Gothic")
                .replace("배경  /  OpenAI 이미지 생성 도구", "Backgrounds  /  OpenAI image generation")
                .replace("배경 음악", "Music")
                .replace("음악과 효과음은 OpenGameArt의 CC0 음원을 사용했습니다.",
                         "Includes CC0 music and sound effects from OpenGameArt.")
                .replace("효과음", "Sound effects"))
    if raw in data:
        return text.replace(raw, data[raw])
    if raw == "한국어":
        return text
    if raw.startswith("서울  ·  "):
        return "Seoul  ·  " + loc.place(raw.split("·")[-1].strip())
    if raw.endswith(" 한 개를 가방에 담았어요."):
        item = raw.removesuffix(" 한 개를 가방에 담았어요.")
        return "Added to bag   " + data.get(item, item)
    if raw.endswith(" 선물을 보냈어!"):
        return "Sent a gift · " + data.get(raw.split(" 선물을")[0], "a gift")
    if raw.endswith(" 선물을 건넸다."):
        return "I gave her " + data.get(raw.split(" 선물을")[0], "a gift") + "."
    if raw.startswith("선물을 건넸다."):
        return "Gift given  ·  " + data.get(raw.split("·")[-1].strip(),"")
    if raw.endswith(" 차림으로 돌아왔다."):
        return "She comes back in a " + ui.translate(raw.split(" ")[0]).lower() + "."
    if raw.startswith("고마워! "):
        return "Thanks! " + render(raw[5:],people,hero)
    if raw.startswith("쉬는 시간, 교실 뒷문에 낯익은 얼굴이 보였다. ") or raw.startswith("쉬는 시간에 자리에서 일어나다가 "):
        who = next((loc.name(p["name"]) for p in people if p.get("name") in raw), "a familiar face")
        return "At break I spot " + who + " by the back door. She waves me over."
    if raw.startswith("하늘고 ") or raw.startswith("다른 고등학교 "):
        raw = re.sub(r"(\d)학년 (\d+)반",r"Class \1-\2",raw)
    import rw_en_story
    import rw_en_tension
    out = rw_en_story.translate(rw_en_tension.translate(raw))
    if korean(out):
        out = ui.translate(out)
    if korean(out):
        out = loc.dates(_name(out, people, hero))
    if korean(out):
        out = re.sub(r"([123])학년\s*(\d+)반",r"Class \1-\2",out)
        out = re.sub(r"(?<!\d)(1[5-9])세",r"\1 years old",out)
        out = re.sub(r"친구\s*([AB])",r"Friend \1",out)
        out = re.sub(r"([가-힣X]+(?: [가-힣X]+)*)", lambda m: data.get(m[1],m[1]), out)
    return text.replace(text.strip(),out)
