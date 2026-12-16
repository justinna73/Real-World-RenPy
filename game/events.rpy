# Generated story pages and in-scene interruptions are separate. A gift or
# player line must not consume the remaining length of a paid story.
default rw_event_prompted=False
default rw_event_gifted=False
default rw_out_ai=False
default rw_after_ai=False
default rw_after_lines=[]
default rw_after_start=0
default rw_class_ai=False
default rw_class_slots=None
default rw_extra_aliases={}
default rw_class_queue=[]
default rw_school_options=[]
default rw_class_goal=1500
default rw_intro_index=0
default rw_suggestions=[]
default rw_encounter_log=[]
default rw_purpose=""
default rw_evening_out=False
default rw_inserted=0
default rw_story_token=""
default rw_story_offset=0

init python:
    def rw_generated():
        return scene_type=="ai" or (scene_type=="end" and rw_after_ai) or (scene_type=="out" and rw_out_ai) or (scene_type=="school" and rw_class_ai)

    def rw_needed():
        if scene_type=="school":
            return classroom.minimum(rw_class_slots)
        if scene_type in ("out","end"):
            return rw.OUTING_HALF-100 if chat_note else rw.OUTING_HALF
        return rw.STORY_LENGTH-150 if chat_note else rw.STORY_LENGTH

    def rw_target_contact():
        return partner if partner in visible_cast else visible_cast[0]

    def rw_first_note(index):
        import rw_arrival
        return rw_arrival.first_note(place,index,fitness)

    def rw_first_script(person,index=None):
        import rw_arrival
        return rw_arrival.encounter(place,hero,person,rw_intro_index if index is None else index,fitness)

    def rw_group_names():
        if scene_type=="school" and len(rw_class_slots or ())>1:
            return tuple(friends[i]["name"] for i in rw_class_slots)
        return ()

    def rw_school_recall():
        heard=classroom.witnessed(rows,rw_class_slots or (),friends)
        private_topic=classroom.hook_for(friends,rw_class_slots,day)
        for index in school_meet.due(friends,day):
            if index in heard:
                friends[index]=school_meet.fulfill(friends[index],day)
        fact=chat_note
        if private_topic and not fact:
            fact="등교 후 둘이 따로 이야기를 나눴다."
        if not fact and not rw_class_ai and any(rw.book.visit(friends[i]) for i in heard):
            import rw_club_scene
            fact=rw_club_scene.fact(day,friends,heard,last_episode)
        if not fact:
            fact=next((line[2][:68] for line in reversed(rows) if line[1].partition(":")[0]=="N"),"")
        if fact and heard:
            for index in heard:
                p=dict(friends[index],campus_pending=False)
                friends[index]=rw.remember(p,day,"교내·"+fact,0,chat_key if rw_class_ai else "")
            rw_note(chat_key if chat_note else "활동",rw.book.audience(friends,heard),fact,story_fact=True)
        elif fact and not rw_class_slots:
            rw_note("활동",hero,"학교에서 "+fact)
        rw_sync()

    def rw_pick_endings():
        import rw_choices
        import rw_arrival
        suggestions=list(rw_suggestions)
        if rw_first_meet and not rw_after_ai:
            suggestions=rw_arrival.first_endings(place,rw_intro_index-1,fitness)+suggestions
        pairs=rw_choices.endings(place,rw_encounter_log,friends[partner],day,rw_first_meet,date_event,suggestions,intent=rw_purpose)
        return pairs,rw_regular_options(pairs)

    def rw_regular_options(pairs):
        options=[(str(i),pair[0]) for i,pair in enumerate(pairs[:3])]
        if rw_ready(partner,True):
            options.append(("love","좋아해. 우리 오늘부터 사귈래?"))
        return options

    def rw_finish_outing(choice):
        import rw_choices
        p=friends[partner]
        if choice=="love" and rw_ready(partner,True):
            friends[partner]=dict(tension.choice(p,day,"love"),dating=True)
            rw_outing_reward("서로 좋아하는 마음을 확인하고 오늘부터 사귀기로 했다.",3)
            return [(place,actor,line) for actor,line in rw_choices.confession(p)]
        # Pre-update saves can contain simple pairs, or return an obsolete key.
        # They already received their meeting reward before the menu opened.
        item=rw_pairs[int(choice) if str(choice).isdigit() and int(choice)<len(rw_pairs) else 0]
        if len(item)==2:
            caption,answer=item
            rw_outing_reward("마지막에 나눈 이야기 · "+caption[:55],0)
            return [(place,"P",caption),(place,"F",answer)]
        caption,tone,ending,memory=item
        friends[partner]=tension.choice(p,day,tone)
        rw_outing_reward(memory,rw_choices.gain(tone,date_event,rw_location_bonus(place)))
        return [(place,"P",caption)]+[(place,actor,text) for actor,text in ending]

    def rw_insert_lines(items):
        global rw_inserted
        lines=[(place,who,text) for who,text in items]
        rows[pos+1:pos+1]=lines
        rw_inserted+=sum(rw.count(entry[2]) for entry in lines)

    def rw_event_request(initial):
        if scene_type=="end":
            return rw.continuation(friends[partner],hero,day,rw.PLACES[place],rw_context(),
                                   rw_voice.profile(study,fitness,money)[2],rw_fork_tail,rows,rw_after_lines)+scenery.direction(place)+purpose.direction(place,rw_purpose)
        setting=rw_date_text()+(" 저녁" if scene_type=="out" and rw_evening_out else " 여름방학" if days.summer(day) else " 휴일" if rw_weekend() else " 방과 후")
        if initial:
            scene=setting+" · "+event_note+" · "+" ".join(line[2] for line in rows[:3])[:82]
            if scene_type=="out" and rw_first_meet:
                scene=setting+" · 여기서 처음 마주쳤고 서로 이름을 모른다."
            part=""
        else:
            scene=setting+" · "+body
            part=" ".join(line[2] for line in rows[-5:])
        if scene_type=="school":
            return classroom.request(day,hero,friends,rw_class_slots,last_episode,rw_context(),
                                     rw_voice.profile(study,fitness,money)[2],part,
                                     rw_class_goal if initial else classroom.remaining(rw_class_slots,rw_class_goal,rw_total),plan)
        kind="직접" if scene_type=="ai" else "첫만남" if rw_first_meet else "데이트" if date_event else "외출"
        target=rw.OUTING_HALF if scene_type=="out" else rw.STORY_LENGTH
        text=rw.prompt(friends[partner],hero,day,rw.PLACES[place],scene,
                       written if scene_type=="ai" else "",part,target if initial else target-rw_total,
                       rw_context(),rw_voice.profile(study,fitness,money)[2],kind)
        if scene_type=="out":
            import rw_arrival
            if rw_first_meet:
                text+="\n"+rw_arrival.encounter_prompt(place,rw_intro_index-1,fitness)
            else:
                text+="\n"+("두 사람은 오늘 약속하고 나온 데이트 중이다." if date_event else "오늘 만나기로 약속했다." if rw_purpose else "두 사람이 이 장소에서 우연히 만났다.")
            text+=rw_arrival.INSTRUCTIONS+scenery.direction(place)+purpose.direction(place,rw_purpose)
        return text

    def rw_story_ready():
        return True if rw.story_chunk(rw_story_token,rw_story_offset) is not None else None

    def rw_story_close():
        global rw_story_token,rw_story_offset
        rw.stop_story()
        rw_story_token=""
        rw_story_offset=0

    def rw_receive(initial):
        global rw_story_token,rw_story_offset,chat_note,chat_key
        packet=rw.story_chunk(rw_story_token,rw_story_offset)
        if packet is None:
            return "wait"
        ok,raw,rw_story_offset,done=packet
        if done:
            rw_story_token=""
        if not ok:
            renpy.notify(raw)
            return "failed"
        # A game invite from the model is not an in-world booking. Discard
        # stray invitations and their suggested choices before displaying them.
        raw="\n".join(line for line in raw.splitlines() if life.story_line_ok(line,written))
        if scene_type=="out":
            import rw_arrival
            for branch in rw_arrival.endings(raw,friends[partner],hero):
                rw_suggestions[:]=[x for x in rw_suggestions if len(x)==4 and x[1]!=branch[1] and x[0]!=branch[0]]
                rw_suggestions.append(branch)
        accepted=rw_accept_page(raw,initial)
        if not accepted:
            # Classroom summaries, including chunks containing only memory,
            # must go through the same role and grade checks as their dialogue.
            for line in (() if scene_type=="school" else raw.splitlines()):
                if line.strip("* ").startswith(("기억:","기억：")):
                    key,_,note=line.strip("* ")[3:].strip().partition("|")
                    if note:
                        chat_key=key if key in rw.KEYS else "관계"
                        chat_note=rw.filtered(rw.acting.split("",note)[1])[:120]
            if done and initial:
                renpy.notify("이야기를 읽지 못해 준비된 장면으로 넘어갑니다.")
                return "failed"
            return "done" if done else "wait"
        return "ok"

    def rw_accept_page(raw,initial):
        global rows,rw_total,chat_note,chat_key
        try:
            before=() if initial else rows
            if scene_type=="school":
                page,total,summary=classroom.parse(raw,rw_class_slots,before,cast=friends,hero=hero,
                    aliases=rw_extra_aliases,allow_extras=not classroom.hook_for(friends,rw_class_slots,day))
            else:
                target=rw.OUTING_HALF if scene_type in ("out","end") else rw.STORY_LENGTH
                page,total,summary=rw.parse(raw,place,before,target+rw_inserted,fragment=True,speaker=friends[partner]["name"],profile=friends[partner])
        except ValueError:
            return False
        if summary:
            kind,sep,note=summary.partition("|")
            chat_key=kind if kind in rw.KEYS and sep else "관계"
            chat_note=(note if sep else summary)[:120]
        if len(page)<=len(before):
            return False
        rows=page
        rw_total=total-rw_inserted
        return True

