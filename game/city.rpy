define rw_mint = Frame("gui/rw/mint.svg",28,28)
define sea = "#166655"

screen rw_header():
    style_prefix "rw"
    frame:
        xysize (1920,140)
        background milk
        padding (43,25)
        hbox:
            spacing 22
            yalign .5
            vbox:
                xsize 330
                spacing 5
                text rw_date_text() size 36 color rose font rw_bold
                text ("오늘의 활동" if used_social else "여름방학  /  자유 시간" if days.summer(day) else "휴일  /  자유 시간" if rw_weekend() else "서울  /  방과 후") size 24
            use rw_stats
        hbox:
            xalign 1.0
            yalign .5
            spacing 12
            use rw_bag_button
            textbutton "기록" background light action ShowMenu("history")
            textbutton "저장" background light action ShowMenu("save")
            textbutton "설정" background light action ShowMenu("preferences")

screen rw_map_preview(sharing=False):
    modal True
    key rw_text_guard action NullAction()
    zorder 145
    key "game_menu" action (Return("") if sharing else Hide("rw_map_preview"))
    add "gui/rw/seoul.svg"
    use rw_map(True,sharing)

screen rw_map(preview=False,sharing=False):
    style_prefix "rw"
    default detail=""
    if preview:
        frame:
            xysize (1920,140)
            background milk
            padding (47,26)
            text ("약속 장소 고르기" if sharing else "서울 지도") yalign .5 style "rw_title"
            text (str(len(rw_spots()))+" / "+str(len(rw_stops))+"곳") xalign .5 yalign .5 font rw_bold color sea
            textbutton "휴대폰으로" id "preview_back" align (1.,.5) xsize 240 style "rw_primary" action (Return("") if sharing else Hide("rw_map_preview"))
    else:
        use rw_header
    frame:
        pos (52,172)
        background milk
        padding (30,17)
        hbox:
            spacing 14
            text "서울" size 35 font rw_bold color rose
            text "동네 지도" size 35 font rw_bold
    for area,ax,ay in (("북한산",950,263),("한강",533,542),("한강",1602,568),("남산",857,514),("관악산",815,905),("인천 방면",140,329)):
        text area xcenter ax ycenter ay size 23 color ("#307491" if area=="한강" else "#658176") font rw_bold outlines [(2,"#fff9efda",0,0)]
    $ show_home=(sharing and 0<=phone_slot<len(friends) and friends[phone_slot].get("dating")) or (not sharing and plan and plan["place"]=="living" and (preview or plan["day"]==day))
    for destination,x,y in rw_stops+([("living",853,650)] if show_home else [])+([] if sharing else [("gift",1695,322)]):
        $ known = destination not in extra.PLACES or destination in unlocked_places
        $ due = bool(plan and plan["place"]==destination and (plan["day"]==day or preview))
        $ picked = detail==destination
        $ caption = "선물 가게" if destination=="gift" else rw_spot_label(destination)
        $ marker = plan["slot"] if due else daily_roll.get(destination,-2) if known and not night and not used_social and not sharing else -2
        $ pin = "due" if due else "pin" if known or picked else "dim"
        button:
            id ("map_"+destination)
            xcenter x
            ypos (y-46)
            xysize (168,135)
            padding (0,0)
            background None
            hover_background None
            action (Return(destination) if known and not preview else SetLocalVariable("detail",destination if not picked else ""))
            alt caption
            at rw_card_lift
            fixed:
                xysize (168,135)
                add ("gui/seoul/"+pin+".svg") xcenter 84 ypos 0
                add Transform("gui/seoul/"+destination+".svg",matrixcolor=(IdentityMatrix() if known else SaturationMatrix(.4)*BrightnessMatrix(-.20))) xysize (60,60) xcenter 84 ycenter 44
                frame:
                    padding (14,8)
                    background (pink if due or picked else milk if known else wine)
                    xcenter 84
                    ypos 86
                    text caption font rw_bold size (min(20,255//max(1,len(rw_display(caption)))) if rw_locale.english() else 23) color (ink if known and not due else "#ffffff")
                if not known:
                    add "gui/seoul/padlock.svg" pos (102,48) xysize (42,42)
                if 0<=marker<len(friends):
                    add rw_avatar(friends[marker]) pos (4,-14) xysize (67,67)
                    if due:
                        add "gui/rw/alert.svg" pos (52,-20) xysize (41,41)
                elif marker==-1 and len(friends)<3:
                    add "gui/seoul/stranger.svg" pos (2,-11) xysize (63,63)
    frame:
        align (.5,1.0)
        yoffset -23
        xysize (1820,121)
        background wine
        padding (35,15)
        hbox:
            align (.0,.5)
            spacing 29
            if preview and detail=="gift":
                text "선물 가게" font rw_bold size 33 color "#fff"
                text (str(len(life.GIFTS))+"가지 상품") size 30 color "#adf0d8"
            elif detail and preview and (detail in rw_spots() or detail=="living"):
                add ("gui/seoul/"+detail+".svg") xysize (67,67) yalign .5
                text rw_spot_label(detail) font rw_bold color "#ffffff" size 34 yalign .5
                text ("방문 가능   ·   "+str(visited.get(detail,0))+"회 방문") color "#adf0d8" size 28 yalign .5
                if plan and plan["place"]==detail:
                    text (rw_date_text(plan["day"])+"    "+friends[plan["slot"]]["name"]+" 약속") yalign .5 color "#ffffff" size 28
            elif detail:
                add "gui/seoul/padlock.svg" yalign .5 xysize (55,55)
                text rw.PLACES[detail] color "#fff" font rw_bold size 33 yalign .5
                text extra.hint(detail).replace("\n","  ·  ") color "#ffe0e4" size 28 yalign .5
                text "RINE으로 데이트 약속" color "#a8efdb" size 26 yalign .5
            elif plan and (plan["day"]==day or preview):
                add "gui/rw/alert.svg" yalign .5 xysize (56,56)
                text (rw_spot_label(plan["place"])+"  "+plan.get("time","")) size 34 font rw_bold color "#ffced9" yalign .5
                text friends[plan["slot"]]["name"] color "#fff" size 26 yalign .5
            else:
                text ("가 보고 싶은 곳을 눌러 보자." if preview else "오늘은 어디로 갈까?") size 34 font rw_bold color "#fff" yalign .5
        if sharing and detail:
            textbutton "위치 보내기" id "pin_send" align (1.,.5) xysize (247,80) background rw_mint text_color sea action Return(detail)
        elif not preview:
            textbutton "RINE" id "map_rine" align (1.,.5) xysize (225,80) background rw_mint text_color sea text_size 32 action Return("phone")

screen rw_after():
    style_prefix "rw"
    add Solid("#33162787")
    use rw_header
    frame:
        align (.5,.62)
        xysize (1720,649)
        background milk
        padding (60,54)
        vbox:
            spacing 28
            hbox:
                spacing 36
                text ("두 번째 도전" if rw_done_today else "오늘의 도전") style "rw_title"
                text ("남은 도전 %d회"%rw_progress.remaining(rw_done_today,fitness)) color rose font rw_bold size 28 yalign .5
                text ("하루에 서로 다른 활동 두 가지를 할 수 있어요." if fitness>=25 else "체력이 25가 되면 그날부터 한 번 더 도전할 수 있어요.") style "rw_small" yalign .5
            hbox:
                spacing 30
                for k in ("study","fitness","job"):
                    $ can_try=rw_progress.available(k,rw_done_today,fitness)
                    button:
                        background light
                        hover_background rw_mint
                        insensitive_background light
                        padding (17,17)
                        id ("try_"+k)
                        action Return(k)
                        sensitive can_try
                        vbox:
                            spacing 14
                            fixed:
                                xysize (480,270)
                                add ArcadePixels(k) zoom 1.5 nearest True
                                if not can_try:
                                    add Solid("#241633bf")
                                    text "오늘 도전 완료" align (.5,.5) color "#fff" font rw_bold size 33
                            hbox:
                                spacing 10
                                add rw_stat_icons[("study","fitness","job").index(k)] xysize (46,46)
                                text life.ACTIVITIES[k][1] font rw_bold size 32 yalign .5
            hbox:
                spacing 18
                textbutton "선물 가게" background light action Return("gift")
                textbutton ("집으로 돌아가기" if rw_done_today else "오늘은 쉬고 귀가") id "activity_home" background light action Return("home")

transform rw_spinning:
    subpixel True
    rotate 0
    linear 1.1 rotate 360
    repeat

screen rw_loading(streaming=False):
    modal True
    key rw_text_guard action NullAction()
    zorder 175
    style_prefix "rw"
    add Solid("#090812b8")
    add "gui/reading/spinner.svg" align (.5,.429) xysize (96,96) at rw_spinning
    text "로딩 중" xalign .5 ycenter 567 font rw_bold color "#fffafa" size 40
    textbutton "중지" id "loading_stop" xalign .5 ycenter 684 text_size 24 text_color "#eee3e7" background None hover_background wine action Return(False)
    timer .075 action Function(rw_story_ready if streaming else rw.ready,_update_screens=False) repeat True modal True
    key "game_menu" action Return(False)

screen rw_phone(mode="chat"):
    modal True
    key rw_text_guard action NullAction()
    style_prefix "rw"
    default scroll_input=ui.adjustment(ranged=rw_scroll_end)
    default earlier=0
    $ active=0<=phone_slot<len(friends)
    $ contact=friends[phone_slot] if active else None
    $ waiting=mode=="wait"
    $ sleeping=active and rw_asleep(phone_slot)
    $ calendar_day,phone_time=rw_clock_stamp()
    if mode=="chat" and night:
        on "show" action Function(rw_clock_tick,_update_screens=False)
        on "hide" action Function(rw_clock_pause,_update_screens=False)
        if rw_night_seconds<rw_clock.MAX_SECONDS:
            timer .25 repeat True modal True action Function(rw_clock_tick,_update_screens=False)
    else:
        on "show" action Function(rw_clock_pause,_update_screens=False)
    add Solid("#18132880")
    if active:
        $ reaction=rw_rine_move if mode=="chat" and not sleeping else ""
        add rw_portrait(contact,11 if sleeping else contact.get("rine_face",0),True,stage=True) at rw_reaction(reaction,.04) xcenter 501 yalign 1.0
    frame:
        background wine
        pos (74,62)
        padding (32,20)
        text (rw_date_text(calendar_day)+"   /   "+phone_time) color "#fff" font rw_bold size 32
    if active:
        frame:
            pos (81,836)
            xsize 786
            background milk
            padding (33,24)
            vbox:
                spacing 8
                text (contact["name"]+"   /   "+("연인" if contact.get("dating") else "친구")) size 31 font rw_bold color rose
                use rw_feeling(contact)
    else:
        vbox:
            pos (101,333)
            xsize 845
            spacing 24
            text ("오늘도 수고했어." if night else "지금 시간 되는 사람?") style "rw_title" color "#fff"
            if plan:
                text (rw_date_text(plan["day"])+"   /   "+friends[plan["slot"]]["name"]+" 약속") size 31 color "#fff"
                text (rw_spot_label(plan["place"])+"   "+plan.get("time","")) size 36 color "#bbf6e6" font rw_bold
            if day_log:
                text day_log size 29 line_spacing 12 color "#ffe6ec" xmaximum 845 substitute False
            if night:
                null height 6
                button:
                    id "night_sleep"
                    alt "잠들기"
                    xysize (324,96)
                    padding (0,0)
                    background pink
                    hover_background wine
                    action Return(("sleep",None))
                    hbox:
                        align (.5,.5)
                        spacing 19
                        add "gui/phone/sleep.svg" xysize (49,49) yalign .5
                        text "잠들기" font rw_bold size 34 color "#fff" yalign .5
    fixed:
        pos (1030,30)
        xysize (720,1020)
        add "gui/rw/phone.svg"
        use rw_phone_status(calendar_day,phone_time)
        text (contact["name"] if active else "대화 목록") xcenter 361 ycenter 102 size 31 font rw_bold
        if active:
            button:
                id "inbox"
                alt "대화 목록으로"
                pos (36,64)
                xysize (164,76)
                background None
                hover_background milk
                padding (0,0)
                sensitive not waiting
                action Return(("list",None))
                hbox:
                    align (.5,.5)
                    spacing 4
                    add "gui/phone/back.svg" xysize (44,44) yalign .5
                    text "RINE" size 35 font "DejaVuSans.ttf" bold True color sea yalign .5
            if mode in ("chat","wait"):
                button:
                    id "rine_menu"
                    alt "대화방 메뉴"
                    pos (597,64)
                    xysize (84,76)
                    background None
                    hover_background milk
                    padding (0,0)
                    sensitive not waiting
                    action Show("rw_phone_actions")
                    add Transform("gui/phone/menu.svg",alpha=.35 if waiting else 1.0) align (.5,.5)
        else:
            text "RINE" pos (55,73) size 46 font "DejaVuSans.ttf" bold True color sea
        if not active:
            vbox:
                pos (41,187)
                spacing 18
                for i,p in enumerate(friends):
                    $ asleep=rw_asleep(i)
                    button:
                        background (milk if asleep else rw_mint if p.get("unread") else light)
                        hover_background milk
                        xysize (638,147)
                        padding (10,10)
                        id ("rw_contact_"+str(i))
                        action Return(("open",i))
                        hbox:
                            spacing 18
                            fixed:
                                xysize (120,122)
                                add Transform(rw_avatar(p),alpha=.6 if asleep else 1.) xysize (116,116) align (.5,.5)
                            vbox:
                                spacing 13
                                yalign .5
                                text (p["name"]+("   ·   잠든 중" if asleep else "   ·   새 메시지" if p.get("unread") else "")) size 28 font rw_bold color ("#896b85" if asleep else sea)
                                $ glimpse=rw_display(life.last_text(p))
                                text (glimpse[:18]+("…" if len(glimpse)>18 else "")) size 24 substitute False
            if not friends:
                text "대화가 없습니다." xcenter 360 ycenter 491 color sea size 27
            elif all(rw_asleep(n) for n in range(len(friends))):
                text "모두 잠들었어요." xcenter 360 ycenter 793 color sea size 25
            textbutton "홈 화면" id "rine_home" pos (45,863) xysize (290,87) background rw_mint text_color sea action Return(("apps",None))
            textbutton "휴대폰 닫기" id "rine_close" style "rw_primary" pos (354,863) xysize (316,87) action Return(("close",None))
        elif mode=="gift":
            text "선물 보내기" pos (48,176) font rw_bold size 36
            viewport:
                pos (48,245)
                xysize (624,570)
                mousewheel True
                scrollbars "vertical"
                draggable True
                vbox:
                    spacing 14
                    for j,item in enumerate(life.GIFTS):
                        if bag_items[j]:
                            button:
                                background light
                                hover_background rw_mint
                                padding (16,10)
                                id ("give_"+str(j))
                                xysize (577,102)
                                sensitive not sleeping
                                action Return(("give",j))
                                hbox:
                                    spacing 16
                                    add rw_gift_icons[j] xysize (80,80)
                                    text item[0] font rw_bold yalign .5 size 24 xsize 337
                                    text ("%d개"%bag_items[j]) yalign .5 size 24 color rose
                    if not any(bag_items):
                        text "가방에 선물이 없어요." style "rw_small"
            textbutton "돌아가기" pos (48,854) xsize 624 background light action Return(("open",phone_slot))
        elif mode=="block":
            vbox:
                pos (58,258)
                xsize 600
                spacing 28
                text (contact["name"]+" 차단") font rw_bold size 40 color rose
                text "현재 이야기에서 이 친구와의 연락처, 대화, 약속이 사라집니다. 이전 저장 파일은 유지됩니다." size 28 line_spacing 10
                textbutton "취소" background light xfill True action Return(("open",phone_slot))
                textbutton "차단하고 삭제" id "block_ok" style "rw_primary" xfill True action Return(("confirm_block",None))
        else:
            viewport:
                pos (34,167)
                xysize (654,623 if sleeping or phone_error else 680)
                mousewheel True
                draggable True
                yinitial 1.0
                use rw_rine_bubbles(contact,earlier,waiting)
            if sleeping:
                text "지금은 잠들었어요. 내일 다시 이야기해요." size 22 pos (48,805) color sea
            elif phone_error:
                text phone_error size 20 pos (48,805) xmaximum 625 color rose substitute False
            frame:
                pos (38,865)
                xysize (484,86)
                background light
                padding (19,10)
                if waiting:
                    text "전송 중" size 26
                elif sleeping:
                    text "잠든 중" size 26 color "#896b85" yalign .5
                else:
                    viewport:
                        xysize (446,66)
                        yadjustment scroll_input
                        mousewheel True
                        input id "rine_text" value VariableInputValue("typed",returnable=True) length 110 size 26 color ink layout "greedy" xmaximum 438 exclude "{}[]\\"
            if waiting:
                textbutton "중지" pos (536,865) xysize (141,86) background light action Return(False)
                timer .15 action Function(rw.ready) repeat True modal True
            else:
                textbutton "전송" id "rine_send" pos (536,865) xysize (141,86) style "rw_primary" action Return(typed) sensitive (not sleeping and bool(typed.strip()))
    key "game_menu" action (Return(False) if waiting else Return(("list",None)) if active else Return(("close",None)))

screen rw_phone_actions():
    modal True
    key rw_text_guard action NullAction()
    zorder 165
    style_prefix "rw"
    on "show" action Function(rw_clock_pause,_update_screens=False)
    key "game_menu" action Hide("rw_phone_actions")
    $ can_send = 0<=phone_slot<len(friends) and not rw_asleep(phone_slot)
    button:
        alt "메뉴 닫기"
        xfill True
        yfill True
        background Solid("#0d292a50")
        hover_background Solid("#0d292a50")
        action Hide("rw_phone_actions")
    frame:
        pos (1301,176)
        background milk
        padding (15,15)
        vbox:
            spacing 5
            $ visit_actions=[("invite","집에 초대하기",True)] if can_send and friends[phone_slot].get("dating") else []
            for command,caption,enabled in visit_actions+[("pin","지도 위치 보내기",can_send),("gift","선물 보냄" if gifted else "선물 보내기",can_send and not gifted),("block","차단",True),("close","휴대폰 닫기",True)]:
                if command=="close":
                    add Solid("#d2e6e0") xysize (337,2) xalign .5
                button:
                    id ("rine_"+command)
                    alt caption
                    xysize (376,88)
                    padding (22,0)
                    background None
                    hover_background (light if command=="block" else rw_mint)
                    sensitive enabled
                    action [Hide("rw_phone_actions"),Return((command,None))]
                    hbox:
                        spacing 22
                        yalign .5
                        add Transform("gui/seoul/living.svg" if command=="invite" else "gui/phone/"+command+".svg",alpha=1.0 if enabled else .35) xysize (42,42) yalign .5
                        text caption font rw_bold size 28 yalign .5 color ("#889b99" if not enabled else rose if command=="block" else sea)
