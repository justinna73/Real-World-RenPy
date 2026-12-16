# The bedroom and phone home are paused. RINE and the PC share one clock.
label rw_apps_menu:
    $ rw_clock_pause()
    $ phone_slot=-1
    call screen rw_apps(True)
    if _return=="rine":
        jump rw_inbox
    if not night:
        jump rw_city
    jump rw_bedroom

label rw_bedroom:
    $ rw_clock_pause()
    $ rw_music("밤")
    menu (screen="rw_night_menu"):
        "휴대폰 열기":
            jump rw_apps_menu
        "컴퓨터 게임 켜기":
            play sound "audio/boot.wav"
            call screen rw_pc_boot
            jump rw_desktop
        "가방 살펴보기":
            show screen rw_bag
            jump rw_bedroom
        "잠들기":
            jump rw_sleep

label rw_desktop:
    call screen rw_select_partner
    $ rw_clock_pause()
    if _return is None or _return==-1:
        jump rw_bedroom
    $ teammate=rw_ox.pick_partner(_return,friends,rw_asleep,renpy.random)
    if teammate is None:
        jump rw_desktop
    call rw_ox_game(teammate)
    if _return is not None:
        $ ox_score=int(_return)
        # A match already under way still counts, even if the partner went
        # offline before we left the results screen. Don't send a late RINE.
        $ ox_chat=""
        if not rw_asleep(teammate):
            $ ox_chat=life.play_line(friends[teammate],ox_score)
            $ rw_message(teammate,True,"오X워치  ·  "+str(ox_team_points)+" 대 "+str(ox_enemy_points)+"  "+ox_result)
            $ rw_message(teammate,False,ox_chat)
        $ ox_bonus=int(ox_result=="승리" and friends[teammate].get("ox_day")!=day)
        if ox_bonus:
            $ friends[teammate]=dict(friends[teammate],ox_day=day)
        $ rw_bond(teammate,"함께 오X워치를 했다. "+ox_result+" · "+ox_role+" 역할.",ox_bonus,"활동")
        $ rw_effect("발견")
        $ next_memory=friends[teammate]["name"]+"와 어젯밤 오X워치를 같이 했다. "+ox_result+"."
        if ox_chat:
            call screen rw_ox_chat
    $ rw_music("밤")
    jump rw_desktop

screen rw_night_menu(items):
    style_prefix "rw"
    add Solid("#160e2f59")
    use rw_top
    frame:
        align (.5,.54)
        xysize (800,670)
        padding (65,55)
        background milk
        vbox:
            spacing 21
            text (rw_date_text(rw_clock_stamp()[0])+"    "+rw_clock_stamp()[1]) color rose font rw_bold size 27
            text "자기 전에 뭘 할까?" style "rw_title"
            null height 4
            for i in items:
                textbutton i.caption xsize 670 ysize 88 background (pink if i.caption=="잠들기" else light) text_color ("#ffffff" if i.caption=="잠들기" else ink) hover_background wine action i.action

transform rw_pc_load:
    xzoom .0
    easeout .35 xzoom .23
    linear .35 xzoom .45
    pause .20
    easein .50 xzoom 1.

transform rw_pc_in:
    alpha .0
    yzoom .025
    linear .13 alpha 1.
    easeout .18 yzoom 1.

screen rw_pc_boot():
    modal True
    use rw_pc_clock()
    add Solid("#0d0e22")
    fixed:
        align (.5,.5)
        at rw_pc_in
        add Solid("#181632")
        vbox:
            align (.5,.48)
            spacing 16
            text "RW" font "DejaVuSans.ttf" bold True kerning -13 size 158 color "#ff789c" xalign .5
            text "컴퓨터를 켜는 중" font rw_bold color "#fdf1f8" size 33 xalign .5
            null height 23
            fixed:
                xysize (435,10)
                add Solid("#393456")
                add Solid("#72f4ce") at rw_pc_load
    timer 1.7 action Return(True)
    key "dismiss" action Return(True)

