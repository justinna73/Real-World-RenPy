"""English interface catalog. Only display strings pass through this module.

Keep Korean game state, match keys, save values and network payloads intact.
Names, dates, product titles and locations in formatted captions are left to
the calling display layer. No network requests or persistent text cache.
"""
from calendar import month_name
import re


_TEXT = {
    # Main menu, story controls and file management
    "서울  /  열여섯의 봄": "Seoul  /  Sweet Sixteen",
    "새로 시작": "New Game",
    "이어하기": "Continue",
    "환경 설정": "Settings",
    "종료": "Quit",
    "닫기": "Close",
    "저장": "Save",
    "불러오기": "Load",
    "처음 화면": "Main Menu",
    "처음 화면으로": "Main Menu",
    "게임 정보": "About",
    "도움말": "Help",
    "돌아가기": "Back",
    "기록": "Log",
    "설정": "Settings",
    "취소": "Cancel",
    "확인": "OK",
    "예": "Yes",
    "아니요": "No",
    "다음  >": "Next  >",
    "자동 저장": "Autosave",
    "빈 슬롯": "Empty Slot",
    "동기화 올리기": "Upload Saves",
    "동기화 받기": "Download Saves",
    "화면": "Display",
    "창 모드": "Windowed",
    "전체 화면": "Fullscreen",
    "대화 글자 크기": "Text Size",
    "기본": "Default",
    "크게": "Large",
    "배경 음악": "Music",
    "효과음": "Sound Effects",
    "미리 듣기": "Test",
    "AI 연결 설정": "AI Settings",
    "클릭하거나 스페이스 키를 누르면 다음 대사로 넘어갑니다.": "Click or press Space to advance.",
    "도입부와 AI 대화는 모두 읽은 뒤 선택지가 열려요.": "Finish the opening or AI scene to see your choices.",
    "아직 나눈 대화가 없어요.": "No conversations yet.",
    "서울에서 첫걸음": "Getting Started in Seoul",
    "클릭, Enter 또는 Space로 대사를 읽어요. 일반 만남에서는 대사를 고르고, RINE이나 집에 초대한 친구와는 직접 입력한 뒤 Enter로 보내요.": "Click or press Enter or Space to read on. Pick a reply during a scene. On RINE and during home visits, type your own reply and press Enter.",
    "휠을 올리면 기록이 열리고, 내리면 읽은 대사만 넘겨요. 클릭하거나 Esc를 누르면 멈춰요.": "Scroll up to open the log. Scroll down to skip lines you've read. Click or press Esc to stop.",
    "F5로 빠르게 저장하고 F9로 불러와요. H로 대화창을 숨기고 클릭하면 다시 보여요.": "Press F5 to quicksave or F9 to quickload. Press H to hide the dialogue box. Click to bring it back.",
    "평일엔 학교 수업 후, 주말엔 아침부터 행선지를 골라요. 만남 후에는 한 가지 활동이나 휴식을 선택하세요.": "Pick a destination after class on weekdays or in the morning on weekends. After your outing, choose an activity or rest.",
    "공부와 체력은 5·20·50점, 알바는 소지금 5만·10만·20만 원에서 더 어려운 단계가 열려요.": "Study and Fitness unlock harder levels at 5, 20 and 50 points. Work unlocks them at 50,000, 100,000 and 200,000 won.",
    "RINE에 ‘내일 수국공원에서 만날래?’처럼 보내면 다음 날 지도에 빨간 느낌표가 나타나요.": "Make plans on RINE, like “Meet at Hydrangea Park tomorrow?” A red exclamation mark shows the meeting spot on the map.",
    "F2로 가방을 열어 학생증, 친구 수첩, 선물을 확인하세요. 가방을 열면 미니게임이 잠시 멈춰요.": "Press F2 to open your bag for your student ID, friends and gifts. This pauses minigames.",
    "F3을 누르면 지난 대화를 다시 읽을 수 있어요.": "Press F3 to read past conversations.",
    "저장 메뉴에서 진행 상황을 저장하세요. 불러오면 친구와 공통 기록도 복원돼요.": "Use Save to keep your progress. Loading restores your friends and shared memories too.",
    "빠른 저장을 마쳤어요.": "Quicksaved.",
    "읽은 대사": "Seen",
    "전체 스킵": "Skip All",
    "퀵저장": "Q.Save",
    "퀵로드": "Q.Load",
    "숨기기": "Hide",
    "읽은 대사 스킵": "Skip Read",
    "빠른 저장": "Q.Save",
    "빠른 불러오기": "Q.Load",
    "화면 숨기기": "Hide UI",
    "중지": "Stop",
    "스킵 중지": "Stop",
    "AI가 생성한 당신만의 이야기입니다.": "AI created this story just for you.",
    "이름을 알려 주세요": "What's your name?",
    "서울 하늘고 1학년 3반   /   열 글자까지 입력할 수 있어요.": "Haneul High, Seoul  /  Year 1, Class 3  /  Up to 10 characters",
    "시작": "Start",
    "이야기를 이어 받을까요?": "Resume this story?",
    "이어 받기": "Resume",
    "다음 장면으로": "Next Scene",
    "저장 전에 받던 응답이 끊어졌어요.": "The reply in progress was interrupted when you saved.",
    "뭐라고 할까?": "What should I say?",
    "어떻게 대답할까?": "How should I respond?",
    "어떻게 할까?": "What should I do?",
    "다가가기": "Reach out",
    "밀어내기": "Pull away",
    "전송을 중단했어요.": "Sending canceled.",
    "준비된 첫 만남을 처음부터 읽기": "Read the offline introduction from the start",
    "이야기를 다 받지 못했어요.": "Part of the story didn't load.",
    "먼저 잡은 약속이 있어요.": "You already have plans.",
    "지도로 돌아가기": "Back to Map",
    "약속을 취소하고 이동": "Cancel Plans and Go",
    "이야기를 읽지 못해 준비된 장면으로 넘어갑니다.": "Couldn't load the story. Switching to the offline scene.",
    "서울 하늘고등학교   ·   1학년 3반": "Haneul High, Seoul   ·   Year 1, Class 3",
    "여름방학의 마지막 밤": "The Last Night of Summer Break",
    "나만의 서울 생활, 첫 학기를 마쳤다.": "My first semester in Seoul is over.",
    "왠지 좋은 느낌이다.": "I've got a good feeling about this.",
    "왠지 잘못 선택한 것 같다.": "I think I made the wrong choice.",
    "음… 이게 아닌가?": "Hmm… Was that the right thing to say?",
    "기록 폴더를 확인하세요. 게임 저장은 계속할 수 있어요.": "Check your log folder. You can still save your game.",
    "로딩 중": "Loading",

    # Bags, gifts and student profiles
    "가방": "Bag",
    "내 가방": "My Bag",
    "가방 열기": "Open Bag",
    "가방 열기   F2": "Open Bag   F2",
    "휴대폰": "Phone",
    "학생증": "Student ID",
    "친구 수첩": "Friends",
    "선물": "Gifts",
    "선물 가게": "Gift Shop",
    "선물 고르기": "Pick a Gift",
    "내 선물": "My Gifts",
    "나가기": "Leave",
    "가방으로": "Back to Bag",
    "아직 선물이 없어요.": "Your bag is empty.",
    "선물 가게에서 산 물건이 여기에 담겨요.": "Gifts you buy at the shop appear here.",
    "전체": "All",
    "음식": "Food",
    "게임": "Games",
    "운동": "Sports",
    "문구·팬시": "Stationery",
    "패션·취미": "Lifestyle",
    "이 분류에는 보관 중인 선물이 없어요.": "No gifts in this category yet.",
    "가격": "Price",
    "필요": "Needs",
    "구매 후": "Left",
    "한 개 구매": "Buy One",
    "부족": "Short",
    "능력치 부족": "Stats Too Low",
    "소지금 부족": "Not Enough Cash",
    "소지금과 능력치 부족": "Need More Cash and Stats",
    "이 선물을 건넬까요?": "Give this gift?",
    "가방에서 한 개를 꺼냅니다.": "This uses one from your bag.",
    "선물 주기": "Give Gift",
    "선물 건네기": "Give Gift",
    "오늘은 이미 선물을 건넸어요.": "You've already given a gift today.",
    "하루에 한 명에게 한 개만 줄 수 있어요.": "One gift to one person per day.",
    "아직 등록된 친구가 없어요.": "No friends yet.",
    "연인": "Girlfriend",
    "친구": "Friend",
    "학교": "School",
    "성격": "Personality",
    "소개": "About",
    "취미": "Hobby",
    "말버릇": "Speech",
    "좋아하는 선물": "Favorite Gift",
    "아직 몰라요": "Unknown",
    "호감도": "Bond",
    "정말 싫어해요": "Dislikes you",
    "불편해요": "Wary",
    "아직 알아가는 중이에요": "Getting to know you",
    "편한 사이예요": "At ease with you",
    "많이 좋아해요": "Really likes you",
    "아주 소중해요": "Treasures you",
    "공부": "Study",
    "체력": "Fitness",
    "소지금": "Cash",
    "서울   ·   하늘고등학교": "Haneul High   ·   Seoul",
    "이름": "Name",
    "신입생": "New Student",
    "학년": "Year",
    "1학년": "1st",
    "학급": "Class",
    "3반": "3",
    "번호": "No.",
    "17번": "17",
    "학번": "Student No.",
    "하루 두 가지 활동 가능": "Two activities per day",
    "체력 25부터 하루 두 가지 활동 가능": "Two activities per day at 25 Fitness",
    "호기심 많은 짝꿍": "Curious Classmate",
    "궁금한 건 한 번 더 물어봐요.": "You always have one more question.",
    "차분한 탐구가": "Quiet Thinker",
    "복잡한 얘기도 쉬운 예를 들어 풀어요.": "You use examples to explain tricky ideas.",
    "활기찬 친구": "Life of the Party",
    "짧은 농담을 건네고 먼저 움직여요.": "You crack a joke and take the lead.",
    "든든한 행동파": "Steady Leader",
    "먼저 앞장서다 친구에게 보폭을 맞춰요.": "You lead but keep pace with your friends.",
    "알뜰한 살림꾼": "Smart Saver",
    "소소하게 즐길 거리를 잘 찾아내요.": "You find fun in the little things.",
    "여유로운 친구": "Easygoing Friend",
    "선택지가 많아도 친구의 취향부터 물어요.": "You ask what your friends like first.",
    "직접 해보는 편": "Hands-on Learner",
    "궁금하면 친구와 함께 시험해 봐요.": "You try out new ideas with friends.",
    "끈기 있는 도전자": "Determined Explorer",
    "일이 꼬여도 웃으며 다른 방법을 찾아요.": "You smile and try again when plans go awry.",
    "꼼꼼한 계획파": "Careful Planner",
    "시간과 비용을 따져 작은 계획을 세워요.": "You plan around time and money.",
    "눈치 빠른 길잡이": "Attentive Guide",
    "친구가 흘린 말까지 기억해 대안을 내요.": "You remember small hints and offer options.",
    "동네 탐험가": "Local Explorer",
    "새로운 곳을 보면 같이 가자고 해요.": "You invite friends to places you discover.",
    "다정한 추진파": "Thoughtful Organizer",
    "같이 즐길 일을 찾고 친구의 답을 기다려요.": "You suggest fun plans and wait for a reply.",
    "조심스러운 새내기": "Shy Newcomer",
    "잠깐 망설여도 솔직하게 말을 걸어요.": "You hesitate, then speak from the heart.",
    "편안한 말동무": "Easy to Talk To",
    "가볍게 농담하고 친구의 얘기에 귀 기울여요.": "You joke around and listen to your friends.",
    "믿음직한 친구": "Reliable Friend",
    "슬쩍 손을 내밀고 친구가 정할 틈을 줘요.": "You offer help and leave room to choose.",
    "여유로운 해결사": "Cool Under Pressure",
    "웃으며 긴장을 풀고 할 일을 나눠요.": "You ease tension and share the work.",
    "아버지": "Dad",
    "선생님": "Teacher",
    "할아버지": "Older Man",
    "할머니": "Older Woman",
    "아주머니": "Woman",
    "친구 A": "Friend A",
    "친구 B": "Friend B",
    "친구 C": "Friend C",
    "대학생": "College Student",
    "청년": "Young Man",
    "1학년 3반": "Class 1-3",
    "1학년 3반 앞": "Outside Class 1-3",
    "하늘고 복도": "School Hallway",

    # City, RINE and calendar
    "오늘의 활동": "Today's Activities",
    "여름방학  /  자유 시간": "Summer Break  /  Free Time",
    "휴일  /  자유 시간": "Day Off  /  Free Time",
    "서울  /  방과 후": "Seoul  /  After School",
    "약속 장소 고르기": "Pick a Meeting Spot",
    "서울 지도": "Seoul Map",
    "휴대폰으로": "To Phone",
    "서울": "Seoul",
    "동네 지도": "City Map",
    "북한산": "Bukhansan",
    "한강": "Han River",
    "남산": "Namsan",
    "관악산": "Gwanaksan",
    "인천 방면": "To Incheon",
    "RINE으로 데이트 약속": "Date via RINE",
    "가 보고 싶은 곳을 눌러 보자.": "Pick a place to explore.",
    "오늘은 어디로 갈까?": "Where should I go today?",
    "위치 보내기": "Send Pin",
    "두 번째 도전": "Second Activity",
    "오늘의 도전": "Today's Activity",
    "하루에 서로 다른 활동 두 가지를 할 수 있어요.": "You can do two different activities today.",
    "체력이 25가 되면 그날부터 한 번 더 도전할 수 있어요.": "Reach 25 Fitness to do two activities a day.",
    "오늘 도전 완료": "Done Today",
    "집으로 돌아가기": "Go Home",
    "오늘은 쉬고 귀가": "Rest at Home",
    "오늘은 푹 쉬기로 했다.": "I took the day off.",
    "집에 도착했다.": "I'm home.",
    "방으로 가기": "Go to My Room",
    "내 방": "My Room",
    "우리 집": "My Place",
    "네 집": "Your Place",
    "주인공 집 거실": "Living Room",
    "오늘도 수고했어.": "Nice work today!",
    "지금 시간 되는 사람?": "Who's free right now?",
    "잠들기": "Go to Sleep",
    "대화 목록": "Chats",
    "대화 목록으로": "Back to Chats",
    "대화방 메뉴": "Chat Menu",
    "잠든 중": "Asleep",
    "새 메시지": "New message",
    "대화가 없습니다.": "No chats yet.",
    "모두 잠들었어요.": "Everyone's asleep.",
    "홈 화면": "Home",
    "휴대폰 닫기": "Close Phone",
    "선물 보내기": "Send Gift",
    "가방에 선물이 없어요.": "No gifts in your bag.",
    "현재 이야기에서 이 친구와의 연락처, 대화, 약속이 사라집니다. 이전 저장 파일은 유지됩니다.": "This removes this friend's contact, chats and plans from this story. Earlier saves stay intact.",
    "차단하고 삭제": "Block and Remove",
    "지금은 잠들었어요. 내일 다시 이야기해요.": "She's asleep. Try again tomorrow.",
    "전송 중": "Sending",
    "전송": "Send",
    "메뉴 닫기": "Close Menu",
    "집에 초대하기": "Invite Over",
    "지도 위치 보내기": "Share Location",
    "선물 보냄": "Gift Sent",
    "차단": "Block",
    "선물을 보냈습니다": "Gift sent!",
    "이전 대화 보기": "Earlier Messages",
    "다음 대화 보기": "Later Messages",
    "목록": "Chats",
    "데이트": "Date",
    "약속": "Plans",
    "예정된 약속이 없어요.": "No upcoming plans.",
    "아직 연락처가 없어요.": "No contacts yet.",
    "새 친구를 만나면 여기에 표시돼요.": "New friends appear here.",
    "아직 대화가 없어요.": "No messages yet.",
    "아직 주고받은 메시지가 없어요.": "No messages yet.",
    "삼일절": "March 1st Movement Day",
    "삼일절 대체공휴일": "March 1 Holiday",
    "광복절": "Liberation Day",
    "광복절 대체공휴일": "Liberation Day (obs.)",
    "노동절": "Labor Day",
    "학교 재량휴업일": "School Holiday",
    "어린이날": "Children's Day",
    "부처님 오신 날": "Buddha's Birthday",
    "부처님 오신 날 대체공휴일": "Buddha’s Birthday (obs.)",
    "지방선거일": "Local Election Day",
    "현충일": "Memorial Day",
    "제헌절": "Constitution Day",
    "입학식": "Entrance Ceremony",
    "여름방학식": "End of Term",
    "여름방학 시작": "Summer Break Begins",
    "여름방학 마지막 날": "Last Day of Break",
    "개학식": "Back to School",
    "여름방학": "Summer Break",
    "주말": "Weekend",
    "등교일": "School Day",
    "학기 전후": "Out of Term",
    "내 휴대폰": "My Phone",
    "앱 목록": "Apps",
    "달력": "Calendar",
    "오X워치 전적": "OX Watch",
    "메시지": "Messages",
    "대화 기록": "Chat Log",
    "장소 보기": "Places",
    "약속 보기": "Plans",
    "팀 기록": "Team Stats",
    "이전 달": "Prev",
    "다음 달": "Next",
    "일": "Sun",
    "월": "Mon",
    "화": "Tue",
    "수": "Wed",
    "목": "Thu",
    "금": "Fri",
    "토": "Sat",
    "분홍색은 오늘   ·   민트색은 방학": "Pink for today   ·   Mint for break",
    "오늘": "Today",
    "내일": "Tomorrow",
    "지금": "Now",
    "어디서 만날까?": "Where should we meet?",
    "휴일": "Day Off",
    "방과 후": "After School",
    "다가오는 약속": "Upcoming Plans",
    "아직 잡힌 약속이 없어요.": "Nothing planned yet.",
    "함께한 파트너": "Teammates",
    "밤에 방에서 컴퓨터를 켜면 같이 할 수 있어요.": "Play together on your PC at night.",
    "밤": "Night",
    "낮": "Day",
    "저녁": "Evening",
    "휴일 낮": "Day Off",

    # Activities, minigames and rewards
    "점프": "Jump",
    "숙이기": "Duck",
    "구구단 교실": "Times Tables",
    "정답을 골라요": "Choose the answer",
    "열 문제를 풀어 보세요. 정답 하나에 10점이에요.": "Answer ten questions. Each correct answer earns 10 points.",
    "숫자 키 1 ~ 4   또는   정답 선택": "Press 1–4 or click your answer",
    "운동장 달리기": "Track Run",
    "뜀틀은 넘고 야구공은 피해요": "Clear the hurdles, dodge the balls",
    "위쪽 방향키나 스페이스를 톡 누르면 짧게, 길게 누르면 높이 뛰어요.\n높은 뜀틀과 세 개가 붙은 뜀틀은 길게 눌러 넘어요.\n아래쪽 방향키를 누르는 동안 몸을 숙여요. 화면의 화살표도 같아요.": "Tap Up or Space to hop. Hold for a higher jump.\nHold to clear tall hurdles or three in a row.\nHold Down to duck. The arrows on screen work too.",
    "점선이 보이는 반투명한 공은 가짜예요. 그대로 달리세요!\n고급부터는 뜀틀이 야구공을 앞지를 수도 있어요.": "Ignore ghost balls with dotted trails!\nOn Hard and above, hurdles can overtake baseballs.",
    "노을 버거": "Sunset Burger",
    "패티를 앞뒤로 구워요": "Cook both sides",
    "흰 막대가 초록 칸에 오면 눌러요. 다섯 주문에서 한 면마다 10점이에요.": "Press when the white bar hits green. Five orders, 10 points per side.",
    "스페이스   또는   화면의 조리 버튼": "Press Space or use the cooking button",
    "구구단": "Times tables",
    "사칙연산": "Mixed operations",
    "큰 수 사칙연산": "Large numbers",
    "세 자리 수와 두 자리 곱셈": "2–3 digit problems",
    "천천히 달리기": "Jog",
    "빠르게 달리기": "Run",
    "전력 질주": "Sprint",
    "숨 돌릴 틈 없는 장애물 코스": "Nonstop obstacles",
    "넓은 칸   ·   느린 속도": "Wide zone   ·   Slow",
    "보통 칸   ·   보통 속도": "Medium zone   ·   Steady",
    "좁은 칸   ·   빠른 속도": "Narrow zone   ·   Fast",
    "아주 좁은 칸   ·   최고 속도": "Tiny zone   ·   Max speed",
    "시간이 다 되면 즉시 종료되고 남은 횟수는 실패로 계산해요.": "Time out and the round ends. Unfinished turns count as misses.",
    "시작하기": "Start",
    "연산 교실": "Quick Math",
    "여기까지": "Finish",
    "정답!   +10": "Correct!   +10",
    "성공!   +10": "Nice!   +10",
    "아쉬워요!": "Missed!",
    "앞면": "Side 1",
    "뒷면": "Side 2",
    "뒤집기": "Flip",
    "완성하기": "Serve",
    "장애물 10개": "10 obstacles",
    "한 면마다 한 번 왕복": "One pass each way",
    "버거 알바": "Burger Shift",
    "수학 공부": "Math Practice",
    "장애물 달리기": "Obstacle Run",
    "초급": "Easy",
    "중급": "Normal",
    "고급": "Hard",
    "지옥": "Inferno",
    "난이도 선택": "Difficulty",
    "활동 다시 고르기": "Change Activity",
    "보상 보기": "Rewards",
    "도전하기": "Play",
    "등급별 보상": "Rewards by Grade",
    "제한 시간이 다 되면 즉시 종료돼요. 남은 횟수는 모두 실패로 계산해요.": "When time runs out, the round ends. Unfinished turns count as misses.",
    "공부 1점마다 급여가 1% 올라요. 위 금액은 보너스를 포함한 실제 급여예요.": "Each Study point adds 1% to your pay. Rewards include this bonus.",
    "체력은 최대 100점이에요. 25점에 도달하는 날부터 하루에 두 가지 활동을 할 수 있어요.": "Fitness caps at 100. Reach 25 to do two activities a day.",
    "공부는 최대 100점이에요. 1점마다 아르바이트 급여가 1% 올라요.": "Study caps at 100. Each point adds 1% to your pay.",
    "새로운 장소 발견": "New Destination",
    "지도에 추가됨": "Added to Map",
    "체력 25 달성! 오늘부터 활동을 하나 더 할 수 있어요.": "25 Fitness! You can now do two activities a day.",
    "오늘은 다른 활동을 하나 더 할 수 있어요.": "You can still do a different activity today.",
    "다른 활동 고르기": "Another Activity",

    # Home, visits and teams
    "함께하기": "Together",
    "배웅하기": "Say Bye",
    "말하기": "Speak",
    "옷 바꾸기": "Outfits",
    "음악 듣기": "Music",
    "입고 있어요": "Wearing",
    "이 옷으로": "Choose",
    "손잡기": "Hold hands",
    "포옹": "Hug",
    "뽀뽀": "Peck",
    "키스": "Kiss",
    "우리 손잡을까?": "Want to hold hands?",
    "잠깐 안아도 돼?": "Can I hug you?",
    "볼에 뽀뽀해도 돼?": "Can I give you a kiss on the cheek?",
    "키스해도 돼?": "Can I kiss you?",
    "잔잔한 피아노": "Soft Piano",
    "신나는 노래": "Upbeat Pop",
    "장난스러운 곡": "Playful Tune",
    "밤의 멜로디": "Night Melody",
    "여기, 이 부분 좋아. 조금만 더 듣자.": "This is my favorite part. Let's keep listening.",
    "이거 박자 맞추기 은근 어렵다. 같이 해 볼래?": "This beat's harder to follow than it sounds. Want to try?",
    "잠깐, 왜 네가 고개 끄덕이는 거랑 딱 맞아?": "Wait, how are you nodding exactly in time?",
    "이 노래 들으니까 창밖도 좀 다르게 보인다.": "Even the view out the window looks different with this song on.",
    "원피스": "Dress",
    "후드티": "Hoodie",
    "바람막이": "Windbreaker",
    "지금 입고 있는 게 그 옷이야.": "I'm already wearing it.",
    "어때? 이 색도 나한테 잘 어울려?": "What do you think? Does this color suit me too?",
    "둘이 나란히 앉아 음악을 들었다.": "We sat side by side and listened to music.",
    "휴대폰 열기": "Check Phone",
    "컴퓨터 게임 켜기": "Play on PC",
    "가방 살펴보기": "Check Bag",
    "자기 전에 뭘 할까?": "What should I do before bed?",
    "컴퓨터를 켜는 중": "Starting up",
    "오X워치": "OX Watch",
    "친구와 팀 플레이": "Team up with a friend",
    "컴퓨터 끄기": "Shut Down",
    "누구랑 같이 할까?": "Who should I team up with?",
    "접속 가능": "Online",
    "자는 중": "Asleep",
    "게임 실력": "Skill",
    "실력": "Skill",
    "총": "Total",
    "잠재력": "Potential",
    "함께 플레이할 친구가 없어요.": "No friends to play with yet.",
    "친구들이 모두 잠들었어요.": "All your friends are asleep.",
    "접속 가능한 친구 중 랜덤 매칭": "Random online teammate",
    "랜덤 매칭": "Quick Match",
    "지원": "Support",
    "돌격": "Assault",
    "야간 출동   /   서울": "Night Patrol   /   Seoul",
    "옥상에 나타난 장난꾸러기 로봇들": "Rooftop robots on the loose!",
    "로봇이 나타나면 클릭! 한 마리당 5점.": "Click robots as they appear for 5 points each.",
    "시간이 끝날 때 총점이 높은 팀이 이겨요.": "The highest team score wins when time runs out.",
    "내 파트너": "My Teammate",
    "파트너 역할": "Teammate Role",
    "다섯 번째마다 로봇을 붙잡아요": "Slows every fifth robot",
    "파트너의 득점 확률이 올라요": "Scores more often",
    "상대 팀 난이도": "Opponent Level",
    "한 마리씩": "One at a time",
    "두 마리까지": "Up to two",
    "세 마리까지": "Up to three",
    "경기 시작": "Start Match",
    "우리 팀": "Our Team",
    "상대 팀": "Rivals",
    "멈춤": "Pause",
    "내 점수": "My Score",
    "파트너 점수": "Teammate",
    "연속 성공": "Streak",
    "로봇 클릭   /   숫자 키 1 ~ 9": "Click robots   /   Keys 1–9",
    "민트색 로봇은 더 오래 머물러요": "Mint robots stay longer",
    "파트너가 적극적으로 득점해요": "Your teammate scores more",
    "경기 일시 정지": "Match Paused",
    "지금 마치면 남은 시간 동안 파트너와 상대 팀만 득점해요.": "If you stop now, your teammate and rivals keep scoring until time runs out.",
    "계속하기": "Resume",
    "승리": "Victory",
    "패배": "Defeat",
    "무승부": "Draw",
    "파트너가 잠들었어요. 경기 기록은 저장했어요.": "Your teammate fell asleep. Match saved.",
    "경기 마치기": "Finish Match",
    "같이 해 보자!": "Let's do this!",
    "민트색은 내가 잡아 둘게!": "I'll slow the mint ones!",
    "와, 손 진짜 빠르다!": "Whoa, you're fast!",
    "좋아! 한 마리 더!": "Nice! One more!",
    "앗! 빈칸이야!": "Oops! Empty tile!",
    "괜찮아, 다음 거!": "It's fine, next one!",
    "다음은 어디지?": "Where's the next one?",

    # AI settings, usage and errors
    "내 계정으로 대화하기": "Connect your account",
    "대화 모델": "Chat Model",
    "요금 보기": "Pricing",
    "Ctrl+V로 붙여넣고 등록하세요. 키는 이 PC의 Windows 자격 증명 관리자에 저장됩니다. 연결 해제 시 삭제돼요.": "Paste with Ctrl+V. Windows Credential Manager saves your key on this PC until you disconnect.",
    "가리기": "Hide",
    "키 보기": "Show Key",
    "다시 붙여넣기": "Paste Again",
    "키 발급": "Get Key",
    "키 붙여넣기": "Paste Key",
    "키 등록": "Use Key",
    "답장 테스트": "Test Reply",
    "연결 해제": "Disconnect",
    "이 PC에 키 저장됨": "Key saved on this PC",
    "개인 키 등록됨": "Key registered",
    "키 미등록": "No key",
    "사용량": "Usage",
    "잔액·결제": "Billing",
    "한도": "Limits",
    "1달러 기준 1,330원   ·   세금 제외 추정액": "USD 1 = KRW 1,330   ·   Estimate before tax",
    "키 등록 시 외출 이야기와 대화, 새 친구 생성에 이름·대사·요약이 전송되며 API 요금이 발생합니다.": "AI scenes, chats and new characters send names, dialogue and summaries to OpenAI. API charges apply.",
    "클립보드를 읽지 못했어요. 키를 글자로 복사한 뒤 다시 눌러 주세요.": "Can't read the clipboard. Copy your key as text and try again.",
    "키를 붙여넣었어요. 클립보드는 직접 비워 주세요.": "Key pasted. Clear your clipboard manually.",
    "개인 API 키가 등록되지 않았어요.": "No personal API key is registered.",
    "sk-로 시작하는 개인 API 키 전체를 복사해 주세요.": "Copy your entire personal API key, starting with sk-.",
    "복사된 글자가 없어요. 먼저 키를 복사한 뒤 다시 눌러 주세요.": "Nothing to paste. Copy your key first.",
    "붙여넣었어요. 키를 확인한 뒤 등록 버튼을 누르세요.": "Key pasted. Check the key, then select Use Key.",
    "여기에 개인 API 키 붙여넣기    Ctrl + V": "Paste your API key here    Ctrl + V",
    "Windows에 저장한 키를 불러왔어요.": "Loaded your saved key from Windows.",
    "Windows의 키 저장소를 열지 못했어요. 이 실행에서 직접 등록할 수 있어요.": "Can't access saved keys in Windows. Paste a key for this session.",
    "Windows에 키를 저장했어요. 다음 실행부터 자동으로 불러옵니다.": "Key saved in Windows. It will load automatically next time.",
    "이번 실행에만 등록했어요. 기존 Windows 저장 키는 변경하지 못했어요.": "Using this key for this session. Couldn't update your saved Windows key.",
    "연결을 해제했어요.": "Disconnected.",
    "연결을 해제하고 Windows에 저장된 게임용 키도 삭제했어요.": "Disconnected and removed the game's key from Windows.",
    "현재 연결을 해제했지만 Windows에서 삭제하지 못했어요. 다시 시도해 주세요.": "Disconnected. Couldn't remove your key from Windows. Please try again.",
    "유효한 개인 API 키를 붙여넣어 주세요.": "Paste a valid personal API key.",
    "키를 등록했어요. 답장 테스트로 확인할 수 있어요.": "Key registered. Choose Test Reply to check the connection.",
    "API 잔액이나 결제 한도를 확인해 주세요.": "Check your API balance and spending limit.",
    "응답을 받는 도중 연결이 끊겼어요.": "Connection lost during a reply.",
    "응답을 끝까지 받지 못했어요.": "The reply was incomplete.",
    "요청 형식 오류(400). 모델 설정을 확인해 주세요.": "Invalid request (400). Check your model settings.",
    "인증 실패(401). 키를 다시 등록해 주세요.": "Authentication failed (401). Enter your key again.",
    "사용 권한이 없어요(403). 프로젝트 권한을 확인해 주세요.": "Access denied (403). Check your project permissions.",
    "AI 연결에서 키를 등록해 주세요.": "Register a key in AI Settings.",
    "답장이 비어 있어요. 모델을 바꾸거나 다시 시도하세요.": "Empty reply. Try again or change models.",
    "선택한 모델로 짧은 답장을 요청하고 있어요…": "Requesting a test reply…",
    "서버에 연결할 수 없어요. 인터넷 연결을 확인해 주세요.": "Can't reach the server. Check your internet connection.",
    "이야기를 받던 중 연결이 끊겼어요.": "Connection lost while loading the story.",
    "이전 연결이 끝났어요.": "The previous connection ended.",
    "네트워크 연결을 확인한 뒤 다시 보내 주세요.": "Check your internet connection and send again.",
    "Windows 자격 증명 관리자에 접근할 수 없어요.": "Can't access Windows Credential Manager.",
    "저장할 수 없는 API 키 형식이에요.": "This API key format can't be saved.",
    "API 키 저장은 Windows에서만 지원합니다.": "Saving API keys is only supported on Windows.",
    "API 잔액이 없어요(429). 크레딧 잔액을 확인하세요.": "Out of API credits (429). Check your balance.",
    "조직의 결제 한도에 도달했어요(429). 관리자에게 문의하세요.": "Organization spending limit reached (429). Contact your administrator.",
    "프로젝트 결제 한도에 도달했어요(429). 설정을 확인하세요.": "Project spending limit reached (429). Check project settings.",
    "API 키의 결제 한도에 도달했어요(429). 키 설정을 확인하세요.": "API key spending limit reached (429). Check key settings.",
    "조직의 사용 한도에 도달했어요(429). 관리자에게 문의하세요.": "Organization usage limit reached (429). Contact your administrator.",
    "API 할당량이 부족해요(429). 잔액과 사용 한도를 확인하세요.": "Insufficient API quota (429). Check your balance and usage limits.",
    "API 결제 한도에 도달했어요(429). 결제 설정을 확인하세요.": "API spending limit reached (429). Check your billing settings.",
    "API 요청이 제한됐어요(429). 사용량과 잔액을 확인하세요.": "API request limited (429). Check usage and balance.",
    "이번 실행에서 아직 사용량이 보고된 응답이 없어요.": "No replies have reported usage this session.",
    "첫 만남 대사에 알 수 없는 화자가 있어요.": "Unknown speaker in the introduction.",
    "교실 대사 형식을 확인해 주세요.": "Check the classroom dialogue format.",
    "답변이 너무 길어요. 대화 부분만 복사해 주세요.": "Reply too long. Copy only the dialogue.",
    "친구: 로 시작하는 새 대사를 찾지 못했어요. 답변 전체를 복사해 주세요.": "No new lines from your friend. Copy the full reply.",
    "인물 설정을 읽지 못했어요. 다시 시도하거나 기본 설정으로 만날 수 있어요.": "Couldn't load the profile. Try again or meet the default character.",
    "답장 형식이 잘못됐어요. 다시 보내 주세요.": "Invalid reply format. Try sending again.",
    "빈 답장이 왔어요. 다시 보내 주세요.": "Empty reply. Try sending again.",
    "답장을 읽을 수 없어요.": "Couldn't read the reply.",
    "사용할 수 있는 이름을 모두 사용했어요.": "No more names available.",

    # System prompts and scripted interactions
    "계속할까요?": "Continue?",
    "저장 파일을 삭제할까요?": "Delete this save?",
    "기존 저장 파일에 덮어쓸까요?": "Overwrite this save?",
    "불러오면 저장하지 않은 진행 상황이 사라져요.\n불러올까요?": "Any unsaved progress will be lost.\nLoad this save?",
    "게임을 종료할까요?": "Quit the game?",
    "처음 화면으로 돌아갈까요?\n저장하지 않은 진행 상황이 사라져요.": "Return to the main menu?\nAny unsaved progress will be lost.",
    "마지막으로 저장한 곳부터 계속할까요?": "Continue from your last save?",
    "좋아해. 우리 오늘부터 사귈래?": "I like you. Want to go out with me?",
    "기다렸어? 너한테 오는 길은 이제 지도 없이도 찾을 수 있을 것 같아.": "Been waiting long? I think I can find my way to you without a map now.",
    "휴대폰 화면에서 보던 약속이 나란히 걷는 두 사람의 시간이 됐다. 돌아갈 길이 오늘만큼은 조금 더 길었으면 했다.": "A plan on my phone had turned into the two of us walking side by side. For once, I wished the walk home were longer.",
    "방학 마지막 밤이네. 아직 안 자?": "Last night of summer break. You still up?",
    "알겠어. 아침에 따로 안 기다릴게.": "Okay, I won't wait for you in the morning.",
    "알겠어. 그럼 다음에 보자!": "Okay. See you next time!",
    "집은 아직 좀 어색해. 밖에서 만나는 건 어때?": "I'm not ready for a visit yet. How about we meet somewhere else?",
    "먼저 잡은 약속 있잖아. 그건 어떻게 할 거야?": "We already made plans. What about those?",
    "좋아, 문제집 챙겨서 지금 갈게!": "Sure, I'll grab my workbook and head over!",
    "좋아! 지금 갈게. 도착하면 벨 누를게.": "Sure! I'm on my way. I'll ring the bell when I get there.",
    "좋아, 내일 학교에서 보자!": "Sure, see you at school tomorrow!",
    "응, 그럼 다음에 학교 가는 날 보자!": "Okay, see you next time we have school!",
    "내일 개학이잖아. 일찍 일어나야겠다!": "We're back at school tomorrow. Better get up early!",
    "좋아. 그럼 공부할 거 챙겨 갈게!": "Sounds good. I'll bring my books!",
    "좋아. 이따 만나면 그렇게 하자!": "Okay, let's do that when we meet up!",
    "이미 잡아 둔 약속 있지 않아? 그거 먼저 확인해 봐.": "Didn't we already make plans? Check those first.",
    "내일 좋아! 어디서 만날까?": "Tomorrow works! Where should we meet?",
    "나 지금 시간 돼. 어디서 만날까?": "I'm free now. Where should we meet?",
    "지금 우리 집에 놀러 올래?": "Want to come over now?",
    "나 혼자 먹기엔 너무 많아서 사 왔어. 하나씩 나눠 먹자.": "I brought enough to share. One for you, one for me.",
    "거실에 앉아 과자를 먹으면서 학교 축제 얘기를 했다.": "We sat in the living room, snacking and talking about the school festival.",
    "내일은 개학이잖아. 학교에서 보자!": "School starts tomorrow. See you there!",
    "거긴 다음에 가자. 가까운 데서 만나는 게 어때?": "Let's save that for later. How about somewhere closer?",
    "함께 플레이하면 실력이 올라요": "Team up to improve",
}


