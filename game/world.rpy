define config.allow_skipping = False
define config.rollback_enabled = False


# Soft gradients replace the dotted / hatched PSD overlay. Positions and
# radii are in each kit's native pixel coordinates before stage scaling.
define rw_cheek_layout = (((399,550),(610,556),65,48), ((528,478),(666,469),42,35))

define rw_bold = "fonts/NanumGothic-Bold.ttf"
define rose = "#cc284e"
define ink = "#412236"
define pink = Frame("gui/rw/pink.svg", 28, 28)
define milk = Frame("gui/rw/milk.svg", 28, 28)
define wine = Frame("gui/rw/dark.svg", 28, 28)
define light = Frame("gui/rw/light.svg", 28, 28)

init python:
    import rw
    with renpy.file("story_cookbook.md") as rw_book_source:
        rw.book.configure(rw_book_source.read().decode("utf-8-sig"))
    del rw_book_source
    import rw_life as life
    import rw_en_story
    import rw_en_chat
    import rw_days as days
    import rw_extra as extra
    import rw_scenery as scenery
    import rw_names
    import rw_plans
    import rw_date_intent as purpose
    import rw_extras_story
    import rw_classroom as classroom
    import rw_school_meet as school_meet
    import rw_school_beats as school_beats
    import rw_tension as tension
    import rw_ox
    import rw_voice
    import rw_persona
    rw.PLACES.update(extra.PLACES)
    import rw_contacts as contacts
    import os

    def rw_path():
        return os.path.join(config.basedir, "tmp", "testsave") if renpy.is_in_test() else config.savedir

    def rw_context():
        return rw.agents.read_shared(rw_path(),timeline)

    def rw_sync():
        if hero:
            try:
                rw.sync(rw_path(), friends, timeline)
            except OSError as exc:
                renpy.log(str(exc))
                renpy.notify("기록 폴더를 확인하세요. 게임 저장은 계속할 수 있어요.")

    def rw_note(key, who, what, story_fact=False):
        global timeline
        timeline=rw.advance(timeline,day,key,who,what,story_fact)

    def rw_bond(i, note, n=1, key="관계", story_fact=False):
        friends[i]=rw.remember(friends[i],day,note,n,key if story_fact or key=="미해결" else "")
        rw_note(key,friends[i]['name'],note,story_fact)
        rw_sync()

    def rw_personal_turn(i,words,text,cue,gain,note,hurt):
        # Called only after the player's message and the response both succeed.
        if hurt:
            if cue not in ("화남","토라짐","불평","울상","슬픔","당황"):
                if not any(k in text for k in ("상처","속상","서운","심해","불편","기분","그만","싫어")):
                    text=tension.hurt_reply(friends[i],day)
                cue="화남" if tension.hurt(words) else "슬픔"
        friends[i],gain,note=tension.exchange(friends[i],day,words,gain,note,hurt)
        return text,cue,gain,note

    def rw_end_relationship_day():
        global plan
        if plan and plan["day"]<=day:
            slot=plan["slot"]
            if 0<=slot<len(friends):
                friends[slot]=tension.cancelled(friends[slot],day)
                rw_bond(slot,"오늘 만나기로 한 약속을 지키지 못했다.",-1,"해결")
            plan=None
        for i,p in enumerate(friends):
            planned=bool(plan and plan["slot"]==i and plan.get("date",True))
            friends[i],delta,note=tension.nightly(p,day,planned)
            if delta:
                rw_bond(i,note,delta)
        rw_sync()

    def rw_ready(i,serious=False):
        return life.eligible(friends[i],serious)

    def rw_message(i,mine,text,log=True,cue="",gift=None):
        global rw_rine_move
        friends[i]=life.message(friends[i],day,mine,text,stamp=rw_clock_stamp(),gift=gift)
        if not mine:
            beat=(day,"RINE",i,len(friends[i]["messages"]))
            face,move=rw.acting.resolve("F",text,cue,friends[i].get("rine_face",0),beat)
            friends[i]=dict(friends[i],rine_face=face)
            if i==phone_slot:
                rw_rine_move=move
        if log:
            rw_log_chat(i,mine,text)

    def rw_log_chat(i,mine,text):
        CH_narrator.add_history("adv","RINE · "+(hero if mine else friends[i]["name"]),rw.filtered(text),rw_contact=friends[i]["name"])

    def rw_buy(idx):
        global money
        title,price,_unused=life.GIFTS[idx]
        if life.gift_can_buy(idx,money,study,fitness):
            bag_items[idx]+=1
            money-=price
            rw_effect("발견")
            renpy.notify(title+" 한 개를 가방에 담았어요.")

    def rw_give(i,idx):
        global gifted
        if gifted or rw_asleep(i) or bag_items[idx]<1:
            return
        title=life.GIFTS[idx][0]
        bag_items[idx]-=1
        gifted=True
        rw_message(i,True,title+" 선물을 보냈어!",gift=idx)
        if friends[i].get("favorite")==idx:
            friends[i]=dict(friends[i],favorite_known=True)
            rw_message(i,False,"고마워! "+life.favorite_line(friends[i]))
        else:
            rw_message(i,False,life.gift_reply(idx,friends[i]))
        friends[i]=dict(friends[i],unread=False)
        rw_bond(i,title+" 선물을 받았다.",life.gift_bond(friends[i],idx))
        rw_effect("발견")

    def rw_invite(i):
        return rw_ready(i)

    def rw_date_text(n=None):
        return days.display_date(rw_clock_stamp()[0] if n is None else n)

    def rw_weekend(n=None):
        return days.free_day(day if n is None else n)

    def rw_spots():
        return list(life.SPOTS)+list(unlocked_places)

    def rw_make_friend(slot):
        p=life.newcomer(renpy.random,friends,slot)
        if p["name"] in excluded_names or hero==p["name"]:
            p["name"]=rw_names.pick(renpy.random,list(excluded_names)+[f["name"] for f in friends]+[hero])
        return p

    def rw_block(i):
        global friends,timeline,plan,partner,phone_slot,prior_friend,yesterday,next_memory,next_note
        global daily_roll,body,reply,last_msg,plan_name,chat_note,typed,written,visible_cast,rw_reaction_id
        global rw_class_slots, rw_extra_aliases
        rw_class_slots=None
        rw_extra_aliases={}
        name=friends[i]["name"]
        excluded_names.append(name)
        friends,timeline,plan=contacts.remove(friends,timeline,plan,i)
        _history_list[:]=[h for h in _history_list if getattr(h,"rw_contact",None)!=name and name not in str(h.who) and name not in str(h.what)]
        partner=0
        phone_slot=-1
        prior_friend=rw_reaction_id=None
        daily_roll={}
        visible_cast=[]
        body=reply=last_msg=plan_name=chat_note=typed=written=yesterday=next_memory=next_note=""
        rw_sync()

    def rw_location_bonus(loc):
        if loc not in extra.PLACES:
            return 0
        if loc in ("fun","beach"):
            return 3
        return 2 if loc in ("museum","aquarium","stadium","botanical") else 1

    def rw_outing(*args):
        if rw_locale.english() and args[0]=="living":
            return rw_en_story.outing(*args)
        if args[0]=="living":
            return [("living","F","나 혼자 먹기엔 너무 많아서 사 왔어. 하나씩 나눠 먹자."),("living","N","거실에 앉아 과자를 먹으면서 학교 축제 얘기를 했다.")]
        return (extra if args[0] in extra.PLACES else days).outing(*args)

    def rw_level(kind):
        return life.level_for(kind,{"study":study,"fitness":fitness,"job":max(high_money,money)}[kind])

    def rw_spot_label(spot):
        return "우리 집" if spot=="living" else rw.PLACES[spot]

    def rw_plan_time(i,requested):
        when=requested or plan.get("time") or rw_plans.default(rw_weekend(plan["day"]))
        if plan.get("time")!=when:
            plan["time"]=when
            rw_note("해결",friends[i]["name"],"기존 약속 시각을 변경했다.")
            rw_bond(i,rw_date_text(plan["day"])+" "+rw_spot_label(plan["place"])+" 약속 시각 변경 · "+when,0,"약속")
        where="네 집" if plan["place"]=="living" else rw.PLACES[plan["place"]]
        if rw_locale.english():
            return rw_en_chat.confirm(where,when)
        return rw_persona.style(friends[i],"그럼 "+when+"에 "+where+"에서 보자!")

    def rw_book_plan(i,spot,requested=None,target=None,intent=""):
        global plan,unlocked_now
        if target is None:
            target=day+int(night)
        if target>days.LAST_DAY:
            return "내일은 개학이잖아. 학교에서 보자!"
        if spot=="living" and not friends[i].get("dating"):
            return "집은 아직 좀 어색해. 밖에서 만나는 건 어때?"
        date=rw_invite(i)
        if spot in extra.PLACES and spot not in unlocked_places:
            if not date or not extra.eligible(spot,day,study,fitness,money,friends[i]["bond"]):
                return "거긴 다음에 가자. 가까운 데서 만나는 게 어때?"
            unlocked_places.append(spot)
            unlocked_now=spot
        keep_time=plan and plan["slot"]==i and plan["day"]==target
        when=requested or (plan.get("time") if keep_time else None) or rw_plans.default(rw_weekend(target))
        if keep_time and not intent and plan["place"]==spot:
            intent=plan.get("intent","")
        if plan:
            if not night and plan["day"]==day and plan["place"]=="living" and target!=day:
                contacts.restore(daily_roll,plan["slot"])
            rw_note("해결",friends[i]["name"],"기존 약속을 변경했다.")
        plan=dict(day=target,slot=i,place=spot,date=date,time=when,intent=intent)
        if not night and target==day:
            if spot in rw_spots():
                daily_roll.setdefault(spot,-2)
            contacts.move(daily_roll,i,spot)
        where="네 집" if spot=="living" else rw.PLACES[spot]
        rw_bond(i,rw_date_text(target)+" "+when+" "+rw_spot_label(spot)+" "+((intent+" ") if intent else "")+("데이트" if date else "약속")+" 확정.",0,"약속")
        rw_effect("종")
        if rw_locale.english():
            return rw_en_chat.confirm(where,when,"today" if target==day else "tomorrow",purpose.is_study(intent))
        return "좋아! "+("오늘 " if day==target else "내일 ")+when+"에 "+where+"에서 "+("같이 공부하자!" if purpose.is_study(intent) else "보자!")

    def rw_set_model(name):
        persistent.rw_model=name
        rw.choose_model(name)
        renpy.save_persistent()

    def rw_bg(place,night,stage=1):
        base="images/bg/"+place
        if stage>1:
            view=base+"_"+str(stage)
            if renpy.loadable(view+".jpg"):
                return view+".jpg"
            variant=view+("_night.jpg" if night else "_morning.jpg")
            if renpy.loadable(variant):
                return variant
        return base+("_night.jpg" if night else "_morning.jpg")

    def rw_portrait(p,face=0,street=False,stage=False,swim=False):
        return rw_public_portrait(p,face,street,stage,swim)

    def rw_scroll_end(adjustment):
        adjustment.value=adjustment.range

    def rw_clip_read():
        return renpy.get_clipboard_text()

    def rw_clip_clear():
        renpy.put_clipboard_text("")

    def rw_key():
        try:
            copied=rw_clip_read()
        except Exception:
            rw.key_status="클립보드를 읽지 못했어요. 키를 글자로 복사한 뒤 다시 눌러 주세요."
            return
        if rw.paste(copied):
            try:
                rw_clip_clear()
            except Exception:
                rw.key_status="키를 붙여넣었어요. 클립보드는 직접 비워 주세요."

    rw_stops=[
        ("beach", 140, 419),
        ("botanical", 334, 338),
        ("hill", 499, 408),
        ("pool", 415, 689),
        ("market", 680, 367),
        ("library", 930, 382),
        ("park", 1225, 220),
        ("aquarium", 714, 584),
        ("arcade", 635, 784),
        ("school", 893, 795),
        ("museum", 992, 539),
        ("river", 1062, 669),
        ("station", 1198, 462),
        ("playground", 1398, 430),
        ("cinema", 1207, 769),
        ("stadium", 1374, 599),
        ("fun", 1559, 698),
    ]

