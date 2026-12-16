label start:
    $ rw_read_version=1
    $ rw_music("일상")
    call rw_set_scene("living",False)
    $ typed=""
    call screen rw_prompt("이름을 알려 주세요","서울 하늘고 1학년 3반   /   열 글자까지 입력할 수 있어요.",10,False)
    $ hero=rw.clean(_return or typed)[:10] or ("Hangyeol" if rw_locale.english() else "한결")
    $ friends=[rw_ox.ensure(life.jiwoo())]
    python:
        rw_note("시작","전체",hero+"는 제천에서 서울 하늘고 1학년 3반으로 진학했다. 부모님은 제천에서 안경점을 운영하고, 이모 집 근처의 부모님 소유 원룸에 혼자 산다.")
        rw_sync()
        with renpy.file("en_first_day.txt" if rw_locale.english() else "first_day.txt") as src:
            rows=rw.opening(src.read().decode("utf-8-sig"),friends,hero)
        del src
    $ scene_type="intro"
    jump rw_begin

label rw_begin:
    $ rw_last_accent=-10
    if scene_type!="aside":
        $ rw_event_prompted=False
        $ rw_event_gifted=False
        $ rw_inserted=0
    $ rw_reading_fast=False
    $ pos=0
    $ checkpoint=0
    $ unlocked=False
    $ rw_total=sum(rw.count(line[2]) for line in rows)
    $ previous=""
label rw_read_page:
    if scene_type in ("out","end") and rows[pos][0] in extra.PLACES:
        python:
            rw_local_cut=scenery.local_cut(rows[pos][0],rw_purpose,pos) if scene_type=="out" and not rw_generated() else None
            if rw_local_cut:
                next_view,interlude=rw_local_cut
            else:
                next_view=scenery.step(rows[pos][0],scene_type,pos,max(20,len(rows)) if rw_story_token else len(rows),rows[pos][2],rw_view,rw_first_meet)
                interlude="" if rw_generated() else scenery.transition(rows[pos][0],next_view)
            if next_view>rw_view:
                rw_view=next_view
                if interlude:
                    rows.insert(pos,(rows[pos][0],"N",interlude))
    $ place, actor, body=rows[pos][:3]
    # Also clean older, already queued lines before staging and logging them.
    $ actor,body=rw.acting.split(actor,body,known=[hero]+[p["name"] for p in friends])
    $ actor, rw_separator, rw_mood=actor.partition(":")
    if not body:
        $ body="…"
    $ track, rw_pending_sound=rw_cue(rows[pos])
    $ rw_music(track)
    if actor.startswith("M"):
        $ male=actor[1:]
        $ visible_cast=[]
    elif actor in ("F","0","1","2"):
        $ male=""
        if scene_type=="school" and rw_class_slots:
            if actor!="F":
                $ partner=rw_role()
            $ visible_cast=classroom.entered(rows,pos,rw_class_slots)
            if partner not in visible_cast:
                $ visible_cast.append(partner)
        else:
            $ visible_cast=[rw_role()]
    elif actor in ("N","P") and rw_mood in rw.FACES and rw_directed() and scene_type!="school":
        $ male=""
        $ visible_cast=[partner]
    elif place!=previous or body.startswith(("아버지는 내 뒷머리","Dad ruffles my hair")):
        $ male=""
    if actor=="F" and rw_mood=="선물":
        $ friends[partner]=dict(friends[partner],favorite_known=True)
        $ rw_mood="미소"
        $ rw_sync()
    if scene_type=="intro":
        if actor in ("0","1","2"):
            $ partner=int(actor)
            if partner==0 and not friends[0]["events"]:
                $ rw_bond(0,"첫 등굣길에 만났다.",0,"만남")
            $ visible_cast=[partner]
        if place=="classroom" and previous!=place:
            $ rw_bond(0,"같은 반 짝이 되었다.",0)
        if body.startswith(("지우가 계단을 뛰어","Jiwoo runs down the stairs")):
            $ visible_cast=[]
    $ rw_stage_presence()
    $ previous=place
    $ checkpoint+=rw.count(body)
    $ renpy.block_rollback()
label rw_display:
    if rw_reading_fast=="seen" and not rw_can_skip():
        $ rw_reading_fast=False
    call rw_stage
    if not rw_reading_fast:
        $ rw_effect(rw_pending_sound)
    $ rw_pending_sound=""
    $ rw_direct=False
    $ rw_say_line()
    if rw_direct=="gift":
        $ rw_reading_fast=False
        jump rw_hand_present
label rw_next:
    $ rw_finish_line()
    $ pos+=1
    if pos<len(rows):
        jump rw_read_page
    if scene_type=="fork":
        jump rw_fork_more
    if rw_generated() and rw_story_token and rw_reading_fast!="all":
        if not rw.story_alive(rw_story_token):
            $ rw_story_close()
            if rw_total<rw_needed():
                call screen rw_choose("이야기를 이어 받을까요?",[(True,"이어 받기"),(False,"다음 장면으로")],"저장 전에 받던 응답이 끊어졌어요.")
                if not _return:
                    jump rw_scene_complete
        else:
            $ rw_reading_fast=False
            call rw_read_stream
            if _return=="ok":
                jump rw_read_page
            if _return=="failed" and rw_total<rw_needed():
                jump rw_interrupted
    if rw_generated() and rw_total<rw_needed() and rw_reading_fast!="all":
        $ rw_reading_fast=False
        jump rw_extend
