# Called from the computer after choosing a RINE contact.
default ox_player_points = 0
default ox_partner_points = 0
default ox_team_points = 0
default ox_enemy_points = 0
default ox_growth = 0
default ox_role = ""
default ox_result = ""
default ox_level = 1
default ox_match = None

init python:
    import rw_ox
    import math as ox_math

    class OXPixelLayer(renpy.Displayable):
        def __init__(self, kind, game=None, tick=0):
            super(OXPixelLayer,self).__init__()
            self.kind, self.game, self.tick = kind, game, tick

        def render(self,width,height,st,at):
            frame=renpy.Render(320,180)
            surface=frame.canvas()
            colors={}
            def rect(rgb,x,y,w,h):
                if rgb not in colors:
                    colors[rgb]=tuple(bytes.fromhex(rgb))+(255,)
                surface.rect(colors[rgb],(x,y,w,h))
            if self.kind=="sky":
                rw_ox.sky(rect)
            elif self.kind=="round":
                rw_ox.animate(rect,self.game)
            else:
                for i,(x,y) in enumerate(((36,108),(71,94),(105,108))):
                    rw_ox.bot(rect,x,y,i,round(2*ox_math.sin(4*st+i)),(st+.3*i)%2.7<.12)
                renpy.redraw(self,.06)
            return frame

    def ox_tick(match):
        paused=arc_paused() or (not renpy.is_in_test() and not renpy.display.interface.keyboard_focused)
        return match.tick(paused)

    def ox_press(match,slot):
        if not arc_paused():
            hit=match.press(slot)
            if hit is not None:
                rw_effect("발견" if hit else "당황")

    def ox_finish(match):
        return match.advance(match.limit-match.t+1.)

style ox_label is default:
    font rw_bold
    size 30
    color "#fff6df"
    line_spacing 3

style ox_btn is button:
    background Solid("#423b68")
    hover_background Solid("#60569a")
    selected_background Solid("#57f8da")
    selected_hover_background Solid("#8affef")
    padding (0,0)

style ox_btn_text is ox_label:
    align (.5,.5)
    text_align .5
    selected_color "#181532"

style ox_gold is ox_btn:
    background Solid("#ffd057")
    hover_background Solid("#ffe19d")

style ox_gold_text is ox_btn_text:
    color "#181532"

screen rw_ox_ready(person,partner_slot=None):
    modal True
    default level=1
    default role="지원"
    default sky=OXPixelLayer("sky")
    default crew=OXPixelLayer("crew")
    add sky zoom 6.0 nearest True
    add crew zoom 6.0 nearest True
    text "야간 출동   /   서울" style "ox_label" pos (80,47) color "#57f8da"
    use rw_pc_clock(570,66)
    if partner_slot is not None and rw_asleep(partner_slot):
        timer .01 action Return(False)
    text "오X워치" style "ox_label" xcenter 418 ycenter 275 size 134 outlines [(8,"#181532",0,0),(8,"#ff578e",7,9)]
    text "옥상에 나타난 장난꾸러기 로봇들" style "ox_label" xcenter 418 ycenter 403 size 33 outlines [(3,"#181532",0,1)]
    add Solid("#181532") pos (80,791) xysize (680,149)
    text "로봇이 나타나면 클릭! 한 마리당 5점." style "ox_label" xcenter 420 ypos 815
    text "시간이 끝날 때 총점이 높은 팀이 이겨요." style "ox_label" xcenter 420 ypos 869 color "#57f8da"
    add Solid("#57f8da") pos (841,77) xysize (953,892)
    add Solid("#201c3b") pos (848,84) xysize (939,878)
    add rw_avatar(person,1) pos (912,136) xysize (156,156)
    text (person["name"]+"   ·   내 파트너") style "ox_label" pos (1107,143) size 40
    text ("실력 %d    /    잠재력 %d"%(person["ox_skill"],person["ox_potential"])) style "ox_label" pos (1109,207) color "#57f8da"
    text ("%d전  %d승   ·   함께 플레이하면 실력이 올라요"%(person["ox_games"],person["ox_wins"])) style "ox_label" pos (1109,260) color "#beb8e2" size 24
    text "파트너 역할" style "ox_label" pos (914,344) color "#ffd057"
    for i,option in enumerate(rw_ox.ROLES):
        textbutton (option+"\n"+("다섯 번째마다 로봇을 붙잡아요" if i==0 else "파트너의 득점 확률이 올라요")):
            id ("ox_role_support" if i==0 else "ox_role_attack")
            style "ox_btn"
            text_size 26
            text_line_spacing 12
            pos (914+i*410,401)
            xysize (393,126)
            selected (role==option)
            action SetScreenVariable("role",option)
    text "상대 팀 난이도" style "ox_label" pos (914,569) color "#ffd057"
    for i,caption in enumerate(rw_ox.LEVELS):
        textbutton ("%s   %d초\n%s"%(caption,rw_ox.TIMES[i],rw_ox.HINTS[i])):
            id ("ox_level_%d"%(i+1))
            style "ox_btn"
            text_line_spacing 10
            text_size 28
            pos (914+274*i,625)
            xysize (255,123)
            selected (level==i+1)
            action SetScreenVariable("level",i+1)
    textbutton "돌아가기" id "ox_cancel" style "ox_btn" pos (914,821) xysize (255,88) action Return(False)
    textbutton "경기 시작" id "ox_play" style "ox_gold" pos (1188,821) xysize (529,88) action Return((level,role))
    key "game_menu" action Return(False)
    key "K_RETURN" action Return((level,role))

