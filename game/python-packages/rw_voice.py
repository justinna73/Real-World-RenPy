"""Deterministic hero voice for the student card and generated conversations."""

# One or two leading strengths. The second version gains confidence with practice.
_STYLES = {
    (0,): (
        ("호기심 많은 짝꿍", "궁금한 건 한 번 더 물어봐요.", "잠깐, 그다음엔 어떻게 됐어?"),
        ("차분한 탐구가", "복잡한 얘기도 쉬운 예를 들어 풀어요.", "아, 이거 게임 맵이랑 좀 비슷하다.")),
    (1,): (
        ("활기찬 친구", "짧은 농담을 건네고 먼저 움직여요.", "야, 우리 한 번 해 볼까?"),
        ("든든한 행동파", "먼저 앞장서다 친구에게 보폭을 맞춰요.", "나 좀 빨랐지? 같이 가자.")),
    (2,): (
        ("알뜰한 살림꾼", "소소하게 즐길 거리를 잘 찾아내요.", "그거 반씩 나눠 먹으면 딱인데."),
        ("여유로운 친구", "선택지가 많아도 친구의 취향부터 물어요.", "난 둘 다 좋은데, 넌 뭐가 끌려?")),
    (0,1): (
        ("직접 해보는 편", "궁금하면 친구와 함께 시험해 봐요.", "진짜 그런가? 우리 해 보자."),
        ("끈기 있는 도전자", "일이 꼬여도 웃으며 다른 방법을 찾아요.", "아까랑 순서만 바꿔 볼까?")),
    (0,2): (
        ("꼼꼼한 계획파", "시간과 비용을 따져 작은 계획을 세워요.", "잠깐, 더 가까운 데가 있을걸?"),
        ("눈치 빠른 길잡이", "친구가 흘린 말까지 기억해 대안을 내요.", "너 저번에 이거 궁금하다며.")),
    (1,2): (
        ("동네 탐험가", "새로운 곳을 보면 같이 가자고 해요.", "저기, 우리 처음 보는 데 맞지?"),
        ("다정한 추진파", "같이 즐길 일을 찾고 친구의 답을 기다려요.", "내가 알아볼게. 너도 괜찮으면!")),
}
_BALANCED = (
    ("조심스러운 새내기", "잠깐 망설여도 솔직하게 말을 걸어요.", "저기, 나도 같이 해도 돼?"),
    ("편안한 말동무", "가볍게 농담하고 친구의 얘기에 귀 기울여요.", "아, 나만 그런 줄 알았잖아."),
    ("믿음직한 친구", "슬쩍 손을 내밀고 친구가 정할 틈을 줘요.", "같이 해 줄까? 천천히 생각해 봐."),
    ("여유로운 해결사", "웃으며 긴장을 풀고 할 일을 나눠요.", "잠깐만, 우리 한 개씩만 맡아 볼까?"))


def profile(study, fitness, money):
    """Return (title, description, instruction). Never store dialogue or spend money."""
    bands = (sum(study>=x for x in (5,20,50)), sum(fitness>=x for x in (5,20,50)),
             sum(money>=x for x in (50000,100000,200000)))
    top = max(bands)
    leaders = tuple(i for i,b in enumerate(bands) if b==top)
    if len(leaders)==3:
        # Within one band still recognise a clear lead, including after the cap.
        budget = money//10000 if money<50000 else 5+(money-50000)*3//10000
        points = study,fitness,budget
        peak = max(points)
        if peak-min(points)>=max(3,peak*.3):
            leaders = tuple(i for i,v in enumerate(points) if v>=peak*.85)
    title,desc,sample = (_BALANCED[top] if len(leaders)==3
                         else _STYLES[leaders][int(top>=2)])
    thought = ("모르면 솔직히 묻고", "말의 앞뒤를 짚고", "쉽게 예를 들고", "핵심을 짧게 짚고")[bands[0]]
    action = ("한 박자 쉬어 간다", "가볍게 나선다", "먼저 움직이되 보폭을 맞춘다", "친구가 지치면 먼저 쉬자고 한다")[bands[1]]
    spending = ("소소한 재미를 찾는다", "부담을 살핀다", "여유가 있어도 취향을 먼저 묻는다", "상대가 편한 선택지를 건넨다")[bands[2]]
    instruction = (f"주인공은 또래에게 반말. {desc} {thought} {action}. "
                   f"돈 얘기엔 {spending}. 말투 예시 ‘{sample}’ "
                   "자연스럽게 변주해. 성향·수치 언급과 선택 대행은 금지.")
    return title,desc,instruction