label rw_scene_complete:
    if rw_generated():
        $ rw_story_close()
    if scene_type!="end":
        $ rw_reading_fast=False
    if scene_type=="ai":
        if chat_note or rw_total>=rw_needed():
            $ rw_bond(partner,chat_note or "학교생활 이야기를 나눴다.",int(not rw_story_hurt and rw_total>=rw_needed()),chat_key,story_fact=True)
        jump rw_resumed
    if scene_type=="school":
        $ rw_school_options=school_beats.choices(friends[rw_class_slots[0]],classroom.hook_for(friends,rw_class_slots,day)) if rw_class_slots else []
        if rw_school_options:
            $ partner=rw_class_slots[0]
            $ visible_cast=[partner]
            $ male=""
            call rw_stage
            call screen rw_choose("뭐라고 할까?",rw_school_options)
            $ rw_resolution,rw_fact,rw_tone=school_beats.resolve(friends[partner],classroom.hook_for(friends,rw_class_slots,day),_return)
            $ friends[partner]=tension.choice(friends[partner],day,rw_tone)
            $ rw_bond(partner,rw_fact,{"다가가기":1,"밀어내기":-1}.get(rw_tone,0))
            $ rw_school_options=[]
            $ rw_school_recall()
            $ rw_class_ai=False
            $ chat_note=rw_fact=""
            $ rows=rw_resolution
            $ rw_resolution=[]
            $ scene_type="reconciled"
            jump rw_begin
        $ rw_school_recall()
        $ rw_class_ai=False
        $ chat_note=""
    if scene_type=="out" and not rw_encounter_log:
        $ rw_encounter_log=list(rows)
    if scene_type=="out" and rw_out_ai:
        if chat_note:
            $ rw_bond(partner,chat_note,0,chat_key,story_fact=True)
        $ rw_out_ai=False
        $ chat_note=written=""
        if date_event and not rw_purpose and not friends[partner].get("favorite_known"):
            $ friends[partner]=dict(friends[partner],favorite_known=True)
            $ rows=[(place,"F:미소",life.favorite_line(friends[partner]))]
            $ pos=0
            $ rw_event_gifted=rw_event_prompted=True
            jump rw_read_page
    if scene_type=="confront":
        call screen rw_choose("어떻게 대답할까?",rw_confront_options)
        $ friends[partner],rows,rw_private_fact=tension.resolve(friends[partner],day,_return)
        $ rw_bond(partner,rw_private_fact,0)
        $ rw_confront_options=[]
        $ rw_private_fact=""
        $ scene_type="reconciled"
        jump rw_begin
    if scene_type=="aside":
        jump rw_resumed
    $ unlocked=True
    call rw_exit_cast
    $ visible_cast=[]
    $ rows=[]
    $ male=""
    if scene_type=="ending":
        call screen rw_end_card
        return
    if scene_type=="morning":
        if not rw_weekend():
            jump rw_school_day
        jump rw_city
    if scene_type in ("school","reconciled") and rw_class_queue:
        jump rw_class_session
    if scene_type=="school":
        $ rw_visitor=tension.school(friends,day)
        if rw_visitor is not None:
            $ partner=rw_visitor
            $ rows,rw_confront_options=tension.encounter(friends[partner],day)
            $ scene_type="confront"
            jump rw_begin
        jump rw_city
    if scene_type=="reconciled":
        jump rw_city
    if scene_type=="intro":
        $ rw_bond(0,"오X워치 이야기를 했다. 지우는 2부터 지원가, 주인공은 2의 3시즌부터 돌격. 귀갓길 지도를 받고 RINE을 교환했다.",0,"만남")
        jump rw_city
    if scene_type=="local":
        $ used_social=True
        $ rw_note("활동",hero,rw.PLACES[place]+"에 다녀왔다.")
        $ rw_sync()
        jump rw_activity
    if scene_type=="end":
        if rw_after_ai and chat_note:
            $ rw_bond(partner,chat_note,0,chat_key,story_fact=True)
        $ rw_after_ai=False
        $ rw_after_lines=[]
        $ rw_fork_tail=chat_note=""
        if rw_date_result is not None:
            call rw_date_closing
        $ rw_reading_fast=False
        jump rw_activity
    $ used_social=True
    if date_event:
        $ friends[partner]=dict(tension.met(friends[partner],day),dates=friends[partner].get("dates",0)+1)
        $ plan=None
    if rw_first_meet and any(line[1].partition(":")[0]=="P" and ("Jecheon" in line[2] or "제천에서" in line[2] and ("서울로" in line[2] or "왔" in line[2])) for line in rw_encounter_log):
        $ friends[partner]=dict(friends[partner],knows_origin=True)
    $ rw_bond(partner,event_note,int(date_event and friends[partner]["dates"]==1),"해결" if date_event else "만남")
    $ rw_pairs,opts=rw_pick_endings()
    $ rw_fork_tail=rw_fork_context(rw_encounter_log)
    $ rw_encounter_log=[]
    $ visible_cast=[partner]
    call rw_stage