screen rw_ox_score(match):
    text "오X워치" style "ox_label" size 43 pos (57,22)
    text (rw_ox.LEVELS[match.level-1]+"   ·   "+match.role) style "ox_label" size 24 pos (59,81) color "#bcb4df"
    for i,(team,total,tone) in enumerate((("우리 팀",match.team_points,"#57f8da"),("상대 팀",match.enemy_points,"#ff759d"))):
        $ xx=291+769*i
        text team style "ox_label" pos (xx,21) color tone
        text ("%d점"%total) style "ox_label" size 38 xpos (xx+569) xanchor 1.0 ypos 15 color tone
        add Solid("#493e69") pos (xx,77) xysize (569,24)
        if total:
            add Solid(tone) pos (xx,77) xysize (int(total*569/180),24)
        for z in range(1,10):
            add Solid("#181532") pos (xx+int(z*56.9),77) xysize (4,24)
    text ("%02d"%ox_math.ceil(match.limit-max(0.,match.t))) style "ox_label" xcenter 960 ycenter 60 size 66 color ("#ff759d" if match.t>match.limit-5 else "#ffd057")

screen rw_ox_run(match,person):
    modal True
    default paused=False
    default sky=OXPixelLayer("sky")
    default portraits=tuple(rw_avatar(person,n) for n in range(6))
    add sky zoom 6.0 nearest True
    add OXPixelLayer("round",match,(match.t,len(match.results))) zoom 6.0 nearest True
    use rw_ox_score(match)
    if not paused:
        use rw_pc_clock(1598,973)
        timer .025 repeat True modal True action Function(ox_tick,match)
        for cell,(cx,cy) in enumerate(rw_ox.CENTERS):
            $ tap=Function(ox_press,match,cell)
            button:
                id ("ox_cell_%d"%(cell+1))
                xcenter (cx*6)
                ycenter (cy*6+8)
                xysize (312,248)
                padding (0,0)
                background None
                hover_background Solid("#fff6df1a")
                action tap
                alt ("%d번 발판"%(cell+1))
            key ("K_%d"%(cell+1)) action tap
            text str(cell+1) style "ox_label" xcenter (cx*6-104) ycenter (cy*6+105) size 24 outlines [(3,"#181532",0,0)]
            if cell in match.flash and match.flash[cell][0]=="hit" and match.t-match.flash[cell][1]<.44:
                text "+5" style "ox_label" xcenter (cx*6) ycenter (cy*6-int((match.t-match.flash[cell][1])*116)) size 51 color "#57f8da" outlines [(4,"#181532",0,0)]
        $ pause_match=[Function(rw_clock_pause,_update_screens=False),SetScreenVariable("paused",True)]
        textbutton "멈춤" style "ox_btn" id "ox_pause" pos (1664,27) xysize (132,72) action pause_match
        key "game_menu" action pause_match
        fixed:
            pos (1817,29)
            xysize (76,70)
            use rw_bag_button
    add Solid("#17132e") pos (1338,179) xysize (520,762)
    add Solid("#57f8da") pos (1338,179) xysize (520,7)
    $ face,quip=match.reaction()
    text (person["name"]+"    /    "+match.role) style "ox_label" xcenter 1598 ypos 224 color "#57f8da" size 34
    add portraits[face] xcenter 1598 ypos 296 xysize (211,211)
    text quip style "ox_label" xcenter 1598 ypos 549 size 30
    add Solid("#423b68") pos (1396,631) xysize (404,4)
    for i,(title,value) in enumerate((("내 점수","%d점"%match.score),("파트너 점수","%d점"%match.partner_points),("연속 성공","%d회"%match.chain))):
        text title style "ox_label" pos (1398,677+75*i) color "#cbc6ec"
        text value style "ox_label" xpos 1798 xanchor 1.0 ypos (672+75*i) size 38 color ("#ffd057" if i==2 else "#57f8da")
    text "로봇 클릭   /   숫자 키 1 ~ 9" style "ox_label" pos (76,1022) size 27
    text ("잡은 로봇   %d / 20"%match.hits) style "ox_label" xcenter 958 ypos 1022 size 27 color "#ffd057"
    text ("민트색 로봇은 더 오래 머물러요" if match.role=="지원" else "파트너가 적극적으로 득점해요") style "ox_label" xcenter 1598 ypos 1022 size 27 color "#57f8da"
    if match.t<0:
        add Solid("#1815327c") pos (0,138) xysize (1310,856)
        text str(ox_math.ceil(-match.t/.8)) style "ox_label" size 181 xcenter 695 ycenter 532 color "#ffd057" outlines [(9,"#181532",0,0)]
    if paused:
        $ resume_match=[SetScreenVariable("paused",False),Function(rw_clock_tick,_update_screens=False)]
        add Solid("#0e0b20da")
        frame:
            align (.5,.5)
            background Solid("#211d3d")
            padding (77,56)
            vbox:
                spacing 37
                text "경기 일시 정지" style "ox_label" size 44 xalign .5
                text "지금 마치면 남은 시간 동안 파트너와 상대 팀만 득점해요." style "ox_label" size 28 color "#cbc6ec" xalign .5
                hbox:
                    xalign .5
                    spacing 28
                    textbutton "여기까지" style "ox_btn" id "ox_stop" xysize (320,95) action Function(ox_finish,match)
                    textbutton "계속하기" style "ox_gold" id "ox_resume" xysize (320,95) action resume_match
        key "game_menu" action resume_match