label rw_read_stream(initial=False):
    while True:
        if not rw_story_ready():
            call screen rw_loading(True)
            if not _return:
                $ rw_story_close()
                return "failed"
        $ rw_packet=rw_receive(initial)
        if rw_packet!="wait":
            return rw_packet

screen rw_end_card():
    modal True
    style_prefix "rw"
    add Solid("#2f172d99")
    frame:
        align (.5,.5)
        xysize (1150,735)
        padding (86,60)
        background milk
        vbox:
            xfill True
            spacing 27
            add "gui/rw/wave.svg" zoom .7 xalign .5
            text "서울 하늘고등학교   ·   1학년 3반" xalign .5 font rw_bold color rose size 28
            text "여름방학의 마지막 밤" xalign .5 font rw_bold size 61
            text (rw_date_text(1)+"   —   "+rw_date_text(days.LAST_DAY)) xalign .5 size 29 color "#885063"
            add Solid("#efd4dc") xysize (978,2)
            hbox:
                xalign .5
                spacing 50
                for k,stat in enumerate(("공부 "+str(study),"체력 "+str(fitness),format(money,",")+"원")):
                    hbox:
                        spacing 16
                        add rw_stat_icons[k] xysize (54,54)
                        text stat yalign .5 size 32 font rw_bold
            $ together="  ·  ".join(p["name"] for p in friends if p.get("dating"))
            text (("함께한 연인    "+together) if together else "나만의 서울 생활, 첫 학기를 마쳤다.") xalign .5 color sea font rw_bold size 31
            null height 16
            textbutton "처음 화면으로" id "rw_end" xalign .5 xysize (430,87) style "rw_primary" action Return(True)