label rw_final_answer:
    $ opts=rw_regular_options(rw_pairs)
    call screen rw_choose("뭐라고 할까?",opts)
    $ rows=rw_finish_outing(_return)
    $ rw_after_ai=rw_after_ai and rw.connected()
    $ rw_after_lines=[]
    $ rw_pairs=[]
    $ opts=[]
    $ rw_suggestions=[]
    $ written=chat_note=""
    $ scene_type="end"
    if rw_after_ai:
        $ rw_after_start=len(rows) if _return=="love" else min(2,len(rows))
        $ rw_after_lines=rows[rw_after_start:]
        $ rows=rows[:rw_after_start]
        $ rw_inserted=rw_story_offset=0
        $ rw_paid_round=1
        $ chat_key="관계"
        $ rw_story_token=rw.start_story(rw_event_request(True))
    jump rw_begin

# Jobs live in rw.py, never in save files. A cancelled wait invalidates the job.
label rw_work(job_text, channel):
    $ rw.start_job(job_text)
    if channel=="rine":
        call screen rw_phone("wait")
    else:
        call screen rw_loading
    $ answer=rw.take()
    if not answer:
        return (False,"전송을 중단했어요.")
    return answer

label rw_hand_present:
    if not visible_cast or rw_event_gifted:
        jump rw_display
    call screen rw_present_picker
    if not isinstance(_return,int) or _return<0 or _return>=len(bag_items) or not bag_items[_return]:
        jump rw_display
    $ gift_id=_return
    $ partner=rw_target_contact()
    $ gift_name=life.GIFTS[gift_id][0]
    $ gift_actor="F:미소"
    $ rw_favorite=friends[partner].get("favorite")==gift_id
    $ gift_reaction=life.favorite_line(friends[partner]) if rw_favorite else life.gift_reply(gift_id,friends[partner])
    $ gift_fact=gift_name+" 선물을 받았다."
    if rw.connected():
        call rw_work(life.short_request(friends[partner],hero,day,rw.PLACES[place],body,"이거 너한테 주고 싶었어. "+gift_name+"이야.",rw_context(),False,plan if plan and plan["slot"]==partner else None,rw_group_names())+"\n선물을 지금 직접 받았다. 취향과 말투에 맞는 반응을 한마디로 한다."+(" 가장 좋아하는 선물이다." if rw_favorite else "")+rw.acting.SHORT,"story")
        if not _return[0]:
            $ renpy.notify(_return[1])
            jump rw_display
        python:
            try:
                gift_actor,spoken=rw.acting.reply(_return[1])
                gift_reaction,gift_thought=life.conversation_reply(spoken,friends[partner],gift_name,False,day,hero,gift_reaction)
                spoken=""
                gift_fact+=(" "+gift_thought if gift_thought else "")
            except ValueError:
                pass
            answer=None
    $ bag_items[gift_id]-=1
    $ rw_event_gifted=True
    if rw_favorite:
        $ friends[partner]=dict(friends[partner],favorite_known=True)
    $ rw_bond(partner,gift_fact,life.gift_bond(friends[partner],gift_id),"발견")
    $ rw_effect("발견")
    $ rw_insert_lines([("N","선물을 건넸다.  ·  "+gift_name),(gift_actor,gift_reaction)])
    jump rw_next

label rw_talk:
    $ typed=""
    $ previous_branch=(written,chat_note,chat_key) if rw_generated() else None
label rw_write:
    call screen rw_compose
    if not _return or not rw.clean(_return):
        if previous_branch:
            $ written,chat_note,chat_key=previous_branch
            $ previous_branch=None
        jump rw_display
    $ written=rw.filtered(_return)[:110]
    $ partner=rw_target_contact()
    $ chat_key="관계"
    $ chat_note=""
    $ reply_actor="F"
    $ rw_story_hurt=tension.hurt(written)
    $ paid=rw.connected()
    if rw_story_hurt:
        $ reply=tension.hurt_reply(friends[partner],day)
        $ paid=False
    elif life.ask_gift(written):
        $ reply=life.favorite_line(friends[partner])
        $ friends[partner]=dict(friends[partner],favorite_known=True)
        $ paid=False
        $ rw_sync()
    elif paid:
        call rw_work(life.short_request(friends[partner],hero,day,rw.PLACES[place],body,written,rw_context(),False,plan if plan and plan["slot"]==partner else None,rw_group_names())+rw.acting.SHORT,"story")
        if not _return[0]:
            $ renpy.notify(_return[1])
            jump rw_write
        python:
            try:
                rw_story_hurt=tension.hurt(written,_return[1])
                reply_actor,spoken=rw.acting.reply(tension.clean_signal(_return[1]))
                reply,chat_note=life.conversation_reply(spoken,friends[partner],written,False,day,hero,wounded=rw_story_hurt)
                spoken=""
                answer=None
            except ValueError as problem:
                reply=""
                renpy.notify(str(problem))
        if not reply:
            jump rw_write
    else:
        $ reply=life.offline(friends[partner],written,False,day)
    if rw_story_hurt:
        $ reply,rw_direct_mood,rw_cost,chat_note=rw_personal_turn(partner,written,reply,reply_actor.partition(":")[2],0,chat_note,True)
        $ reply_actor="F:"+rw_direct_mood
        if rw_cost:
            $ rw_bond(partner,chat_note,rw_cost)
        $ chat_note=""
    if rw_generated():
        $ rw_event_prompted=True
        $ rw_insert_lines([("P",written),(reply_actor,reply)])
        if chat_note:
            $ rw_bond(partner,chat_note,0,chat_key)
        $ written,chat_note,chat_key=previous_branch
        $ previous_branch=None
        $ typed=""
        jump rw_next
    $ CH_hero.add_history("adv",hero,written,rw_contact=friends[partner]["name"])
    if scene_type not in ("ai","aside"):
        $ rw_resume=(rows,pos,scene_type,checkpoint,rw_total,previous,track)
    $ previous_branch=None
    $ scene_type="ai" if paid else "aside"
    $ rw_paid_round=1
    $ rows=[(place,reply_actor,reply)]
    $ typed=""
    if paid:
        call screen rw_personal_intro
    jump rw_begin

