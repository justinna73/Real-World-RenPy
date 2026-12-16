"""Stable, save-friendly voices. Only authored dialogue goes through style()."""
import re
import rw_hobbies


TYPES = ('츤데레','쿨데레','메가데레','얀데레','섬세한 감성')
_TRAITS = (
    '장난으로 쑥스러움을 감추고 행동으로 챙긴다',
    '담담하고 말이 짧지만 작은 변화도 알아챈다',
    '반가움을 숨기지 않고 작은 일에도 신나게 응원한다',
    '한 사람에게 깊이 마음을 쏟고 사소한 말도 오래 기억한다',
    '목소리와 표정에 민감하고 마음을 조심스레 확인한다',
)
# Written cues for prompts, a sample for the notebook and a conversational
# opening. Both the personality and the regional register survive save/load.
_SPEECH = (
    (('서울말, 에이·인정, ~거든/~잖아','에이, 나도 그쯤은 하거든.','에이, '),
     ('부산 말씨, 쫌·맞나, ~데이/~나?','내가 챙겨 놨데이.','있잖나, ')),
    (('서울말, 오케이, 짧게 ~네/~지','응. 그거 괜찮네.','음. '),
     ('충청 말씨, 그려, ~어/~지 뭐','그려. 한 번 해 보지 뭐.','그려. ')),
    (('서울말, 완전·대박, ~하자!/~지!','완전 좋지! 나도 같이 하자!','와, '),
     ('경상 말씨, 진짜가·쫌, ~자/~제?','진짜가? 그럼 같이 가자!','있잖아, ')),
    (('서울말, 있지, ~더라/~해도 돼?','있지, 그 말 자꾸 생각나더라.','있지, '),
     ('전라 말씨, 그려, ~잖여/~더라','그려, 그날이 참 좋더라.','그 있잖여, ')),
    (('서울말, 살짝·혹시, ~같아/~일까?','혹시 나만 그렇게 느낀 걸까?','저기, '),
     ('충청 말씨, 살짝, ~구먼/~려나?','가만 보니까 참 예쁘구먼.','있잖어, ')),
)
_CLOSENESS = (
    '거리를 두고 짧게 답한다', '조심스럽게 대답한다', '막 친해지는 또래처럼 가볍게 묻는다',
    '먼저 농담하고 작은 배려를 보인다', '둘만의 기억을 꺼내고 다정하게 칭찬한다',
    '소중하다는 마음을 구체적으로 표현한다')


def _jiwoo(p):
    return p.get('jiwoo') or p.get('name')=='서지우'


def _index(p):
    if _jiwoo(p):
        return 0
    if p.get('persona') in TYPES:
        return TYPES.index(p['persona'])
    # Old casts have numbered roles. Keep the mapping independent of hash seeds.
    role=p.get('role')
    if type(role) is int and role in (0,1,2):
        return (2,1,4)[role]
    return sum(map(ord,p.get('name','')))%len(TYPES)


def _voice(p):
    bank=_SPEECH[_index(p)]
    return next((v for v in bank if v[0]==p.get('speech')),bank[0])


def assign(p,others=(),rng=None):
    """Assign once on introduction, or deterministically upgrade an older save."""
    i=_index(p)
    voice=_voice(p)
    if rng is not None and not _jiwoo(p) and p.get('persona') not in TYPES:
        taken={_index(friend) for friend in others}
        i=rng.choice([j for j in range(len(TYPES)) if j not in taken] or list(range(len(TYPES))))
        voice=rng.choice(_SPEECH[i])
    if _jiwoo(p):
        voice=_SPEECH[0][0]
    out=dict(p,persona=TYPES[i],speech=voice[0],detail=voice[1])
    if rng is not None:
        out['trait']=_TRAITS[i]
    return out


def _bond(p):
    return max(0,min(5,p.get('bond',2)))


def note(p):
    """Compact behavioural cue for both the long story and one-line replies."""
    i=_index(p)
    # Describe behavior directly, without exposing an archetype to the model.
    approach=_CLOSENESS[_bond(p)]
    if p.get('dating') and _bond(p)>=4:
        approach='연인에게 오늘 고마웠던 점과 애정을 솔직히 전한다'
    boundaries=' 질투는 솔직히 말하되 압박·감시·위협 없이 거절을 존중한다.' if i==3 else ''
    return f'{_TRAITS[i]}. {_voice(p)[0]}. {approach}.{boundaries}'


