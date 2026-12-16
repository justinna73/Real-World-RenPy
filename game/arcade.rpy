default rw_arcade_complete = False
default rw_arcade_timed_out = False
default persistent.rw_arcade_seen = ()

init python:
    import rw_arcade as arcade

    class ArcadePixels(renpy.Displayable):
        def __init__(self, kind, game=None, tick=0):
            super(ArcadePixels,self).__init__()
            self.kind, self.game, self.tick = kind,game,tick

        def render(self,width,height,st,at):
            frame = renpy.Render(320,180)
            surface = frame.canvas()
            colors = {}
            def rect(rgb,x,y,w,h):
                if rgb not in colors:
                    colors[rgb] = tuple(bytes.fromhex(rgb)) + (255,)
                surface.rect(colors[rgb],(x,y,w,h))
            if self.game is None:
                arcade.paint(rect,self.kind)
            else:
                arcade.moving(rect,self.game)
            return frame

    def arc_paused():
        return any(renpy.get_screen(name) for name in ("rw_bag","rw_student","rw_book","rw_phone_view"))

    class ArcRunnerInput(renpy.Displayable):
        # Both keyboard jump keys and the onscreen control may be held together.
        # Only the last release ends that action.
        keys=(("K_UP","jump"),("K_SPACE","jump"),("K_DOWN","duck"))
        buttons=(("jump","↑","점프",994),("duck","↓","숙이기",1416))

        def __init__(self,game):
            super(ArcRunnerInput,self).__init__()
            self.game=game
            self.held={}

        def render(self,width,height,st,at):
            return renpy.Render(width,height)

        def press(self,source,action):
            if source in self.held:
                return
            first=action not in self.held.values()
            self.held[source]=action
            if first:
                self.game.choose(action)

        def release(self,source):
            action=self.held.pop(source,None)
            if action and action not in self.held.values():
                self.game.choose(action+"_up")

        def tap(self,action):
            # Keyboard focus activation of a button has no matching mouse-up.
            self.press("focus",action)
            self.release("focus")

        def per_interact(self):
            # A modal screen can consume all key-up events and stop our timer.
            if arc_paused() or (not renpy.is_in_test() and not renpy.display.interface.keyboard_focused):
                for source in tuple(self.held):
                    self.release(source)
                self.game.tick(paused=True)

        def event(self,ev,x,y,st):
            for source,action in self.keys:
                if renpy.map_event(ev,source):
                    self.press(source,action)
                    raise renpy.IgnoreEvent()
                if renpy.map_event(ev,"keyup_anymod_"+source):
                    self.release(source)
                    raise renpy.IgnoreEvent()
                if renpy.map_event(ev,"repeat_"+source):
                    raise renpy.IgnoreEvent()
            if renpy.map_event(ev,"mousedown_1") and 872<=y<998:
                for action,symbol,label_text,left_edge in self.buttons:
                    if left_edge<=x<left_edge+364:
                        self.press("pointer",action)
                        raise renpy.IgnoreEvent()
            if renpy.map_event(ev,"anymod_mouseup_1") and "pointer" in self.held:
                self.release("pointer")
                raise renpy.IgnoreEvent()

    def arc_tick(game):
        if arc_paused():
            return game.tick(paused=True)
        n = len(game.results)
        value = game.tick()
        if len(game.results) > n:
            rw_effect("발견" if game.results[-1] else "당황")
        return value

    def arc_choose(game,action):
        if game.wait or arc_paused():
            return
        n=len(game.results)
        game.choose(action)
        if len(game.results)>n:
            rw_effect("발견" if game.results[-1] else "당황")