# Templates are matched against a whole caption or a segment of a compound
# label. In particular, never replace common one-syllable words inside prose.
_HANGUL = re.compile(r"[가-힣]")
_CLOCK = re.compile(r"(오전|오후) (\d{1,2})시(?: 반| (\d{1,2})분)?")
_MONTH = re.compile(r"2026년 (1[0-2]|[1-9])월")
_SPLIT = re.compile(r"(\n+| +· +| +/ +)")
_RANK = re.compile(r"([0-5])점 +(.+)")
_MONEY = re.compile(r"(최고 소지금 |소지금 |총 |급여 )?(\+?)([\d,]+)원")
_TEN_THOUSAND = re.compile(r"(\d+)만 원")
_TIME = re.compile(r"(\d+(?:\.\d+)?)초")
_DURING = re.compile(r"(문제당|한 면마다) (\d+(?:\.\d+)?)초")
_SCORE = re.compile(r"(나|우리 팀|상대 팀|시간 종료|.+?) +(\d+)점")
_VISITS = re.compile(r"(원피스|후드티|바람막이) 차림으로 돌아왔다\.")
_CALLS = re.compile(r"이번 실행 ([\d,]+)회 +· +입력 ([\d,]+) 토큰 +· +출력 ([\d,]+) 토큰 +· +약 ([\d,.]+)원")
_RATE = re.compile(r"100만 토큰당 입력 (\$[\d.]+) +· +출력 (\$[\d.]+)")
_LIMIT = re.compile(r"일시적인 요청 제한이에요\(429\)\. (?:(\d+)초 후|잠시 후) 다시 시도하세요\.")
_BLOCK = re.compile(r"(.+) 차단")
_RELATION = re.compile(r"(.+?) +(\d+)세")
_MEET = re.compile(r"(데이트|약속) +· +(.+) (휴일|방과 후)")
_PLAN = re.compile(r"(?:(그럼)|좋아! (오늘|내일)) (.+?)에 (.+?)에서 (같이 공부하자|보자)!")
_BRIEF = re.compile(r"(?:오X워치 +· +)?(\d+) 대 (\d+) +(승리|무승부|패배)")
_BONUS = re.compile(r"(공부|체력|실력|잠재력|호감도|총) (\+?\d+)")
_PRICE = re.compile(r"([\d,]+)(?:가지 상품)")
_PAIR = re.compile(r"(\d+)(?:판|전) +(\d+)승")
_SHOP = re.compile(r"(.+) (한 개를 가방에 담았어요\.|선물을 보냈어!|선물을 건넸다\.)")
_GAME = re.compile(r"(초급|중급|고급|지옥) +(\d+)초")
_SEAT = re.compile(r"([123])학년 (\d+)반")
_RANGES = re.compile(r"(\d+)(?:~(\d+))?(점|회)")
_ORDER = re.compile(r"주문 (\d+)")
_GRADE = re.compile(r"([SABCF]) 등급")
_MASK = re.compile(r"(sk- +•+ +[\w-]{4}) +\((\d+)자\)")
_FORMATS = tuple((re.compile(pattern), output) for pattern, output in (
    # Numbers and compact captions inside cards.
    (r"(\d+)단계", "Tier {}"),
    (r"보유 (\d+)개", "Owned ×{}"),
    (r"보관 중인 수량 +(\d+)개", "In bag ×{}"),
    (r"(\d+)개", "×{}"),
    (r"(\d+)명", "{}"),
    (r"(\d+)곳", "{} places"),
    (r"(\d+)회 방문", "Visits  {}"),
    (r"남은 도전 (\d+)회", "Attempts left  {}"),
    (r"남은 장애물 +(\d+)개", "Obstacles left  {}"),
    (r"정답은 (-?\d+)", "Answer  {}"),
    (r"총 (\d+)판", "Matches  {}"),
    (r"(\d+)번 발판", "Platform {}"),
    (r"잡은 로봇 +(\d+)", "Hits  {}"),
    (r"최고 연속 성공 +(\d+)회", "Best streak  {}"),
    (r"파트너 실력 +(\d+)", "Team skill  {}"),
    (r"성공 (\d+(?:~\d+)?)회", "Hits  {}"),
    (r"실패 (\d+)회", "Misses  {}"),
    (r"급여 \+(\d+)%", "Pay +{}%"),
    (r"아르바이트 급여 \+(\d+)%", "Job pay +{}%"),
    (r"공부 보너스 \+(\d+)% 포함", "Includes +{}% Study bonus"),
    (r"저장 칸 (.+)", "Save slot {}"),
    (r"불러오기 칸 (.+)", "Load slot {}"),
    (r"(.+) 페이지", "Page {}"),
    (r"함께한 연인 +(.+)", "By my side   {}"),
    (r"(.+) 사용 불가\(404\). AI 연결에서 모델을 변경해 주세요\.", "{} unavailable (404). Choose another model in AI Settings."),
    (r"(.+) 선택됨\. 전송하면 선택한 모델로 요청합니다\.", "{} selected for your next request."),
    (r"(.+) 응답을 받았어요\.", "Received a reply from {}."),
    (r"(.+) 답장 생성 확인 완료\.", "{} generated a test reply."),
    (r"OpenAI 응답 오류 \((.+)\)\. 잠시 후 다시 시도하세요\.", "OpenAI error ({}). Try again later."),
))