define rw_level_names = ("초급","중급","고급","지옥")
default high_money = 10000
default bag_items = [0]*len(life.GIFTS)
default excluded_names = []
default unlocked_places = []
default unlocked_now = ""
default school_queue = []
default next_memory = ""
default next_note = ""
default yesterday = ""
default difficulty = 1
default rw_first_meet = False
default rw_local_deck = []
default rw_local_last = -1
default daily_roll = {}
default male = ""
default male_onstage = ""
default day = 1
default money = 10000
default fitness = 1
default study = 1
default hero = ""
default friends = []
default timeline = ""
default place = "living"
default night = False
default partner = 0
default rows = []
default pos = 0
default typed = ""
default scene_type = "intro"
default rw_total = 0
default chat_note = ""
default written = ""
default visible_cast = []
default unlocked = False
default day_log = ""
default plan = None
default used_social = False
default used_activity = False
default gifted = False
default date_event = False
default activity = ""
default rw_resume = None
default phone_slot = -1
default rw_rine_move = ""
default rw_rine_cue = ""
default rw_hurt = False
default rw_cancelled = False
default rw_story_hurt = False
default phone_error = ""
default rw_paid_round = 0
default event_note = ""
default visited = {}
default checkpoint = 0

label before_main_menu:
    $ rw.stop_story()
    $ rw.take()
    $ rw.restore(persistent.rw_model,not renpy.is_in_test())
    return

label after_load:
    $ friends=[rw_ox.ensure(life.migrate(p)) for p in friends]
    if plan and plan["place"]=="school":
        $ friends,plan=school_meet.migrate(friends,plan,day,night,before_class=scene_type=="morning")
    if plan and plan["place"]=="living" and not friends[plan["slot"]].get("dating"):
        $ plan=None
        $ daily_roll={}
    if rw_home_outfit is True and 0<=partner<len(friends):
        $ rw_home_outfit=rw.casual_outfit(friends[partner])
        if rw_onstage:
            $ rw_expression_change()
    $ rw_clock_restore()
    $ study=max(0,min(study,100))
    $ fitness=max(0,min(fitness,100))
    $ rw_restore_reader()
    $ bag_items=(list(bag_items)+[0]*len(life.GIFTS))[:len(life.GIFTS)]
    $ high_money=max(high_money,money)
    if len(friends)>=3 and -1 in daily_roll.values():
        $ daily_roll={}
    $ rw_sync()
    return