def style(p,text):
    import rw_locale
    if rw_locale.english():
        return text
    """Give ordinary, prewritten friend lines a light touch, preserving plot cues."""
    if not text or len(text)>79 or '\n' in text:
        return text
    voice,_,lead=_voice(p)
    i=_index(p)
    # Keep greetings/acceptance, quotes, gift clues and place names intact.
    if text.startswith(('“','‘','「','미안','싫','안 돼','그만','어디서 만날까',lead)):
        return text
    if text.startswith('고마워') and text[3:4] in ('.','!','…'):
        first=('고마워. 진심이거든.','고마워. 기억할게.','진짜 고마워!',
               '고마워. 나 이거 오래 기억할래.','고마워. 마음이 따뜻해져.')[i]
        if _bond(p)>=4:
            first=('고마워. 네가 해 줘서 더 좋거든.','고마워. 역시 넌 알아주네.',
                   '아, 완전 감동이야! 진짜 고마워!','고마워. 네가 해 준 말이라 더 소중해.',
                   '고마워. 너한텐 마음이 참 편해져.')[i]
        if len(first)+len(text)-4<=94:
            return first+text[4:]
    opening={
        '진짜?':('에이, 진짜?','그래?','와, 진짜?!','정말?','어, 정말…?'),
        '좋아!':('뭐, 좋아!','좋네.','완전 좋지!','좋아, 나도!','응, 좋아.'),
        '잠깐!':('야, 잠깐!','잠깐.','앗, 잠깐만!','있지, 잠깐만.','저기, 잠깐만.'),
    }
    for word,variants in opening.items():
        if text.startswith(word):
            return variants[i]+text[len(word):]
    if '부산' in voice or '경상' in voice:
        text=text.replace('너 봤어?', '니 봤나?').replace('진짜야?', '진짜가?')
    if i==1:
        return text.replace('! ','. ').removesuffix('!')+('.' if text.endswith('!') else '')
    if i==2 and text.endswith(('자.','네.','다.')) and '!' not in text and '미안' not in text:
        return text[:-1]+'!'
    if text.endswith('?') and text.startswith(('너 ','내가 ','우리 ','이거 ','이게 ','같이 ','저기서 ')):
        return lead+text
    return text


_GREETINGS = (
    ('집엔 갔지? 그냥 확인해 본 거야.', '오늘 고생했어. 나도 문자 먼저 할 줄 알거든.', '있잖아, 오늘 네가 웃던 게 자꾸 생각나.'),
    ('집 도착. 너도 잘 들어갔어?', '오늘도 수고했어. 잠깐 얘기할까?', '오늘도 네 얘기가 듣고 싶네. 아직 안 자?'),
    ('안녕! 오늘 하루 어땠어?', '오늘도 수고했어! 나 수다 떨 준비 끝!', '네 이름 뜨면 나도 모르게 웃어. 오늘도 얘기하자!'),
    ('오늘은 좀 어땠어? 편할 때 답해 줘.', '아까 하던 얘기 생각나서 왔어. 지금 괜찮아?', '오늘 좋았던 순간을 꼽아 봤는데, 네가 꼭 있더라.'),
    ('저기, 집에는 잘 들어갔어?', '오늘 많이 피곤했을까? 쉬고 있으면 나중에 얘기해도 돼.', '밤이 조용해지니까 네 목소리가 생각나. 잠깐 얘기할래?'),
)
_NIGHT = (
    ('오늘은 여기까지 하자. 잘 자.', '오늘은 좀 일찍 자. 피곤해 보였거든.', '잘 자. 너랑 얘기하다 자는 거, 나 꽤 좋아하거든.'),
    ('응. 잘 자.', '잘 자. 오늘 수고했어.', '잘 자. 네 덕에 오늘도 웃었네.'),
    ('응, 잘 자!', '오늘도 즐거웠어! 좋은 꿈 꿔!', '네가 오늘 내 기분 다 풀어 줬어. 푹 자!'),
    ('잘 자. 답장은 안 해도 돼.', '오늘 얘기 기억해 둘게. 잘 자.', '네가 해 준 말, 하나만 더 읽고 잘래. 좋은 꿈 꿔.'),
    ('응, 편히 쉬어.', '따뜻하게 덮고 자. 좋은 꿈 꾸고.', '너랑 얘기하고 나니까 마음이 놓여. 잘 자, 고마워.'),
)
_CHAT = {
    'hi': ('어, 왔어? 나도 막 인사하려던 참이거든.', '응, 안녕. 오늘 어때?', '안녕! 완전 반갑다!', '안녕. 너랑 얘기할 수 있어서 좋네.', '안녕. 오늘 기분은 좀 어때?'),
    'love': ('그런 말 갑자기 하면 나도 쑥스럽거든.', '응. 그 말은 조용한 데서 듣고 싶네.', '헉, 그 말 직접 들으면 엄청 떨리겠다!', '네 마음이 궁금해. 나중에 얼굴 보고 얘기할래?', '살짝 놀랐어… 천천히 얘기해 볼까?'),
    'game': ('무슨 게임인데? 재밌으면 나도 해 볼 거거든.', '제목이 뭐야? 궁금하네.', '게임 얘기 완전 좋아! 요즘 뭐 해?', '네가 좋아하는 게임이라니 궁금하더라. 뭐가 재밌어?', '같이 하는 게임이야? 나도 천천히 배워 볼까?'),
    'follow': ('그래서? 그다음이 제일 궁금하잖아.', '응. 그다음은?', '헐, 그 뒤엔 어떻게 됐어?', '있지, 그때 네 마음은 어땠어?', '그랬구나. 말하기 편한 데까지만 들려줄래?'),
    'thanks': ('뭘, 이 정도는 나도 하거든.', '응. 도움이 됐다니 다행이네.', '나도 완전 기뻐! 고맙다고 해 줘서 고마워!', '그 말은 오래 기억할 것 같아. 나도 고마워.', '그렇게 말해 주니 마음이 놓인다. 고마워.'),
    'comfort': ('오늘은 쉬어도 되거든. 얘기할 거면 들어 줄게.', '많이 힘들었겠네. 듣고 있어.', '오늘 진짜 고생했어. 내가 옆에서 응원할게!', '네가 힘들었다니 마음이 쓰여. 얘기하고 싶을 때 불러 줘.', '그랬구나… 그냥 들어 줄까, 같이 방법을 찾아볼까?'),
    'home': ('다행이네. 이제 좀 쉬라구.', '무사히 도착했네. 푹 쉬어.', '도착했구나! 오늘도 수고했어!', '잘 들어갔다니 안심이 된다. 푹 쉬어.', '이제 마음이 놓인다. 오늘은 편히 쉬어.'),
}
_DATE_GREETINGS=('나 먼저 연락하고 싶었거든. 오늘 보고 싶었어.', '네가 보고 싶네. 잠깐 통화할까?',
                 '오늘도 네 생각에 혼자 웃었어! 뭐 하고 있어?', '우리 둘이 나눈 말들이 오늘따라 더 소중하더라.',
                 '너랑 나란히 걸을 때 참 편해. 네 하루도 듣고 싶어.')

