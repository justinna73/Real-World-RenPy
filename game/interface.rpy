style rw_panel is default:
    padding (52,40)

style rw_text is default:
    color ink
    size 31
    line_spacing 6
style rw_button is button:
    background milk
    hover_background pink
    padding (28,15)
    yminimum 68
style rw_button_text is rw_text:
    font rw_bold
    size 28
    align (0.5,0.5)
    hover_color "#fff"
    insensitive_color "#9e8995"
style rw_primary is rw_button:
    background pink
    hover_background wine
style rw_primary_text is rw_button_text:
    color "#fff"
style rw_title is rw_text:
    font rw_bold
    size 50
style rw_small is rw_text:
    size 24
    color "#814959"

screen main_menu():
    tag menu
    style_prefix "rw"
    default theme=rw_pick_title()
    default cast=rw_saved_cast()
    add rw_bg(theme[0],theme[1])
    if cast:
        for ix,person in enumerate(cast):
            add rw_portrait(person,6,theme[2]) xcenter rw_title_x(len(cast),ix) yalign 1.0
    add "gui/rw/title.svg"
    add "gui/rw/wave.svg" pos (112,115)
    text "서울  /  열여섯의 봄" pos (254,137) size 26 color rose font rw_bold
    text "Real" pos (104,205) font "DejaVuSans.ttf" bold True size 140 color ink kerning -7
    text "World" pos (98,339) font "DejaVuSans.ttf" bold True size 140 color rose kerning -8
    vbox:
        pos (116,568)
        spacing 14
        textbutton "새로 시작" id "rw_start_new" style "rw_primary" xsize 448 action Start()
        textbutton "이어하기" xsize 448 action ShowMenu("load")
        textbutton "환경 설정" xsize 448 action ShowMenu("preferences")
        textbutton "종료" xsize 448 action Quit(confirm=True)
    fixed:
        pos (116,916)
        xysize (348,60)
        use rw_language_picker
    text "REAL WORLD     /     01" pos (120,1012) size 22 color rose font rw_bold
    text ("서울  ·  "+rw.PLACES[theme[0]]) xpos 1865 xanchor 1.0 ypos 1006 size 25 color "#ffffff" outlines [(2,"#43233799",0,1)]

screen rw_setup():
    modal True
    zorder 150
    default reveal=False
    style_prefix "rw"
    add Solid("#281327ab")
    frame:
        align (.5,.5)
        background milk
        padding (48,30)
        vbox:
            xsize 1280
            spacing 12
            text "내 계정으로 대화하기" style "rw_title"
            text "대화 모델" color rose font rw_bold
            hbox:
                spacing 12
                for model_name in rw.MODELS:
                    textbutton model_name text_size 25 background (pink if model_name==rw.model else light) text_color ("#fff" if model_name==rw.model else ink) action Function(rw_set_model,model_name) sensitive not rw.checking()
                textbutton "요금 보기" text_size 24 action OpenURL("https://openai.com/api/pricing/")
            text rw.rw_limits.rates(rw.model) size 25 color sea font rw_bold substitute False
            text "Ctrl+V로 붙여넣고 등록하세요. 키는 이 PC의 Windows 자격 증명 관리자에 저장됩니다. 연결 해제 시 삭제돼요." size 24
            frame:
                background light
                xfill True
                padding (20,15)
                hbox:
                    spacing 10
                    viewport:
                        xysize (998,106)
                        scrollbars "vertical"
                        mousewheel True
                        draggable True
                        text rw.preview(reveal) size 22 color ink substitute False line_spacing 3
                    vbox:
                        spacing 3
                        textbutton ("가리기" if reveal else "키 보기") yminimum 48 padding (16,7) text_size 23 xsize 190 action ToggleScreenVariable("reveal") sensitive rw.has_draft()
                        textbutton "다시 붙여넣기" yminimum 48 padding (14,7) text_size 22 xsize 190 action [SetScreenVariable("reveal",False),Function(rw_key)]
            hbox:
                spacing 12
                textbutton "키 발급" background light hover_background pink action OpenURL("https://platform.openai.com/api-keys")
                textbutton "키 붙여넣기" background light hover_background pink action [SetScreenVariable("reveal",False),Function(rw_key)]
                textbutton "키 등록" id "register_key" style "rw_primary" insensitive_background light sensitive rw.has_draft() action [SetScreenVariable("reveal",False),Function(rw.register)]
                textbutton "답장 테스트" id "rw_check" background light hover_background pink action Function(rw.verify) sensitive (rw.connected() and not rw.checking() and not rw.has_draft())
                textbutton "연결 해제" background light hover_background pink action Function(rw.disconnect) sensitive (rw.connected() or rw.saved)
            frame:
                background wine
                xfill True
                padding (24,15)
                vbox:
                    spacing 5
                    text ("이 PC에 키 저장됨" if rw.saved and rw.connected() else "개인 키 등록됨" if rw.connected() else "키 미등록") size 24 color "#ffb2c1" font rw_bold
                    text rw.feedback() size 25 color "#fff" substitute False
                    text rw.meter.display() size 25 color "#c1f8e9" font rw_bold substitute False
            hbox:
                spacing 12
                textbutton "사용량" text_size 24 background light action OpenURL("https://platform.openai.com/usage")
                textbutton "잔액·결제" text_size 24 background light action OpenURL("https://platform.openai.com/settings/organization/billing")
                textbutton "한도" text_size 24 background light action OpenURL("https://platform.openai.com/settings/organization/limits")
                text "1달러 기준 1,330원   ·   세금 제외 추정액" yalign .5 size 23 color "#814959"
            text "키 등록 시 외출 이야기와 대화, 새 친구 생성에 이름·대사·요약이 전송되며 API 요금이 발생합니다." size 22 color "#814959"
            textbutton "닫기" style "rw_primary" xfill True action Hide("rw_setup")
    key "input_paste" action [SetScreenVariable("reveal",False),Function(rw_key)]
    if rw.checking():
        timer .3 action Function(renpy.restart_interaction) repeat True
    key "game_menu" action Hide("rw_setup")
    on "hide" action Function(rw.clear_draft)