screen rw_ox_result(match,person,partner_slot=None):
    modal True
    default sky=OXPixelLayer("sky")
    add sky zoom 6.0 nearest True
    add Solid("#18153288")
    use rw_ox_score(match)
    use rw_pc_clock(960,1021)
    $ tone="#57f8da" if ox_result=="승리" else "#ffd057" if ox_result=="무승부" else "#ff759d"
    add Solid(tone) pos (422,204) xysize (1076,768)
    add Solid("#211d3d") pos (429,211) xysize (1062,754)
    text ox_result style "ox_label" xcenter 960 ypos 259 size 77 color tone
    text ("우리 팀 %d점    /    상대 팀 %d점"%(ox_team_points,ox_enemy_points)) style "ox_label" xcenter 960 ypos 380 size 35
    add Solid("#514673") pos (528,475) xysize (864,3)
    add rw_avatar(person,2 if ox_result=="승리" else 1) pos (549,542) xysize (190,190)
    text ("나   %d점     ·     %s   %d점"%(ox_player_points,person["name"],ox_partner_points)) style "ox_label" pos (792,541)
    text ("최고 연속 성공   %d회"%match.best) style "ox_label" pos (792,610) color "#ffd057"
    text ("파트너 실력   %d / %d    (+%d)"%(person["ox_skill"],person["ox_potential"],ox_growth)) style "ox_label" pos (792,682) color "#57f8da"
    if partner_slot is not None and rw_asleep(partner_slot):
        text "파트너가 잠들었어요. 경기 기록은 저장했어요." style "ox_label" xcenter 960 ypos 748 size 25 color "#cbc6ec"
    textbutton "경기 마치기" style "ox_gold" id "ox_continue" xcenter 960 ypos 808 xysize (493,95) action Return(True)
    key "K_RETURN" action Return(True)

label rw_ox_game(slot):
    # The guest is here in person, so online availability does not apply.
    if not 0<=slot<len(friends) or (scene_type!="home_visit" and rw_asleep(slot)):
        return None
    call screen rw_ox_ready(rw_ox.ensure(friends[slot]),None if scene_type=="home_visit" else slot)
    $ rw_clock_pause()
    if not _return or (scene_type!="home_visit" and rw_asleep(slot)):
        return None
    $ ox_level,ox_role=_return
    $ ox_match=rw_ox.Round(ox_level,renpy.random,friends[slot],ox_role)
    $ rw_music("활기")
    call screen rw_ox_run(ox_match,friends[slot])
    $ rw_clock_pause()
    python:
        ox_player_points=ox_match.score
        ox_partner_points=ox_match.partner_points
        ox_team_points=ox_match.team_points
        ox_enemy_points=ox_match.enemy_points
        ox_result=ox_match.outcome
        ox_growth=rw_ox.ensure(friends[slot])["ox_skill"]
        friends[slot]=rw_ox.train(friends[slot],ox_match)
        ox_growth=friends[slot]["ox_skill"]-ox_growth
        rw_sync()
    call screen rw_ox_result(ox_match,friends[slot],None if scene_type=="home_visit" else slot)
    $ rw_clock_pause()
    $ ox_match=None
    return ox_player_points