label rw_extend:
    if not rw.connected() or rw_paid_round>=4:
        jump rw_interrupted
    $ rw_paid_round+=1
    $ rw_story_offset=0
    $ rw_suggestions=[]
    $ rw_story_token=rw.start_story(rw_event_request(False))
    call rw_read_stream
    if _return=="ok":
        jump rw_read_page
    if _return=="done" and rw_paid_round<4:
        jump rw_extend
label rw_interrupted:
    $ rw_story_close()
    if scene_type=="end" and rw_after_ai and len(rows)==rw_after_start:
        $ rw_after_ai=False
        if rw_after_lines:
            $ rows.extend(rw_after_lines)
            jump rw_read_page
        jump rw_scene_complete
    $ rw_recovery=[]
    if rw.connected():
        $ rw_recovery.append(("retry","이어 받기"))
    if scene_type=="out" and rw_first_meet:
        $ rw_recovery.append(("local","준비된 첫 만남을 처음부터 읽기"))
    call screen rw_choose("이야기를 다 받지 못했어요.",rw_recovery+[("skip","다음 장면으로")])
    if _return=="retry":
        $ rw_paid_round=0
        jump rw_extend
    if _return=="local":
        $ rw_out_ai=rw_after_ai=False
        $ chat_note=""
        $ rw_suggestions=[]
        $ rw_view=1
        $ rows=rw_first_script(friends[partner],rw_intro_index-1)
        $ event_note=rw_first_note(rw_intro_index-1)
        $ rw_total=sum(rw.count(line[2]) for line in rows)
        $ checkpoint=pos=0
        jump rw_read_page
    jump rw_scene_complete
label rw_resumed:
    $ rw_reading_fast=False
    $ rows,pos,scene_type,checkpoint,rw_total,previous,track=rw_resume
    $ rw_resume=None
    $ written=chat_note=""
    $ rw_music(track)
    jump rw_next

label rw_city:
    $ rw_purpose=""
    $ rw_evening_out=False
    $ night=False
    $ male=""
    $ rw_music("일상")
    if used_social:
        jump rw_activity
    call rw_set_scene("map",False)
    if not daily_roll or set(daily_roll)!=set(rw_spots()):
        $ daily_roll=contacts.roll(renpy.random,rw_spots(),len(friends))
    if plan and plan["day"]==day:
        $ contacts.move(daily_roll,plan["slot"],plan["place"])
    call screen rw_map
    $ dest=_return
    if dest in ("phone","apps"):
        $ phone_slot=-1
        $ typed=phone_error=""
        if dest=="apps":
            jump rw_apps_menu
        jump rw_inbox
    if dest=="gift":
        jump rw_shop
    if plan and plan["day"]==day:
        if dest!=plan["place"]:
            call screen rw_choose("먼저 잡은 약속이 있어요.",[(False,"지도로 돌아가기"),(True,"약속을 취소하고 이동")],friends[plan["slot"]]["name"]+"   /   "+rw.PLACES[plan["place"]])
            if not _return:
                jump rw_city
            $ friends[plan["slot"]]=tension.cancelled(friends[plan["slot"]],day)
            $ rw_bond(plan["slot"],"오늘 약속을 취소했다.",-1,"해결")
            $ plan=None
        else:
            if dest=="living":
                $ partner=plan["slot"]
                $ rw_purpose=rw_plans.meeting_purpose(plan,friends[partner])
                $ rw_evening_out=rw_plans.evening(plan)
                $ plan=None
                jump rw_home_visit
            $ rw_evening_out=rw_plans.evening(plan)
            $ rw_purpose=rw_plans.meeting_purpose(plan,friends[plan["slot"]])
            if plan.get("date",True):
                jump rw_date
            $ partner=plan["slot"]
            $ place=dest
            $ plan=None
            $ rw_bond(partner,rw.PLACES[place]+"에서 만나기로 한 약속을 지켰다.",1,"해결")
            jump rw_visit
    $ place=dest
    $ partner=daily_roll[place]
    if partner==-2:
        jump rw_local_outing
    if partner<0:
        jump rw_new
    jump rw_visit