def _clock(match):
    minute = "30" if match[0].endswith(" 반") else str(match[3] or 0).zfill(2)
    return match[2] + ":" + minute + (" PM" if match[1] == "오후" else " AM")


def _money(match):
    label, sign, value = match.groups()
    prefix = {None: "", "급여 ": "Pay ", "소지금 ": "", "최고 소지금 ": "Peak ", "총 ": "Total "}
    return prefix[label] + sign + value + " won"


def _part(line):
    if line in _TEXT:
        return _TEXT[line]
    if not _HANGUL.search(line):
        return line
    if line == "방문 가능":
        return "Open"
    if line.startswith("버전 "):
        return "Version " + line[3:]
    if line.startswith("제작 도구 "):
        return "Made with " + line[5:].lstrip()
    if line.endswith("부터 도전할 수 있어요."):
        return "Unlocks at " + _part(line.removesuffix("부터 도전할 수 있어요.")) + "."
    if line.endswith(" 이상") and line.startswith(("공부 ", "체력 ")):
        return _part(line[:-3]) + "+"
    if line.endswith(" 난이도 해금"):
        return _part(line.removesuffix(" 난이도 해금")) + " unlocked"
    if line.endswith(" 약속"):
        return line[:-3] + "  ·  Plans"
    if m := _RELATION.fullmatch(line):
        return m[1] + "   " + m[2]
    if m := _RANK.fullmatch(line):
        if m[2] in _TEXT:
            return m[1] + "/5   " + _TEXT[m[2]]
    if m := _BONUS.fullmatch(line):
        return _TEXT[m[1]] + " " + m[2]
    if m := _MONEY.fullmatch(line):
        return _money(m)
    if m := _TEN_THOUSAND.fullmatch(line):
        return f"{int(m[1])*10000:,} won"
    if m := _RANGES.fullmatch(line):
        value = m[1] + ("–" + m[2] if m[2] else "")
        return value + " pts" if m[3] == "점" else "×" + value
    if m := _TIME.fullmatch(line):
        return m[1] + "s"
    if m := _DURING.fullmatch(line):
        return m[2] + ("s per question" if m[1] == "문제당" else "s per side")
    if m := _ORDER.fullmatch(line):
        return "Order " + m[1]
    if m := _GRADE.fullmatch(line):
        return "Grade " + m[1]
    if m := _GAME.fullmatch(line):
        return _TEXT[m[1]] + "   " + m[2] + "s"
    if m := _PAIR.fullmatch(line):
        return f"{m[1]} played   {m[2]} won"
    if m := _SCORE.fullmatch(line):
        label = {"나": "Me", "시간 종료": "Time up"}.get(m[1], _TEXT.get(m[1], m[1]))
        return f"{label}   {m[2]} pts"
    if m := _MASK.fullmatch(line):
        return f"{m[1]}   ({m[2]} chars)"
    if m := _SEAT.fullmatch(line):
        return f"Class {m[1]}-{m[2]}"
    if m := _BLOCK.fullmatch(line):
        return "Block " + m[1]
    if m := _VISITS.fullmatch(line):
        return "She came back in a " + _TEXT[m[1]].lower() + "."
    if m := _SHOP.fullmatch(line):
        return {"한 개를 가방에 담았어요.": "Added to bag   ", "선물을 보냈어!": "Sent you a gift!   ",
                "선물을 건넸다.": "I gave her a gift.   "}[m[2]] + m[1]
    if m := _PRICE.fullmatch(line):
        return m[1] + " items"
    if m := _MONTH.fullmatch(line):
        return month_name[int(m[1])] + " 2026"
    for pattern, output in _FORMATS:
        if m := pattern.fullmatch(line):
            return output.format(*m.groups()).replace("~", "–")
    return line


