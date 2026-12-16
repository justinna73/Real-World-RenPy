# Real World

**A Korean and English life simulator built in Ren’Py and Python, with optional AI dialogue.**

You just moved from Jecheon to Seoul. You have a room of your own, a new desk partner at Haneul High, and one semester to figure out how to live here. What you say after class can change who’s waiting for you the next morning.

![Jiwoo at the school gate in the English version of Real World](docs/meet.png)

## One message can change tomorrow

Send “Meet me at Seoul Forest Station tomorrow at 4 pm?” in **RINE**, the in-game messenger. The game checks the date and destination, records the plan and marks it on the city map. An invitation to study can lead to a study scene. A conversation about meeting at school can carry over into the next school morning.

| Explore Seoul | Keep in touch |
| --- | --- |
| ![Map of Seoul with illustrated locations and meeting icons](docs/map.png) | ![An English RINE conversation with a confirmed appointment](docs/chat.png) |

Screenshots come from the playable project. The chat example uses a simulated AI reply and the actual scheduling logic.

- **164 days** from the first day of school through summer break. School days, weekends and vacation have different routines.
- **A changing cast** of friends with their own voices, interests and memories. Expressions, outfits and reactions follow the scene.
- **Four minigames** including timed math practice, an obstacle run, a burger shift and a team arcade game.
- **English and 한국어** on the title screen and in Settings. Both languages use the same save slots.

## Play locally

1. Download the [Ren’Py SDK](https://www.renpy.org/) and clone this repository or extract its ZIP into your Ren’Py projects folder. The folder containing `game/` is the project root.
2. Open the launcher, select **Real-World-RenPy** and choose **Launch Project**. Tested with Ren’Py 8.6.2 on Windows.
3. Choose **English** or **한국어**, then start a new game. The public edition defaults to English. An entire semester is playable offline.

| Control | Action |
| --- | --- |
| Click, Enter or Space | Advance dialogue |
| F2 | Open the bag, phone, student ID and gifts |
| F3 or scroll up | Read conversation history |
| F5 / F9 | Quick save / quick load |
| H | Hide the dialogue box |

Switching languages changes menus and new scenes. Saved chat history and some scenes already in progress keep their original wording.

## Optional AI dialogue

Open **Settings → AI Settings**, select a model available to your account, paste your own OpenAI API key, choose **Use Key** and then **Test Reply**. Requests can incur API charges. Game prompts may include names, character profiles, previous conversations, choices and story summaries. Avoid putting personal information into the game.

On Windows, **Use Key** saves the key in Windows Credential Manager. **Disconnect** removes that entry. This edition has its own credential and save names. No API key is included. The included tests simulate model responses.

## How it works

The game owns the calendar, inventory, relationship state, locations and branching choices. The AI writes dialogue around that state. A parser separates the words the player sees from speaker labels, expressions, memory notes and other scene instructions.

| Area | Implementation |
| --- | --- |
| Daily loop | [Ren’Py scene flow](game/script.rpy), [school events](game/python-packages/rw_classroom.py) and [calendar](game/python-packages/rw_days.py) |
| Conversation | [Character context](game/python-packages/rw_agents.py), [API client](game/python-packages/rw.py) and [streaming response reader](game/python-packages/rw_stream.py) |
| English support | [Language preference](game/language.rpy), [English dialogue rules](game/python-packages/rw_en_ai.py), [offline stories](game/python-packages/rw_en_story.py) and [interface text](game/python-packages/rw_en_ui.py) |
| RINE | [Phone apps](game/phone_apps.rpy), [appointments](game/python-packages/rw_plans.py) and [relationship reactions](game/python-packages/rw_tension.py) |
| Character rendering | [SVG layer generator](tools/make_public_cast.py) and [Ren’Py compositor](game/public_cast.rpy) |

The English mode reuses the same game identifiers as Korean, so changing language keeps the same people, locations and commitments. New AI requests specify English prose while the engine retains its internal scene tags.

## Offline checks

Run these commands from the project root with Python 3.12.

```sh
python -B tools/check_english.py
python -B tools/check_en_ui.py
python -B tools/check_en_story.py
python -B tools/check_en_ai.py
python -B tools/check_stream.py
```

## Art, audio and attribution

This edition includes a purpose-built SVG cast, backgrounds made with OpenAI image tools and pixel-art minigames. The soundtrack and effects include CC0 recordings and original synthesized cues. See [audio credits](game/audio/CREDITS.txt), the [Nanum Gothic font license](game/fonts/OFL.txt) and [Seoul map credits](game/gui/rw/Seoul-credits.txt) for sources and terms.

## 한국어로 플레이

시작 화면이나 **환경 설정**에서 **한국어**를 선택하세요. API 키 없이도 첫 등교부터 여름방학 마지막 날까지 플레이할 수 있습니다. AI 대화를 사용하려면 **환경 설정 → AI 연결 설정**에서 개인 키를 등록하세요. API 사용료가 발생할 수 있습니다.