label rw_local_outing:
    if not rw_local_deck:
        $ rw_local_deck=list(range(10))
        $ renpy.random.shuffle(rw_local_deck)
        if rw_local_deck[-1]==rw_local_last:
            $ rw_local_deck.reverse()
    $ rw_local_last=rw_local_deck.pop()
    $ partner=0
    $ date_event=False
    $ visible_cast=[]
    $ visited[place]=visited.get(place,0)+1
    $ rows=rw_extras_story.scene(place,rw_local_last,hero)
    $ scene_type="local"
    jump rw_begin

label rw_visit:
    $ rw_first_meet=False
    $ date_event=False
    $ event_note=rw.PLACES[place]+"에서 함께 시간을 보냈다."
    $ visited[place]=visited.get(place,0)+1
    $ rows=purpose.offline(place,rw_purpose,friends[partner],day) if rw_purpose else []
    if rows:
        $ event_note=purpose.fact(place,rw_purpose)
    else:
        $ rows=rw_outing(place,friends[partner]["name"],friends[partner]["hobby"],visited[place]-1,False)
    jump rw_meet

label rw_activity:
    $ male=""
    if not rw_progress.remaining(rw_done_today,fitness):
        jump rw_home
    call screen rw_after
    if _return=="gift":
        jump rw_shop
    if _return=="home":
        if not rw_done_today:
            $ day_log="오늘은 푹 쉬기로 했다."
        jump rw_home
    $ activity=_return
    if not rw_progress.available(activity,rw_done_today,fitness):
        jump rw_activity
    call screen rw_difficulty(activity)
    if not _return:
        jump rw_activity
    $ difficulty=_return
    jump rw_train

label rw_new:
    if len(friends)>=3:
        $ partner=renpy.random.randrange(len(friends))
        jump rw_visit
    $ rw_first_meet=True
    $ partner=len(friends)
    $ candidate=rw_make_friend(partner)
    if rw.connected():
        call rw_work(life.profile_request(friends,rw.PLACES[place],candidate),"new")
        if _return[0]:
            python:
                try:
                    proposal=life.apply_profile(candidate,friends,_return[1])
                    if proposal["name"] not in excluded_names:
                        candidate=dict(proposal,name=candidate["name"],hobby=candidate["hobby"],favorite=candidate["favorite"])
                    proposal=None
                except ValueError:
                    pass
                answer=None
        else:
            $ renpy.notify(_return[1])
    $ candidate=dict(candidate,met_day=day,met_place=rw.PLACES[place],campus_pending=classroom.eligible(candidate))
    $ friends.append(rw_ox.ensure(candidate))
    $ rw_bond(partner,rw.PLACES[place]+"에서 처음 만났다.",0,"만남")
    $ date_event=False
    $ event_note=rw_first_note(rw_intro_index)
    $ rows=rw_first_script(candidate)
    $ rw_intro_index+=1
    $ candidate=None
    jump rw_meet

label rw_date:
    $ rw_first_meet=False
    $ partner=plan["slot"]
    $ place=plan["place"]
    if place=="living":
        $ rw_purpose=rw_plans.meeting_purpose(plan,friends[partner])
        $ rw_evening_out=rw_plans.evening(plan)
        $ plan=None
        jump rw_home_visit
    $ date_event=True
    $ rw_evening_out=rw_plans.evening(plan)
    $ rw_purpose=rw_plans.meeting_purpose(plan,friends[partner])
    $ rows=purpose.offline(place,rw_purpose,friends[partner],day) if rw_purpose else []
    if rows:
        $ event_note=purpose.fact(place,rw_purpose)
    elif rw_locale.english():
        $ rows=rw_en_story.date(place,friends[partner],day)
        $ event_note="We went on a date at "+rw_locale.place(place)+"."
    else:
        $ spot,opening,action_line,ending=life.DATES[place]
        $ event_note=spot+" 데이트. "+action_line
        $ rows=[(place,"F:기쁨",opening),(place,"P","기다렸어? 너한테 오는 길은 이제 지도 없이도 찾을 수 있을 것 같아."),(place,"N",action_line),(place,"F:미소",ending),(place,"D","휴대폰 화면에서 보던 약속이 나란히 걷는 두 사람의 시간이 됐다. 돌아갈 길이 오늘만큼은 조금 더 길었으면 했다.")]
    if not rw_purpose and not friends[partner].get("favorite_known"):
        $ rows.insert(-1,(place,"F:선물",life.favorite_line(friends[partner])))
label rw_meet:
    $ rw_view=1
    $ rw_after_ai=False
    $ scene_type="out"
    $ rw_encounter_log=[]
    $ rw_suggestions=[]
    $ visible_cast=[]
    $ rw_out_ai=False
    $ rw_inserted=0
    $ chat_note=written=""
    $ chat_key="관계"
    if not rw_first_meet and not rw_purpose:
        $ rows=[(loc,role,rw_persona.style(friends[partner],line) if role.startswith("F") and role!="F:선물" else line) for loc,role,line in rows]
    if rw.connected():
        call rw_set_scene(place,rw_evening_out)
        $ rw_paid_round=1
        $ rw_story_offset=0
        $ rw_story_token=rw.start_story(rw_event_request(True))
        call rw_read_stream(True)
        if _return=="ok":
            $ rw_out_ai=rw_after_ai=True
            $ event_note=purpose.fact(place,rw_purpose) if rw_purpose else rw.PLACES[place]+(" 데이트를 했다." if date_event else "에서 처음 만나 RINE을 교환했다." if rw_first_meet else "에서 함께 시간을 보냈다.")
            call screen rw_personal_intro
        $ answer=None
    jump rw_begin