screen rw_select_partner():
    style_prefix "rw"
    modal True
    $ available=rw_ox.available_partners(friends,rw_asleep)
    key "game_menu" action Return(-1)
    add Solid("#14122af7")
    add Solid("#3b3559") pos (95,154) xysize (1730,2)
    text "오X워치" font rw_bold pos (105,55) size 60 color "#67f4ce"
    text "친구와 팀 플레이" pos (346,81) size 29 color "#f3e5ff"
    use rw_pc_clock(960,96)
    textbutton "컴퓨터 끄기" id "pc_close" pos (1558,59) background wine text_color "#fff" action Return(-1)
    text "누구랑 같이 할까?" xalign .5 ypos 222 size 62 font rw_bold color "#ffffff"
    hbox:
        align (.5,.63)
        spacing 35
        for i,p in enumerate(friends):
            $ online=i in available
            button:
                id ("pc_friend_"+str(i))
                xysize (450,574)
                background (milk if online else light)
                padding (30,32)
                hover_background rw_mint
                sensitive online
                action Return(i)
                at rw_card_lift
                vbox:
                    xsize 390
                    spacing 16
                    text ("접속 가능" if online else "자는 중") size 24 font rw_bold color (sea if online else "#925474") xalign .5
                    add Transform(rw_avatar(p),alpha=1. if online else .55) xysize (185,185) xalign .5
                    text p["name"] xalign .5 size 39 font rw_bold
                    text ("%d판    %d승"%(p["ox_games"],p["ox_wins"])) size 26 xalign .5 color "#765263"
                    add Solid("#e5cdd4") xysize (390,2)
                    hbox:
                        spacing 45
                        for title,field in (("게임 실력","ox_skill"),("잠재력","ox_potential")):
                            vbox:
                                xsize 170
                                spacing 4
                                text title size 24 color "#775763" xalign .5
                                text str(p[field]) color rose size 44 font rw_bold xalign .5
                    fixed:
                        xysize (390,12)
                        add Solid("#e7d4dd")
                        add Solid("#a793ba") xsize int(390*p["ox_potential"]/100)
                        add Solid("#f9577e") xsize int(390*p["ox_skill"]/100)
    if not friends:
        text "함께 플레이할 친구가 없어요." xalign .5 yalign .57 color "#ffcfda" size 34
    elif not available:
        text "친구들이 모두 잠들었어요." xalign .5 ycenter 974 color "#ffcfda" size 30
    else:
        button:
            id "pc_random"
            alt "접속 가능한 친구 중 랜덤 매칭"
            xcenter 960
            ycenter 974
            xysize (356,86)
            padding (0,0)
            background rw_mint
            hover_background milk
            action Return("random")
            hbox:
                align (.5,.5)
                spacing 17
                fixed:
                    xysize (36,36)
                    yalign .5
                    add Solid(sea) pos (4,0) xysize (28,36)
                    add Solid(sea) pos (0,4) xysize (36,28)
                    for x,y in ((6,6),(24,6),(15,15),(6,24),(24,24)):
                        add Solid("#fff") pos (x,y) xysize (6,6)
                text "랜덤 매칭" font rw_bold size 32 color sea yalign .5

screen rw_ox_chat():
    style_prefix "rw"
    modal True
    add Solid("#14122ac0")
    use rw_pc_clock(960,154)
    frame:
        background milk
        align (.5,.5)
        padding (50,38)
        hbox:
            spacing 36
            add rw_avatar(friends[teammate]) xysize (175,175)
            vbox:
                spacing 20
                xsize 750
                text friends[teammate]["name"] font rw_bold color rose size 36
                text ox_chat size 31 substitute False
                textbutton "확인" id "pc_chat_close" xalign 1.0 xsize 185 style "rw_primary" action Return(True)
    key "dismiss" action Return(True)