define arc_info = {
    "study": ("구구단 교실", "정답을 골라요", "열 문제를 풀어 보세요. 정답 하나에 10점이에요.", "숫자 키 1 ~ 4   또는   정답 선택"),
    "fitness": ("운동장 달리기", "뜀틀은 넘고 야구공은 피해요",
                "위쪽 방향키나 스페이스를 톡 누르면 짧게, 길게 누르면 높이 뛰어요.\n높은 뜀틀과 세 개가 붙은 뜀틀은 길게 눌러 넘어요.\n아래쪽 방향키를 누르는 동안 몸을 숙여요. 화면의 화살표도 같아요.",
                "점선이 보이는 반투명한 공은 가짜예요. 그대로 달리세요!\n고급부터는 뜀틀이 야구공을 앞지를 수도 있어요."),
    "job": ("노을 버거", "패티를 앞뒤로 구워요", "흰 막대가 초록 칸에 오면 눌러요. 다섯 주문에서 한 면마다 10점이에요.", "스페이스   또는   화면의 조리 버튼"),
}

define arc_hints = {
    "study": ("구구단", "사칙연산", "큰 수 사칙연산", "세 자리 수와 두 자리 곱셈"),
    "fitness": ("천천히 달리기", "빠르게 달리기", "전력 질주", "숨 돌릴 틈 없는 장애물 코스"),
    "job": ("넓은 칸   ·   느린 속도", "보통 칸   ·   보통 속도", "좁은 칸   ·   빠른 속도", "아주 좁은 칸   ·   최고 속도"),
}

style arc_label is default:
    font rw_bold
    size 32
    color "#fff3d5"
    line_spacing 0

style arc_key is button:
    xysize (364,126)
    background Solid("#ffebc3")
    hover_background Solid("#78f1bb")
    insensitive_background Solid("#928ca3")
    padding (0,0)

style arc_key_text is arc_label:
    color "#262141"
    size 39
    align (.5,.5)

screen rw_arcade_ready(kind,level=1):
    modal True
    default board = ArcadePixels(kind)
    add board zoom 6.0 nearest True
    add Solid("#171127b5")
    frame:
        align (.5,.5)
        background Solid("#fac865")
        padding (7,7)
        frame:
            background Solid("#24213f")
            padding (84,64)
            vbox:
                xsize 1240
                spacing 30
                text ("%s    /    %s"%(rw_level_names[level-1],arc_hints[kind][level-1])) style "arc_label" color "#ffc647" xalign .5
                text arc_info[kind][1] style "arc_label" size 60 xalign .5
                text arc_info[kind][2] style "arc_label" xalign .5 text_align .5 line_spacing (10 if kind=="fitness" else 0)
                if arcade.TIME_LIMITS[kind][level-1]:
                    text (arcade.clock_hint(kind,level)+"   ·   시간이 다 되면 즉시 종료되고 남은 횟수는 실패로 계산해요.") style "arc_label" xalign .5 size 28 color "#ffc647"
                text arc_info[kind][3] style "arc_label" xalign .5 color "#6ee8b4" size 30 text_align .5 line_spacing (10 if kind=="fitness" else 0)
                null height 20
                textbutton "시작하기" style "arc_key" id "arc_start" xalign .5 action Return(True)
    key "K_RETURN" action Return(True)

screen rw_arcade_run(game):
    use rw_arcade_round(game)