label rw_shop:
    play sound "audio/shop.wav"
    call screen rw_gift_shop
    jump rw_city

label rw_train:
    if not rw_progress.available(activity,rw_done_today,fitness):
        jump rw_activity
    $ place=life.ACTIVITIES[activity][0]
    call rw_set_scene(place,False)
    call rw_arcade(activity,difficulty)
    $ score=_return
    $ unlocked_before=rw_level(activity)
    $ rw_prior_limit=rw_progress.capacity(fitness)
    $ study,fitness,money,rw_done_today,grade,gain=rw_progress.finish(activity,score,difficulty,study,fitness,money,rw_done_today)
    $ rw_bonus_unlocked=rw_progress.capacity(fitness)>rw_prior_limit
    $ used_activity=True
    if activity=="study":
        $ rw_gain_log="공부 +%d"%gain
    elif activity=="fitness":
        $ rw_gain_log="체력 +%d"%gain
    else:
        $ rw_gain_log="급여 +"+format(gain,",")+"원"
    $ high_money=max(high_money,money)
    $ new_level=rw_level(activity)>unlocked_before
    $ rw_gain_log=grade+" 등급    /    "+rw_gain_log
    $ day_log=(day_log+"\n" if len(rw_done_today)>1 else "")+life.ACTIVITIES[activity][1]+"  ·  "+rw_level_names[difficulty-1]+"  ·  "+rw_gain_log
    $ rw_note("활동",hero,life.ACTIVITIES[activity][1]+" "+rw_gain_log)
    $ rw_sync()
    $ rw_effect("발견")
    call screen rw_result
    if _return=="another" and rw_progress.remaining(rw_done_today,fitness):
        $ rw_music("일상")
        jump rw_activity
    jump rw_home

label rw_home:
    $ night=True
    $ place="living"
    $ rw_music("밤")
    call rw_set_scene(place,True)
    call screen rw_choose("집에 도착했다.",[(True,"방으로 가기")],day_log)
    $ place="bedroom"
    call rw_set_scene(place,True)
    $ rw_clock_start()
    python:
        for i in range(len(friends)):
            opening_text=life.greeting(friends[i],day) if day<days.LAST_DAY else rw_persona.style(friends[i],"방학 마지막 밤이네. 아직 안 자?")
            friends[i],opening_text=tension.greet(friends[i],day,opening_text)
            rw_message(i,False,opening_text)
        opening_text=""
        if friends:
            rw_effect("발견")
        phone_slot=-1
        phone_error=typed=""
        rw_sync()
label rw_inbox:
    if unlocked_now:
        play sound "audio/discover.wav"
        call screen rw_discovery(unlocked_now)
        $ unlocked_now=""
    call screen rw_phone
    $ rw_rine_move=""
    $ rw_clock_pause()
    if isinstance(_return,str):
        if rw_asleep(phone_slot):
            $ typed=""
            jump rw_inbox
        $ written=rw.filtered(_return)[:110]
        if not written:
            jump rw_inbox
        $ rw_sent_by_hand=True
        jump rw_send_message
    jump rw_phone_action