def translate(text: str) -> str:
    """Recognize complete labels first, then the pieces of a multi-part UI row."""
    if not isinstance(text, str) or not text:
        return text
    direct = _TEXT.get(text)
    if direct is not None:
        return direct
    if not _HANGUL.search(text):
        return text
    if m := _CALLS.fullmatch(text):
        return (f"Session   ·   Requests {m[1]}   ·   {m[2]} in / {m[3]} out tokens"
                f"   ·   Est. {m[4]} won")
    if m := _RATE.fullmatch(text):
        return f"Per million tokens   ·   Input {m[1]}   ·   Output {m[2]}"
    if m := _LIMIT.fullmatch(text):
        wait = f"in {m[1]}s" if m[1] else "shortly"
        return f"Temporary rate limit (429). Try again {wait}."
    if m := _MEET.fullmatch(text):
        return f"{_TEXT[m[1]]} · {m[2]} · {_TEXT[m[3]]}"
    if m := _BRIEF.fullmatch(text):
        return f"OX Watch  ·  {m[1]} vs {m[2]}  {_TEXT[m[3]]}"
    if m := _PLAN.fullmatch(text):
        opener = "Then " if m[1] else "Sure! "
        action = "let's study" if m[5] == "같이 공부하자" else "see you"
        when = {None: "", "오늘": " today", "내일": " tomorrow"}[m[2]]
        if not m[1]:
            action = action.capitalize()
        where = "your place" if m[4] == "네 집" else _part(m[4])
        return f"{opener}{action} at {where}{when} at {_CLOCK.sub(_clock, m[3])}!"
    text = _CLOCK.sub(_clock, text)
    # Some accessibility and in-game titles carry rich text markup.
    return "".join(_part(item) if index % 2 == 0 else item
                   for index, item in enumerate(_SPLIT.split(text)))