screen rw_arcade_round(game):
    modal True
    default board = ArcadePixels(game.kind)
    default controls = ArcRunnerInput(game) if game.kind=="fitness" else None
    $ turn,points = game.stats()
    add board zoom 6.0 nearest True
    add ArcadePixels(game.kind,game,(game.t,game.wait,len(game.results))) zoom 6.0 nearest True
    text ("연산 교실" if game.kind=="study" and game.level>1 else arc_info[game.kind][0]) style "arc_label" pos (96,42) size 49
    text rw_level_names[game.level-1] style "arc_label" pos (456,53) size 32 color ("#ff8992" if game.level==4 else "#ffc647")
    for n in range(10):
        $ tile = ("#6ee8b4" if game.results[n] else "#ee506f") if n<len(game.results) else ("#ffc647" if n==len(game.results) else "#524d71")
        add Solid(tile) xpos (623+n*52) ypos (36 if game.limit else 58) xysize (40,28)
    text ("%02d  /  10"%turn) style "arc_label" xpos 1200 ypos (29 if game.limit else 51) size 34
    if game.limit:
        $ remain=game.remaining/game.limit
        $ clock_color="#6ee8b4" if remain>.35 else ("#ffc647" if remain>.15 else "#ff8992")
        add Solid("#524d71") pos (623,94) xysize (508,16)
        add Solid(clock_color) pos (623,94) xysize (max(1,int(remain*508)),16)
        text ("%.1f초"%(arcade.math.ceil(game.remaining*10)/10)) style "arc_label" pos (1200,83) color clock_color size 30
    text ("%d점"%points) style "arc_label" color "#ffc647" xcenter 1480 ypos 45 size 44
    textbutton "여기까지" style "arc_key" id "arc_stop" pos (1595,33) xysize (200,78) text_size 28 action Return(points) sensitive (len(game.results)<10)
    timer .025 repeat True modal True action Function(arc_tick,game)
    if game.kind == "study":
        $ a,b,options,ok = game.questions[turn-1]
        $ op=game.operations[turn-1]
        text ("%d %s %d  =  ?"%(a,op,b)) style "arc_label" xcenter 714 ycenter 466 size (135 if game.level==1 else 106)
        if game.wait:
            text ("정답!   +10" if game.results[-1] else "정답은 %d"%options[ok]) style "arc_label" color "#ffe08a" xcenter 714 ycenter 610 size 34
        for n in range(4):
            $ bx=151+n*412
            $ answer=Function(arc_choose,game,n)
            add Solid("#8e5975") pos (bx,885) xysize (382,128)
            textbutton str(options[n]) id ("arc_%d"%(n+1)) style "arc_key" text_size 60 pos (bx,873) xysize (382,128) action answer
            text str(n+1) style "arc_label" pos (bx+18,886) color "#a4455c" size 25
            key ("K_%d"%(n+1)) action answer
    else:
        if game.wait:
            text ("성공!   +10" if game.results[-1] else "아쉬워요!") style "arc_label" size 50 xpos 103 ycenter 935 color ("#6ee8b4" if game.results[-1] else "#ff889a")
        elif game.kind=="job":
            text ("주문 %d   /   %s"%((turn+1)//2,"앞면" if turn%2 else "뒷면")) style "arc_label" size 47 xpos 103 ycenter 935
        else:
            text ("남은 장애물   %d개"%(10-len(game.results))) style "arc_label" size 47 xpos 103 ycenter 935
        if game.kind=="job":
            $ flip=Function(arc_choose,game,"flip")
            textbutton ("뒤집기" if turn%2 else "완성하기") style "arc_key" id "arc_flip" pos (1190,872) xsize 546 action flip
            key "K_SPACE" action flip
        else:
            for motion,symbol,caption,xx in controls.buttons:
                textbutton symbol:
                    style "arc_key"
                    id ("arc_"+motion)
                    alt caption
                    text_size 64
                    pos (xx,872)
                    background Solid("#ffc647" if motion in controls.held.values() else "#ffebc3")
                    hover_background Solid("#ffc647" if motion in controls.held.values() else "#78f1bb")
                    action Function(controls.tap,motion)
            # Full-screen event layer catches releases even after dragging off a button.
            add controls

label rw_arcade(kind,level=1):
    $ rw_arcade_complete=False
    $ rw_arcade_timed_out=False
    $ rw_music("일상" if kind=="study" else "활기")
    if kind not in persistent.rw_arcade_seen:
        call screen rw_arcade_ready(kind,level)
        $ persistent.rw_arcade_seen += (kind,)
        $ renpy.save_persistent()
    $ rw_match=arcade.Round(kind,renpy.random,level)
    if kind=="fitness":
        call screen rw_arcade_run(rw_match)
    else:
        call screen rw_arcade_round(rw_match)
    $ rw_arcade_timed_out=rw_match.timed_out
    $ rw_arcade_complete=(len(rw_match.results)==10 or rw_arcade_timed_out)
    $ rw_match=None
    return _return