label rw_send_message:
    if not rw_asleep(phone_slot):
        $ phone_error=typed=""
        $ rw_rine_cue=""
        $ rw_hurt=rw_sent_by_hand and tension.hurt(written)
        $ rw_cancelled=False
        $ prior_friend=friends[phone_slot]
        $ last_msg=life.last_text(prior_friend)
        $ plan_day=rw_plans.plan_day(day,night,written,last_msg)
        if plan and plan["slot"]==phone_slot and not rw_plans.specified_day(written):
            $ plan_day=plan["day"]
        $ invite_words=written if night else written.replace("오늘","내일").replace("지금","내일")
        $ asked_spot=life.invite_text(invite_words,last_msg)
        $ asked_spot,asked_intent,school_topic=rw_plans.invitation(prior_friend,written,day,night,last_msg,asked_spot,pin=not rw_sent_by_hand)
        $ rw_invitation=life.invitation(prior_friend,written,asked_spot,day,night,phone_slot,plan)
        $ requested_time=rw_plans.ask_time(written,rw_weekend(plan_day))
        $ class_day=None if school_topic or asked_intent else school_meet.target(prior_friend,written,day,night,asked_spot,pin=not rw_sent_by_hand)
        $ existing_morning=prior_friend.get("school_meet_day")
        $ rw_message(phone_slot,True,written,False)
        $ chat_note=""
        if life.needs_redirect(written):
            $ rw_invitation=""
            $ reply=life.offline(prior_friend,written,True,day)
        elif rw_hurt:
            $ rw_invitation=""
            $ reply=tension.hurt_reply(prior_friend,day)
        elif existing_morning and life.cancel_invite(written) and (not plan or plan["slot"]!=phone_slot or rw_plans.morning(written)):
            $ rw_cancelled=True
            $ friends[phone_slot]=school_meet.fulfill(friends[phone_slot],existing_morning)
            $ reply="알겠어. 아침에 따로 안 기다릴게."
            $ chat_note="등교할 때 따로 만나기로 한 약속을 취소했다."
        elif plan and plan["slot"]==phone_slot and life.cancel_invite(written):
            $ rw_cancelled=True
            $ friends[phone_slot]=tension.cancelled(friends[phone_slot],day)
            if not night and plan["day"]==day and plan["place"]=="living":
                $ contacts.restore(daily_roll,phone_slot)
            $ plan=None
            $ reply="알겠어. 그럼 다음에 보자!"
            $ chat_note="약속을 취소했다."
            $ rw_note("해결",prior_friend["name"],chat_note)
        elif life.ask_gift(written):
            $ reply=life.favorite_line(prior_friend)
            $ friends[phone_slot]=dict(friends[phone_slot],favorite_known=True)
            $ chat_note="좋아하는 선물에 대해 이야기했다."
        elif rw_invitation=="decline":
            $ reply=rw_persona.style(prior_friend,"집은 아직 좀 어색해. 밖에서 만나는 건 어때?")
        elif rw_invitation=="busy":
            $ reply="먼저 잡은 약속 있잖아. 그건 어떻게 할 거야?"
        elif rw_invitation=="now":
            $ reply=rw_persona.style(prior_friend,"좋아, 문제집 챙겨서 지금 갈게!" if purpose.is_study(asked_intent) else "좋아! 지금 갈게. 도착하면 벨 누를게.")
            $ chat_note="주인공의 초대를 받고 집에 놀러 가기로 했다."
        elif class_day is not None:
            $ friends[phone_slot]=school_meet.schedule(friends[phone_slot],class_day)
            $ reply="좋아, 내일 학교에서 보자!" if class_day==day+1 else "응, 그럼 다음에 학교 가는 날 보자!"
            $ chat_note=days.display_date(class_day)+" 등교할 때 학교에서 보기로 했다."
        elif plan_day>days.LAST_DAY and (asked_spot or life.wants_invite(invite_words)):
            $ reply="내일 개학이잖아. 일찍 일어나야겠다!"
        elif plan and plan["slot"]==phone_slot and not asked_spot and not school_topic and asked_intent:
            $ plan=dict(plan,intent=asked_intent)
            $ reply="좋아. 그럼 공부할 거 챙겨 갈게!" if purpose.is_study(asked_intent) else "좋아. 이따 만나면 그렇게 하자!"
            $ chat_note=rw_spot_label(plan["place"])+"에서 하기로 한 일 · "+asked_intent
        elif plan and plan["slot"]==phone_slot and not asked_spot and not school_topic and rw_plans.timing(written):
            $ reply=rw_plan_time(phone_slot,requested_time)
        elif asked_spot:
            if not plan or plan["slot"]==phone_slot:
                $ reply=rw_book_plan(phone_slot,asked_spot,requested_time,plan_day,asked_intent)
            else:
                $ reply="이미 잡아 둔 약속 있지 않아? 그거 먼저 확인해 봐."
        elif asked_intent and not plan and not school_topic:
            $ reply=("내일 " if plan_day>day else "")+rw_plans.proposed_activity(asked_intent)
        elif not school_topic and life.wants_invite(invite_words) and not plan:
            $ reply=("내일 좋아! " if plan_day>day else "나 지금 시간 돼. ")+"어디서 만날까?"
        elif rw.connected():
            call rw_work(life.short_request(friends[phone_slot],hero,day,"내 방" if night else "방과 후" if not rw_weekend() else "휴일 낮","",written,rw_context(),True,plan if plan and plan["slot"]==phone_slot else None),"rine")
            if not _return[0]:
                $ phone_error=_return[1]
                $ reply=""
            else:
                python:
                    try:
                        rw_hurt=tension.hurt(written,_return[1])
                        reply_actor,spoken=rw.acting.reply(tension.clean_signal(_return[1]))
                        reply,chat_note=life.conversation_reply(spoken,friends[phone_slot],written,True,day,hero,wounded=rw_hurt)
                        if reply in spoken and life.story_line_ok(spoken.splitlines()[0],written):
                            rw_rine_cue=reply_actor.partition(":")[2]
                        spoken=""
                    except ValueError as problem:
                        phone_error=str(problem)
                        reply=""
                    answer=None
            if not reply:
                $ friends[phone_slot]=prior_friend
                $ prior_friend=None
                $ typed=written
                jump rw_inbox
        else:
            $ reply=school_meet.answer(friends[phone_slot],day+1) if school_topic else life.offline(friends[phone_slot],written,True,day)
            $ chat_note=""
        if not chat_note and not school_topic and (asked_spot or life.wants_invite(written)):
            $ reply=rw_persona.style(friends[phone_slot],reply)
        $ prior_friend=None
        $ bonus=0
        if rw_sent_by_hand:
            $ bonus=int(friends[phone_slot].get("last_reply")!=day and not rw_cancelled and not life.needs_redirect(written))
            $ reply,rw_rine_cue,bonus,chat_note=rw_personal_turn(phone_slot,written,reply,rw_rine_cue,bonus,chat_note,rw_hurt)
            $ friends[phone_slot]=dict(friends[phone_slot],last_reply=day)
        $ rw_log_chat(phone_slot,True,written)
        $ rw_message(phone_slot,False,reply,cue=rw_rine_cue)
        $ friends[phone_slot]=dict(friends[phone_slot],unread=False)
        if bonus or chat_note:
            $ rw_bond(phone_slot,chat_note or "RINE으로 안부를 나눴다.",bonus)
        $ rw_effect("발견")
        $ written=chat_note=""
        if rw_invitation=="now":
            $ partner=phone_slot
            $ rw_purpose=asked_intent
            $ rw_evening_out=False
            if not night and plan and plan["day"]==day:
                $ plan=None
            jump rw_home_visit
    jump rw_inbox
