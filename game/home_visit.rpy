# Free conversation with optional activities in the same room.
init python:
    import rw_visit as visits

default rw_visit_turns = []
default rw_invitation = ""
default rw_visit_pending = ""
default rw_visit_narration = ""
default rw_visit_fact = ""
default rw_visit_track = ""
default rw_visit_icon = ""
default rw_visit_action = ""
default rw_visit_value = None

screen rw_home_conversation():
    modal True
    style_prefix "rw"
    default entry_scroll=ui.adjustment(ranged=rw_scroll_end)
    key rw_text_guard action NullAction()
    use rw_top
    $ compact=friends[partner]["kit"]==0
    $ width=876 if compact else 1490
    frame:
        xcenter (1406 if compact else 960)
        yanchor 1.0
        ypos 1028
        xsize width
        padding (40,31)
        background Transform(milk,alpha=.96)
        vbox:
            spacing 15
            fixed:
                xysize (width-80,62)
                text friends[partner]["name"] color rose font rw_bold yalign .5 size 34
                hbox:
                    xalign 1.0
                    yalign .5
                    spacing 13
                    textbutton "함께하기" id "visit_together" background rw_mint text_color sea text_hover_color "#fff" text_size 26 padding (28,12) action Return(("together",None))
                    textbutton "배웅하기" id "visit_finish" background light hover_background rw_mint text_color ink text_size 26 padding (28,12) action Return(False)
            if rw_visit_narration:
                hbox:
                    spacing 16
                    if rw_visit_icon:
                        add rw_visit_icon xysize (76,76) yalign .5
                    text rw_visit_narration size 27 color sea yalign .5 xmaximum (width-178) substitute False
            if body:
                text body size (32 if compact else 35) xmaximum (width-80) line_spacing 5 substitute False
            add Solid("#ebbfc9") xysize (width-80,2)
            hbox:
                spacing 17
                frame:
                    padding (22,18)
                    background light
                    xysize (width-277,124)
                    viewport:
                        yadjustment entry_scroll
                        mousewheel True
                        input id "visit_input" value VariableInputValue("typed",returnable=True) length 110 size 31 line_spacing 5 color rw_navy layout "greedy" xmaximum (width-325) exclude "{}[]\\"
                textbutton "말하기" id "visit_send" xysize (180,90) yalign .5 style "rw_primary" sensitive bool(typed.strip()) action Return(typed)
    key "K_RETURN" action (Return(typed) if typed.strip() else NullAction())
    key "K_KP_ENTER" action (Return(typed) if typed.strip() else NullAction())
    key "game_menu" action Return(False)

screen rw_visit_options(section):
    modal True
    style_prefix "rw"
    key "game_menu" action Return(None)
    key rw_text_guard action NullAction()
    add Solid("#25153155")
    frame:
        xcenter 1490
        ycenter 524
        xsize 682
        padding (39,36)
        background milk
        vbox:
            spacing 23
            fixed:
                xysize (604,66)
                hbox:
                    spacing 12
                    yalign .5
                    add "gui/rw/heart.svg" xysize (36,36) yalign .5
                    text {"together":"함께하기", "clothes":"옷 바꾸기", "music":"음악 듣기"}[section] font rw_bold size 37 yalign .5
                textbutton "닫기" id "visit_back" xalign 1.0 yalign .5 text_size 25 background light padding (25,8) action Return(None)
            if section=="together":
                grid 2 2:
                    spacing 14
                    for key_name,caption,picture in visits.ACTIVITIES:
                        button:
                            id ("visit_"+key_name)
                            xysize (295,133)
                            padding (0,0)
                            background light
                            hover_background rw_mint
                            action Return((key_name,None))
                            hbox:
                                align (.5,.5)
                                spacing 13
                                add picture xysize (77,77) yalign .5
                                text caption font rw_bold size 28 yalign .5
                add Solid("#ebbfc9") xysize (604,2)
                hbox:
                    spacing 12
                    for n,(caption,request) in enumerate(visits.GESTURES):
                        textbutton caption id ("visit_gesture_%d"%n) xysize (142,79) padding (0,0) text_size 27 background light action Return(("ask",request))
            elif section=="clothes":
                $ visitor=friends[partner]
                hbox:
                    spacing 16
                    for index in (2,3):
                        $ wearing=rw_home_outfit==index
                        button:
                            id ("visit_wear_%d"%index)
                            xysize (294,437)
                            padding (0,0)
                            background (rw_mint if wearing else light)
                            hover_background rw_mint
                            action Return(("clothes",index))
                            vbox:
                                align (.5,.5)
                                spacing 12
                                add Transform(rw_portrait(dict(visitor,casual=index),1,True),xysize=(258,310),fit="contain") xalign .5
                                text visits.outfit(visitor["kit"],index) size 30 font rw_bold xalign .5
                                text ("입고 있어요" if wearing else "이 옷으로") color (sea if wearing else rose) size 22 xalign .5
            else:
                for track_key,(label_text,_) in visits.TRACKS.items():
                    textbutton label_text id ("visit_track_"+track_key) xysize (604,86) background (rw_mint if track_key==rw_visit_track else light) action Return(("music",track_key))