screen rw_top():
    style_prefix "rw"
    frame:
        background milk
        pos (46,38)
        padding (28,17)
        hbox:
            spacing 23
            text rw_date_text() font rw_bold color rose size 27
            text ("밤" if night else "저녁" if rw_scene_night() else "낮") size 27
            text (classroom.location(rows,pos,rw_class_slots,friends) if scene_type=="school" and place=="classroom" else rw.PLACES[place]) size 27 font rw_bold
    hbox:
        align (1.0,0.0)
        offset (-46,38)
        spacing 12
        use rw_bag_button
        textbutton "기록" action ShowMenu("history")
        textbutton "저장" action ShowMenu("save")
        textbutton "설정" action ShowMenu("preferences")

screen rw_page(who,what,composing=False):
    default scroll_input=ui.adjustment(ranged=rw_scroll_end)
    style_prefix "rw"
    use rw_top
    $ side_panel=len(visible_cast)==1 and friends[visible_cast[0]]["kit"]==0 and not male
    frame:
        id "window"
        xanchor 0
        yanchor 0
        pos ((953,588) if side_panel else (70,790))
        xysize ((897,450) if side_panel else (1780,248))
        background Transform(milk,alpha=.90)
        padding (52,40)
        if composing:
            viewport:
                pos (0,6)
                xysize ((790,300) if side_panel else (1651,114))
                yadjustment scroll_input
                mousewheel True
                input id "rw_composer" value VariableInputValue("typed",returnable=True) length 110 size (persistent.rw_size or 35) line_spacing 5 color ink layout "greedy" xmaximum (785 if side_panel else 1646) exclude "{}[]\\"
        else:
            text what id "what" pos (0,0) anchor (0,0) yoffset 6 xmaximum (789 if side_panel else 1650) size (persistent.rw_size or 35) line_spacing 5 substitute False
    if who is not None:
        $ speaker_slot=None if composing else rw_role()
        $ speaker= friends[speaker_slot] if speaker_slot is not None else None
        $ pale= speaker and int(rw.hair_base(speaker)[1:3],16)>180
        frame:
            pos ((988,549) if side_panel else (105,751))
            background (wine if pale else milk)
            padding ((18,15) if side_panel and len(who)>5 else (36,15))
            if composing:
                text who color rw_navy size (27 if side_panel and len(who)>5 else 31) font rw_bold substitute False
            else:
                text who id "who" size (27 if side_panel and len(who)>5 else 31) font rw_bold substitute False:
                    at Transform(matrixcolor=HueMatrix(speaker["hair_hue"] if speaker else 0))
    if composing:
        textbutton "취소" id "rw_cancel_line" pos ((998,951) if side_panel else (112,951)) xsize 145 background None hover_background light text_color ink text_hover_color rose action Return(False)
        textbutton "전송" id "rw_send_line" pos ((1563,951) if side_panel else (1544,951)) xsize (231 if side_panel else 247) style "rw_primary" insensitive_background light action Return(typed) sensitive bool(typed.strip())
    else:
        use rw_controls(False,side_panel, bool(who and len(who)>5))

screen rw_thought(dialogue):
    add Solid("#101934bb")
    use rw_top
    vbox:
        xalign .5
        yalign .47
        xsize 1300
        spacing 38
        add "gui/rw/wave.svg" zoom .68
        for d in dialogue:
            text d.what id d.what_id:
                style "rw_text"
                font rw_bold
                size (46 if persistent.rw_size==39 else 41)
                color "#fffaf6"
                line_spacing 25
                pos (0,0)
                anchor (0,0)
                xmaximum 1300
                substitute False
        add Solid("#f495ad") xysize (120,4)
    use rw_controls(True)

