"""English display copy for school reconciliations and prewritten RINE turns.

Keep the original plan labels in save data, as later invitations read them.
"""
import re

import rw_locale as loc


_LINES = {
    "그렇게 말하면 나도 상처받아. 조금만 다르게 말해 줄래?":
        "That hurt. Could you put it a little differently?",
    "나한테 그런 말은 안 했으면 좋겠어. 듣고 나니까 속상해.":
        "Please don't talk to me like that. It really upset me.",
    "지금 그 말은 좀 심했어. 잠깐 쉬었다가 얘기하자.":
        "That was harsh. Let's take a break and talk later.",
    "말해 줘서 고마워. 아직은 좀 속상해. 조금만 천천히 얘기하자.":
        "Thanks for saying that. I'm still upset. Can we take this a little slower?",
    "응. 그 말 듣고 싶었어. 아까 하다 만 얘기 마저 해도 돼?":
        "Yeah. I needed to hear that. Can I finish what I was saying earlier?",
    "괜찮아. 무슨 일 생긴 건가 했어. 네 얘기 들으니까 마음이 놓여.":
        "It's okay. I thought something happened. I'm glad you told me.",
    "응. 들을게.": "Yeah. I'm listening.",
    "복도에서 뛰어가는 발소리가 멀어졌다. 우리는 뒷문 옆 벽에 나란히 기댔다.":
        "Running footsteps fade down the hall. We lean against the wall by the back door, side by side.",
    "교실 앞문으로 아이들이 빠져나갔다. 뒷문에 남은 건 우리 둘뿐이었다.":
        "Everyone files out the front of the classroom. It's just us by the back door.",
    "그때 넌 그냥 툭 넘겼잖아. 나는 말 꺼내기까지 한참 걸렸는데.":
        "You just brushed it off. It took me forever to work up the nerve to tell you.",
    "내가 뭐 물어보고 나면 대화가 거기서 뚝 끊기잖아. 난 그게 좀 속상해.":
        "Every time I ask a question, the conversation just stops. It kind of hurts.",
    "생각이 다른 건 괜찮아. 내가 왜 그런 말 했는지 한 번만 물어봐 줬으면 했어.":
        "It's okay if you disagree. I just wish you'd asked why I said it.",
    "바로 답하라는 건 아니야. 혹시 내가 불편한데 계속 말 거는 건가 싶어서.":
        "You can take your time answering. I just started wondering if my texts were bothering you.",
    "네 말을 너무 쉽게 넘겼어. 미안해.": "I brushed you off. I'm sorry.",
    "기다리게 해서 미안해. 네가 불편한 건 아냐.": "Sorry I kept you waiting. You weren't bothering me.",
    "그때 하려던 말, 지금 들어도 될까?": "Can I hear what you were going to say?",
    "네가 제일 신경 쓰였던 게 뭐야?": "What bothered you the most?",
    "나도 생각을 좀 정리하고 싶어. 잠깐만 시간을 줘.": "Give me a minute. I need to sort out my thoughts, too.",
    "…응. 나 이 말 듣고 싶었나 봐.": "…Yeah. I think that's what I needed to hear.",
    "한참 동안 비틀고 있던 교복 소매가 펴졌다. 그러고 보니 나도 주먹을 꼭 쥐고 있었다.":
        "She lets go of the sleeve she's been twisting. Only then do I notice I've been clenching my fists, too.",
    "나도 애써 괜찮은 척하지 않고 서운하면 말할게.": "Next time it hurts, I'll tell you. I won't pretend I'm fine.",
    "나도 혼자 결론부터 내리지 않을게. 바쁠 땐 천천히 보내도 돼.":
        "I'll try to stop jumping to conclusions. If you're busy, just text me when you can.",
    "너한테 말한 걸 괜히 후회하게 되더라. 그런 기분이 싫었어.":
        "It made me wish I'd never said anything. I hated feeling that way.",
    "뭘 잘못 보냈나 싶어서 내가 쓴 말만 몇 번씩 다시 봤거든.":
        "I kept rereading my messages, trying to figure out what I'd said wrong.",
    "그런 줄은 몰랐어. 말해 줘서 고마워.": "I had no idea. Thanks for telling me.",
    "응. 오늘은 여기까지만 할래. 그래도 말하고 나니까 좀 낫다.":
        "Yeah. Let's leave it there for today. I feel a little better saying it out loud.",
    "알겠어. 지금 바로 말하기 어려울 수도 있지.": "Okay. I get it if you're not ready to talk.",
    "한 걸음 물러난 그 애가 내가 지나갈 자리를 내줬다.": "She steps back to let me pass.",
    "나도 좀 생각해 볼게. 얘기할 마음이 들면 그때 말해 줘.":
        "I'll think it over, too. Let me know when you're ready to talk.",
    "애들 앞에선 좀 부끄러워. 우리 둘이 먼저 얘기할까?":
        "I'd be embarrassed in front of everyone. Can we talk in private first?",
    "그 얘긴 우리 둘이 있을 때 해 줘. 기다릴게.": "Tell me when it's just us. I'll wait.",
    "응, 나도 막힌 데 표시해 갈게. 그때 같이 풀어 보자.":
        "I'll mark the ones I'm stuck on, too. Let's work through them together.",
    "응, 교문 앞에서 기다릴게. 같이 들어가자!": "I'll wait by the gate. Let's walk in together!",
    "응, 그때 보자. 나도 잊지 않고 있을게.": "See you then. I'll remember!",
    "그때 우리 둘이 얘기하자. 나도 할 말 있어.": "Let's talk in private then. I've got something to tell you, too.",
    "응, 학교에서 보자!": "See you at school!",
    "이미 잡아 둔 약속 있지 않아? 그거 먼저 확인해 봐.": "Don't you already have plans? Check first.",
    "좋아! 어디서 만날까?": "Sure! Where should we meet?",
    "좋아, 같이 숙제하자. 어디서 만날까?": "Let's do our homework together. Where should we meet?",
    "좋아, 같이 공부하자. 어디서 만날까?": "Let's study together. Where should we meet?",
    "좋아, 시험 같이 공부하자. 어디서 만날까?": "Let's study for the test. Where should we meet?",
}
for _subject, _label in (("수학","math"), ("영어","English"), ("한국사","Korean history"),
                         ("국어","Korean"), ("과학","science"), ("사회","social studies")):
    _LINES["좋아, "+_subject+" 같이 공부하자. 어디서 만날까?"] = (
        "Let's study "+_label+" together. Where should we meet?")


def translate(text):
    if text in _LINES:
        return _LINES[text]
    if text.startswith("내일 ") and text[3:] in _LINES:
        return "Tomorrow works! " + _LINES[text[3:]]
    pin = re.fullmatch(r"(오늘|내일) (.+)에서 만날래\?", text)
    if pin:
        place = "my place" if pin[2] == "우리 집" else loc.place(pin[2])
        if place in {"Swimming Pool", "Arcade", "Conservatory", "Cinema", "Ballpark",
                     "Art Museum", "Aquarium", "Beach"}:
            place = "the " + place.lower()
        return "Want to meet at " + place + (" today?" if pin[1] == "오늘" else " tomorrow?")
    return text