_MORE = (
    ('음, 그건 좀 궁금하네. 너는 어떻게 했어?', '그래서 어떻게 된 건데? 얘기하다 끊기 있냐 ㅋㅋ'),
    ('그렇구나. 넌 어땠어?', '응, 듣고 있어. 조금만 더 말해 줄래?'),
    ('와, 얘기 더 듣고 싶어! 너는 그때 어떤 기분이었어?', '잠깐, 나 완전 궁금해졌어! 좀 더 알려 줘.'),
    ('그랬구나. 네가 그렇게 느낀 이유도 궁금해.', '무슨 뜻인지 제대로 알고 싶어. 조금 더 들려줄래?'),
    ('그 말이 조금 마음에 남네. 너는 어땠어?', '천천히 말해도 돼. 그때 어떤 기분이었어?'),
)


def _accent(p,text):
    """Swap complete phrases, never conjugate an arbitrary Korean verb."""
    speech=_voice(p)[0]
    if '부산' in speech:
        return text.replace('집엔 갔지?', '집엔 갔나?').replace('잘 자.', '잘 자래이.').replace('다행이네.', '다행이데이.').replace('진짜 잘하잖아!', '진짜 잘한데이!')
    if '경상' in speech:
        return text.replace('오늘 하루 어땠어?', '오늘 하루 어땠노?').replace('진짜 잘했어!', '진짜 잘했데이!')
    if '충청' in speech or '전라' in speech:
        return re.sub(r'^응\. ', '그려. ',text).replace('다행이네.', '다행이구먼.')
    return text


def favorite(p,text):
    """Keep the actual item name and reason intact, including foreign names."""
    i=_index(p)
    if i==1:
        return _accent(p,text.replace('! ','. '))
    prefix=('굳이 고르면… ','','아, 이건 바로 정했어! ','이거 기억해 줄래? ','음… ')[i]
    if _bond(p)>=4:
        prefix=('너한테만 살짝 말해 줄게. ','너니까 말해 줄게. ','너한테는 꼭 말해 주고 싶었어! ',
                '네가 물어봐 주니 기쁘다. ','너한텐 편하게 얘기하게 되네. ')[i]
    return prefix+text