screen rw_controls(deep,side_panel=False,long_name=False):
    style_prefix "rw"
    use rw_reader(deep,side_panel,long_name)
    if visible_cast and scene_type not in ("end","fork","confront","reconciled"):
        $ can_give=not rw_event_gifted and scene_type!="aside" and any(bag_items)
        $ right_edge=1563 if side_panel else 1544
        if can_give:
            button:
                id "rw_present"
                pos (right_edge-90,951)
                xysize (76,68)
                padding (0,0)
                background (milk if deep else None)
                hover_background rw_mint
                action [SetVariable("rw_direct","gift"), Return(True)]
                alt "선물 건네기"
                add "gui/phone/gift.svg" align (.5,.5) xysize (43,43)
    textbutton "다음  >" pos ((1563,951) if side_panel else (1544,951)) xsize (231 if side_panel else 247) style "rw_primary" action [SetVariable("rw_reading_fast",False), Return(True)]

screen rw_compose():
    modal True
    key rw_text_guard action NullAction()
    use rw_page(hero,"",True)
    # Enter must send even if a toolbar button has hover focus.
    key "K_RETURN" action (Return(typed) if typed.strip() else NullAction())
    key "K_KP_ENTER" action (Return(typed) if typed.strip() else NullAction())
    key "game_menu" action Return(False)

screen rw_prompt(title, hint, limit, cancel=True):
    modal True
    key rw_text_guard action NullAction()
    style_prefix "rw"
    add Solid("#31152ba0")
    frame:
        align (.5,.5)
        background milk
        padding (58,52)
        vbox:
            xsize 1100
            spacing 30
            text title style "rw_title" substitute False
            text hint style "rw_small"
            frame:
                xfill True
                yminimum 100
                background light
                padding (26,24)
                input value VariableInputValue("typed",returnable=True) length limit pixel_width 1010 size 35 color ink exclude "{}[]\\"
            hbox:
                spacing 16
                textbutton "확인" id "rw_prompt_done" style "rw_primary" xsize 330 action Return(typed) sensitive bool(typed.strip())
                if cancel:
                    textbutton "취소" action Return(False)
    if cancel:
        key "game_menu" action Return(False)

screen rw_choose(title, options, hint=""):
    modal True
    style_prefix "rw"
    add Solid("#27142889")
    $ beside=title in ("뭐라고 할까?","어떻게 할까?") and len(visible_cast)==1 and friends[visible_cast[0]]["kit"]==0 and not male
    frame:
        background milk
        align (.93 if beside else .5,.87 if title in ("뭐라고 할까?","어떻게 할까?") else .5)
        padding (58,48)
        vbox:
            xsize (800 if beside else 960)
            spacing 20
            text title style "rw_title"
            if hint:
                text hint style "rw_small"
            for ix,opt in enumerate(options):
                $ opt_value,opt_caption=opt
                textbutton opt_caption id ("rw_pick_"+str(ix)) action Return(opt_value) xfill True background light hover_background pink

screen rw_book():
    modal True
    zorder 120
    style_prefix "rw"
    default slot=0
    add Solid("#30172dc4")
    frame:
        align (.5,.5)
        padding (56,46)
        background milk
        vbox:
            spacing 29
            xsize 1340
            hbox:
                xfill True
                text "친구 수첩" style "rw_title"
                textbutton "닫기" id "book_close" background light action Hide("rw_book")
            if not friends:
                text "아직 등록된 친구가 없어요." style "rw_small"
            else:
                hbox:
                    spacing 35
                    vbox:
                        spacing 13
                        for i,p in enumerate(friends):
                            button:
                                xysize (335,128)
                                background (pink if slot==i else light)
                                hover_background (wine if slot==i else rw_mint)
                                action SetScreenVariable("slot",i)
                                padding (15,13)
                                hbox:
                                    spacing 23
                                    add rw_avatar(p) xysize (102,102)
                                    text p["name"] font rw_bold size 30 yalign .5 color ("#fff" if slot==i else ink)
                    $ friend=friends[slot]
                    frame:
                        background light
                        xysize (960,605)
                        padding (39,31)
                        viewport:
                            draggable True
                            mousewheel True
                            scrollbars "vertical"
                            vbox:
                                xsize 842
                                spacing 17
                                text (friend["name"]+"    "+str(friend["age"])+"세    /    "+("연인" if friend.get("dating") else "친구")) font rw_bold size 36
                                use rw_feeling(friend)
                                for field,value in (("학교",rw.book.affiliation(friend)),("성격",friend["trait"]),("소개",friend["bio"]),("취미",friend["hobby"]),("말버릇",friend.get("detail","")),("좋아하는 선물",life.GIFTS[friend["favorite"]][0] if friend.get("favorite_known") else "아직 몰라요")):
                                    if value:
                                        hbox:
                                            text field xsize 206 color rose font rw_bold size 26
                                            text value xmaximum 616 size 27 line_spacing 5 substitute False
    key "game_menu" action Hide("rw_book")

screen rw_feeling(person):
    $ rating=max(0,min(5,person["bond"]))
    hbox:
        spacing 15
        text "호감도" font rw_bold size 26 color rose yalign .5
        fixed:
            xysize (175,38)
            for idx in range(5):
                add ("gui/rw/heart.svg" if idx<rating else "gui/rw/emptyheart.svg") pos (idx*35,4) xysize (30,30)
        text ("%d점    %s"%(rating,life.MOODS[rating])) size 24 color ink yalign .5