default rw_sent_by_hand=False
label rw_phone_action:
    $ rw_sent_by_hand=False
    $ cmd,value=_return
    $ phone_error=typed=""
    if cmd=="sleep" and night:
        jump rw_sleep
    if cmd in ("gift","give","pin","invite") and rw_asleep(phone_slot):
        jump rw_inbox
    if cmd=="invite":
        if not 0<=phone_slot<len(friends) or not friends[phone_slot].get("dating"):
            jump rw_inbox
        $ written="지금 우리 집에 놀러 올래?"
        jump rw_send_message
    if cmd=="pin":
        call screen rw_map_preview(True)
        if _return:
            $ written=rw_plans.pin_text(night,life.last_text(friends[phone_slot]),rw_spot_label(_return))
            jump rw_send_message
        jump rw_inbox
    if cmd=="apps":
        jump rw_apps_menu
    if cmd=="close":
        $ phone_slot=-1
        if not night:
            jump rw_city
        jump rw_bedroom
    if cmd=="list":
        $ phone_slot=-1
    elif cmd=="open":
        $ phone_slot=value
        $ friends[phone_slot]=dict(friends[phone_slot],unread=False)
    elif cmd=="gift":
        call screen rw_phone("gift")
        jump rw_phone_action
    elif cmd=="give":
        $ rw_give(phone_slot,value)
    elif cmd=="block":
        call screen rw_phone("block")
        jump rw_phone_action
    elif cmd=="confirm_block":
        $ rw_block(phone_slot)
        $ phone_slot=-1
    jump rw_inbox

label rw_sleep:
    $ rw_clock_pause()
    $ rw_done_today=[]
    $ rw_bonus_unlocked=False
    $ rw_gain_log=""
    $ rw_end_relationship_day()
    if day>=days.LAST_DAY:
        $ scene_type="ending"
        $ rows=days.ending(day,hero,study,fitness,money,friends)
        jump rw_begin
    $ day+=1
    $ used_activity=used_social=gifted=night=False
    $ day_log=""
    $ daily_roll={}
    $ place="bedroom"
    $ yesterday=next_memory
    $ next_memory=""
    $ plan_name=friends[plan["slot"]]["name"] if plan else ""
    $ spot_name=(plan.get("time","")+" "+rw_spot_label(plan["place"])).strip() if plan else ""
    $ scene_type="morning"
    $ rows=days.morning(day,hero,plan_name,spot_name,yesterday)
    jump rw_begin

label rw_school_day:
    if not school_queue:
        $ school_queue=list(range(8))
        $ renpy.random.shuffle(school_queue)
        if len(school_queue)>1 and school_queue[-1]==last_episode:
            $ school_queue.reverse()
    $ last_episode=school_queue.pop()
    $ rw_class_queue=classroom.sessions(friends,day) or [classroom.draw(renpy.random,friends,rw_class_slots)]
label rw_class_session:
    $ scene_type="school"
    $ rw_class_slots=rw_class_queue.pop(0)
    $ rw_extra_aliases={}
    $ rw_class_goal=classroom.goal(renpy.random,rw_class_slots)
    $ rw_class_ai=False
    $ rw_story_offset=rw_inserted=0
    $ rw_paid_round=1
    $ chat_note=written=""
    $ chat_key="발견"
    $ rw_lesson_topic=classroom.hook_for(friends,rw_class_slots,day)
    if rw_lesson_topic:
        $ rows=classroom.named_rows(school_beats.offline(friends[rw_class_slots[0]],rw_lesson_topic,day),rw_class_slots[0])
    else:
        $ rows=days.school_event(day,hero,friends,rw_class_slots,last_episode)
    $ rw_lesson_topic=None
    if rw.connected():
        call rw_set_scene("classroom",False)
        $ rw_story_token=rw.start_story(rw_event_request(True))
        call rw_read_stream(True)
        if _return=="ok":
            $ rw_class_ai=True
            call screen rw_personal_intro
    $ rows=classroom.arrival(friends,rw_class_slots,day,generated=rw_class_ai)+rows
    jump rw_begin

default last_episode = -1