label rw_home_visit:
    if not 0<=partner<len(friends) or not friends[partner].get("dating"):
        if night:
            jump rw_bedroom
        jump rw_city
    $ rw_clock_pause()
    $ rw_invitation=""
    $ phone_slot=-1
    $ place="living"
    $ scene_type="home_visit"
    $ friends[partner]=tension.met(friends[partner],day)
    $ rw_home_outfit=rw.casual_outfit(friends[partner])
    $ rw_visit_turns=[]
    $ rw_visit_pending=rw_visit_narration=rw_visit_icon=rw_visit_fact=rw_visit_track=""
    $ visible_cast=[partner]
    $ visited[place]=visited.get(place,0)+1
    $ male=body=typed=written=chat_note=""
    $ actor="F"
    $ rw_mood="미소"
    $ pos=0
    $ rw_reading_fast=False
    $ rw_last_accent=-10
    $ rw_music("밤" if night else "일상")
    $ rw_effect("초인종")
    $ rw_bond(partner,"주인공의 초대를 받아 거실에 놀러 왔다."+(" 오늘 같이 할 일은 "+rw_purpose+"." if rw_purpose else ""),0,"해결")
label rw_visit_turn:
    call rw_stage
    $ rw_effect(rw_pending_sound)
    $ rw_pending_sound=""
    call screen rw_home_conversation
    if _return is False:
        jump rw_see_off
    $ rw_hurt=False
    $ rw_visit_from_text=isinstance(_return,str)
    $ written=rw.filtered(_return or typed)[:110] if rw_visit_from_text else ""
    if rw_visit_from_text:
        if not written:
            jump rw_visit_turn
        $ rw_hurt=tension.hurt(written)
        $ rw_visit_request=visits.requested(written,friends[partner]["kit"],rw_home_outfit) if not rw_hurt and not life.needs_redirect(written) else None
        $ rw_visit_action,rw_visit_value=rw_visit_request or ("talk",None)
    else:
        $ rw_visit_action,rw_visit_value=_return
    if rw_visit_action=="together":
        call screen rw_visit_options("together")
        if not _return:
            jump rw_visit_turn
        $ rw_visit_action,rw_visit_value=_return
    if rw_visit_action in ("clothes","music") and rw_visit_value is None:
        call screen rw_visit_options(rw_visit_action)
        if not _return:
            jump rw_visit_turn
        $ rw_visit_action,rw_visit_value=_return
    if rw_visit_action=="ask":
        $ written=rw_display(rw_visit_value)
    if rw_visit_action=="gift":
        if not any(bag_items):
            $ renpy.notify("가방에 선물이 없어요.")
            jump rw_visit_turn
        call screen rw_present_picker
        if not isinstance(_return,int) or not 0<=_return<len(bag_items) or bag_items[_return]<1:
            jump rw_visit_turn
        $ rw_visit_value=_return
    if rw_visit_action=="game":
        call rw_ox_game(partner)
        $ rw_music(rw_visit_track or ("밤" if night else "일상"))
        if _return is None:
            jump rw_visit_turn
        $ rw_visit_value=int(_return)
    $ chat_note=reply=rw_mood=rw_visit_narration=rw_visit_icon=""
    $ rw_visit_bonus=0
    $ rw_visit_key="발견"
    $ rw_gesture=life.visit_gesture(friends[partner],written,day,rw_visit_turns,rw_visit_pending) if rw_visit_action in ("ask","talk") else None
    if rw_visit_action=="clothes":
        if rw_home_outfit==rw_visit_value:
            $ reply="지금 입고 있는 게 그 옷이야."
            $ rw_mood="장난"
        else:
            $ rw_home_outfit=rw_visit_value
            $ rw_visit_narration=visits.outfit(friends[partner]["kit"],rw_home_outfit)+" 차림으로 돌아왔다."
            $ rw_mood="미소"
            $ reply=rw_persona.style(friends[partner],"어때? 이 색도 나한테 잘 어울려?")
    elif rw_visit_action=="music":
        $ rw_visit_track=rw_visit_value
        $ rw_music(rw_visit_track)
        $ rw_visit_narration="둘이 나란히 앉아 음악을 들었다."
        $ rw_visit_icon="gui/gifts/headphones.svg"
        $ reply=rw_persona.style(friends[partner],visits.TRACKS[rw_visit_track][1])
        $ rw_mood="웃음" if rw_visit_track=="개그" else "미소"
        $ chat_note="거실에서 함께 들은 곡은 "+visits.TRACKS[rw_visit_track][0]+"."
    elif rw_visit_action=="gift":
        python:
            gift_id=rw_visit_value
            bag_items[gift_id]-=1
            rw_visit_narration=life.GIFTS[gift_id][0]+" 선물을 건넸다."
            rw_visit_icon=rw_gift_icons[gift_id]
            if friends[partner].get("favorite")==gift_id:
                friends[partner]=dict(friends[partner],favorite_known=True)
                reply=life.favorite_line(friends[partner])
                rw_mood="활짝"
            else:
                reply=life.gift_reply(gift_id,friends[partner])
                rw_mood="기쁨"
            chat_note="거실에서 "+life.GIFTS[gift_id][0]+" 선물을 받았다."
            rw_visit_bonus=life.gift_bond(friends[partner],gift_id)
            rw_effect("발견")
    elif rw_visit_action=="game":
        python:
            rw_visit_narration="오X워치  ·  %s 대 %s  %s"%(ox_team_points,ox_enemy_points,ox_result)
            rw_visit_icon="gui/gifts/pad.svg"
            rw_mood="활짝" if ox_result=="승리" else "장난"
            reply=life.play_line(friends[partner],rw_visit_value)
            chat_note="거실에서 함께 오X워치를 했다. "+ox_result+" · "+ox_role+" 역할."
            rw_visit_key="활동"
            rw_visit_bonus=int(ox_result=="승리" and friends[partner].get("ox_day")!=day)
            if rw_visit_bonus:
                friends[partner]=dict(friends[partner],ox_day=day)
    elif rw_hurt:
        $ rw_gesture=None
        $ reply=tension.hurt_reply(friends[partner],day)
    elif rw_gesture:
        $ rw_mood,reply,rw_visit_narration,chat_note,rw_visit_pending=rw_gesture
    elif rw.connected() and not life.needs_redirect(written):
        $ rw_visit_scene=visits.scene(friends[partner]["kit"],rw_home_outfit,rw_purpose,rw_visit_track,rw_visit_fact)
        call rw_work(life.short_request(friends[partner],hero,day,"주인공 집 거실",rw_visit_scene,written,rw_context(),False,plan if plan and plan["slot"]==partner else None,visit=rw_visit_turns),"story")
        if not _return[0]:
            $ renpy.notify(_return[1])
            jump rw_visit_turn
        python:
            try:
                rw_hurt=tension.hurt(written,_return[1])
                reply_actor,spoken=rw.acting.reply(tension.clean_signal(_return[1]))
                reply,chat_note=life.conversation_reply(spoken,friends[partner],written,False,day,hero,visit=rw_visit_turns,wounded=rw_hurt)
                if reply in spoken:
                    rw_mood=reply_actor.partition(":")[2]
                spoken=""
            except ValueError as problem:
                renpy.notify(str(problem))
        if not reply:
            jump rw_visit_turn
    else:
        $ rw_mood,reply=life.visit_reply(friends[partner],written,day,visit=rw_visit_turns,intent=rw_purpose)
    python:
        contact_name=friends[partner]["name"]
        if not rw_gesture:
            rw_visit_pending=""
        if written:
            CH_hero.add_history("adv",hero,written,rw_contact=contact_name)
            if rw_visit_from_text:
                reply,rw_mood,rw_visit_bonus,chat_note=rw_personal_turn(partner,written,reply,rw_mood,rw_visit_bonus,chat_note,rw_hurt)
                if rw_hurt:
                    rw_visit_key="관계"
            rw_visit_turns=rw_visit_turns+[(True,written)]
            if rw.agents.told_origin(written):
                friends[partner]=dict(friends[partner],knows_origin=True)
        if rw_visit_narration:
            CH_narrator.add_history("adv",None,rw_visit_narration,rw_contact=contact_name)
            rw_visit_fact=chat_note or rw_visit_narration
        CH_friend.add_history("adv",contact_name,reply,rw_contact=contact_name)
        rw_visit_turns=(rw_visit_turns+[(False,reply)])[-4:]
        if chat_note:
            rw_bond(partner,chat_note,rw_visit_bonus,rw_visit_key)
        body=reply
        if rw_visit_from_text:
            typed=""
        written=chat_note=""
        pos+=1
        renpy.block_rollback()
    jump rw_visit_turn

label rw_see_off:
    call rw_exit_cast
    $ rw_home_outfit=False
    $ rw_purpose=""
    $ rw_evening_out=False
    $ visible_cast=[]
    $ rw_visit_turns=[]
    $ rw_visit_pending=rw_visit_narration=rw_visit_icon=rw_visit_fact=rw_visit_track=""
    $ rw_music("밤" if night else "일상")
    $ body=typed=written=reply=rw_mood=""
    $ rw_bond(partner,"거실에서 둘이 시간을 보낸 뒤 현관에서 배웅했다.",0)
    $ scene_type="end"
    if night:
        $ place="bedroom"
        call rw_set_scene(place,True)
        jump rw_bedroom
    $ used_social=True
    jump rw_activity