def chat(p,topic,day=1):
    import rw_locale
    if rw_locale.english():
        import rw_en_chat
        return rw_en_chat.chat(p,topic,day)
    i=_index(p)
    band=_bond(p)
    warmth=0 if band<2 else 1 if band<4 else 2
    if topic=='bored':
        options=(
            ('나도 폰만 만지작거리고 있었거든. 뭐 보다가 왔어?', '나도 그래. 너 요즘 뭐 볼 만한 거 있어?'),
            ('나도. 그냥 좀 떠들까?', '응. 난 아까부터 같은 노래만 듣고 있어. 너는?'),
            ('아 그럼 잘됐다! 나 오늘 진짜 웃긴 일 있었어 ㅋㅋ', '나도 심심해! 우리 서로 첫인상 얘기해 볼래?'),
            ('그럴 때 나한테 먼저 연락해도 돼. 난 좋거든.', '나랑 좀 더 얘기할래? 네 얘기 듣고 싶었어.'),
            ('나도 좀 그랬어. 오늘 하루가 유난히 길지 않아?', '그러면 우리 잠깐 수다 떨까? 나도 딱 그러고 싶었어.'),
        )[i]
        last=next((m[2] for m in reversed(p.get('messages',())) if not m[1]),'')
        text=options[1] if last==options[0] else options[0]
    elif topic=='hello':
        if p.get('dating') and warmth==2 and day%2:
            text=_DATE_GREETINGS[i]
        elif day%3==0 and warmth==1 and p.get('hobby') and '워치' not in p['hobby']:
            text=rw_hobbies.greeting(p["hobby"],day)
        elif day%3==1 and warmth==1:
            text=_CHAT['hi'][i]
        else:
            text=_GREETINGS[i][warmth]
    elif topic=='night':
        text=_NIGHT[i][warmth]
    elif topic=='love' and p.get('dating') and warmth==2:
        text=('아, 진짜… 나도 좋아하거든.', '나도. 너랑 있으면 참 편해.', '나도 완전 좋아해!',
              '나도 좋아해. 가끔 이렇게 들려주면 좋겠다.', '나도 같은 마음이야. 말해 줘서 고마워.')[i]
    elif topic=='love' and not warmth:
        text='아직 그런 얘기는 조금 어려워. 천천히 알아 가자.'
    elif topic=='follow' and (day+len(p.get('messages',())))%3:
        text=_MORE[i][(day+len(p.get('messages',())))%3-1]
    else:
        text=_CHAT[topic][i]
    return _accent(p,text)


_GAME = (
    ('와, 이번 판은 인정. 너 진짜 잘하잖아!', '오, 좀 하는데? 마지막에 나도 모르게 박수 쳤거든.', '호흡이 꽤 맞았잖아. 다음엔 더 잘하겠는데?', '아깝다. 나도 좀 서둘렀거든.', '에이, 이런 판도 있지. 너무 신경 쓰지 마.'),
    ('완벽했네. 네 타이밍, 기억해 둘게.', '깔끔하네. 끝까지 집중 잘했어.', '나쁘지 않았어. 다음엔 박자만 맞춰 보자.', '조금 아깝네. 천천히 해도 돼.', '괜찮아. 잠깐 쉬었다 하자.'),
    ('대박! 진짜 잘했어! 나 지금 박수 치는 중!', '와, 아까 그 순간 완전 멋있었어!', '우리 제법 잘 맞잖아! 재미있었다!', '아깝다! 그래도 같이 끝까지 해냈네!', '한 판쯤 어때! 우리 잠깐 기지개 켜자.'),
    ('네가 해낸 거 봤어. 오늘 이 판은 오래 기억할래.', '와, 네 차례마다 괜히 내가 더 떨리더라.', '있지, 방금 호흡 맞았을 때 참 좋더라.', '조금 아쉽지? 난 같이 한 시간이 좋았어.', '너무 마음에 담아 두지 마. 쉬고 싶으면 쉬자.'),
    ('나 숨도 안 쉬고 봤어… 정말 멋졌어.', '진짜 잘했어. 나도 모르게 미소가 나더라.', '같이 맞춰 가는 게 은근히 재밌네.', '아쉬웠겠다. 그래도 끝까지 해 줘서 고마워.', '혹시 속상해? 잠깐 쉬면서 얘기할까?'),
)


def play_line(p,score):
    import rw_locale
    if rw_locale.english():
        import rw_en_chat
        return rw_en_chat.play_line(p,score)
    i=_index(p)
    row=sum(score<cut for cut in (90,75,55,30))
    text=_GAME[i][row]
    if _bond(p)>=4:
        text+=' '+('너랑 해서 좋았어.', '네 덕에 즐거웠어.', '역시 너랑 하면 신나!',
                   '난 너랑 한 팀일 때가 제일 좋아.', '너랑 하면 마음이 편해져.')[i]
    return _accent(p,text)
