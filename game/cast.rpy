# The stage uses each character's name as the sprite tag and Character variable.
define left = Position(xalign=0.2, xanchor=0.5, yalign=1.0)
define rw_bust = Position(xalign=0.285, xanchor=0.5, yalign=1.0)
define center = Position(xalign=0.5, yalign=1.0)
define right = Position(xalign=0.8, xanchor=0.5, yalign=1.0)
define rw_factor = 0.7
# Re-map the blue iris gradient to ruby, retaining white highlights.
define rw_ruby = Matrix([0,0,1,0, 1.15,-.15,0,0, .91,.09,0,0, 0,0,0,1])
define rw_navy = "#172d62"
define rw_people = {
    "dad":"아버지","teacher":"선생님","grandpa":"할아버지","grandma":"할머니","aunt":"아주머니",
    "boy":"친구 A","boy2":"친구 B","boy3":"친구 C","boy4":"대학생","boy5":"청년"}
define CH_guest = Character("rw_people[male]",dynamic=True,color=rw_navy,screen="rw_page",what_style="rw_text",who_style="rw_text",window_style="rw_panel")
define CH_hero = Character("hero", dynamic=True, color=rw_navy, screen="rw_page", what_style="rw_text", who_style="rw_text", window_style="rw_panel")
define CH_narrator = Character(None, screen="rw_page", what_style="rw_text", who_style="rw_text", window_style="rw_panel")
define CH_novel = Character(None, kind=nvl, clear=True, what_style="rw_text")
define CH_서지우 = Character("서지우", screen="rw_page", what_style="rw_text", who_style="rw_text", window_style="rw_panel")
define CH_friend = Character("friends[rw_role()]['name']", dynamic=True, screen="rw_page", what_style="rw_text", who_style="rw_text", window_style="rw_panel")
define CH_윤여름 = Character("윤여름", screen="rw_page", what_style="rw_text", who_style="rw_text", window_style="rw_panel")
define CH_서지안 = Character("서지안", screen="rw_page", what_style="rw_text", who_style="rw_text", window_style="rw_panel")
define CH_이하린 = Character("이하린", screen="rw_page", what_style="rw_text", who_style="rw_text", window_style="rw_panel")
define CH_김다온 = Character("김다온", screen="rw_page", what_style="rw_text", who_style="rw_text", window_style="rw_panel")
define CH_한소율 = Character("한소율", screen="rw_page", what_style="rw_text", who_style="rw_text", window_style="rw_panel")
define CH_강하늘 = Character("강하늘", screen="rw_page", what_style="rw_text", who_style="rw_text", window_style="rw_panel")
define CH_최은채 = Character("최은채", screen="rw_page", what_style="rw_text", who_style="rw_text", window_style="rw_panel")
define CH_오연우 = Character("오연우", screen="rw_page", what_style="rw_text", who_style="rw_text", window_style="rw_panel")
define CH_정시은 = Character("정시은", screen="rw_page", what_style="rw_text", who_style="rw_text", window_style="rw_panel")
define CH_박서진 = Character("박서진", screen="rw_page", what_style="rw_text", who_style="rw_text", window_style="rw_panel")
define CH_임봄 = Character("임봄", screen="rw_page", what_style="rw_text", who_style="rw_text", window_style="rw_panel")
define CH_송유나 = Character("송유나", screen="rw_page", what_style="rw_text", who_style="rw_text", window_style="rw_panel")
define CH_백다희 = Character("백다희", screen="rw_page", what_style="rw_text", who_style="rw_text", window_style="rw_panel")
define CH_이채원 = Character("이채원", screen="rw_page", what_style="rw_text", who_style="rw_text", window_style="rw_panel")
define CH_문가을 = Character("문가을", screen="rw_page", what_style="rw_text", who_style="rw_text", window_style="rw_panel")

default rw_onstage = ()
default rw_backdrop = None
default rw_backdrop_stage = 1
default rw_view = 1
default rw_faces = {}
default rw_direct = False
default rw_mood = ""
default rw_reaction_id = None
default rw_last_accent = -10
# A visit can switch clothes mid-scene. Keep this separate from the character
# data used in RINE, portraits, saved profiles and the title screen.
default rw_home_outfit = False
default rw_onstage_home = False

# Retain 20 px below the viewport so a startled hop never exposes the
# horizontal edge of the PSD. Start each reaction as its dissolve finishes.
transform rw_still:
    offset (0,20)

transform rw_shake(delay):
    subpixel True
    offset (0,20)
    pause delay
    easeout .10 offset (-32,3)
    ease .15 offset (24,31)
    ease .12 offset (-10,12)
    easein .14 offset (0,20)

transform rw_hop(delay):
    subpixel True
    offset (0,20)
    pause delay
    easeout .09 offset (4,2)
    easein .12 offset (-2,30)
    ease .13 offset (0,20)

transform rw_stumble(delay):
    subpixel True
    offset (0,20)
    pause delay
    easeout .09 offset (-24,9)
    easein .22 offset (-126,466)
    easeout .08 offset (-116,410)
    easein .09 offset (-110,448)
    pause .13
    ease .47 offset (0,20)

transform rw_shy(delay):
    subpixel True
    offset (0,20)
    pause delay
    ease .25 offset (18,36)
    pause .12
    ease .29 offset (0,20)

transform rw_tease(delay):
    subpixel True
    offset (0,20)
    pause delay
    easeout .19 offset (-24,15)
    ease .25 offset (0,20)

transform rw_chuckle(delay):
    subpixel True
    offset (0,20)
    pause delay
    block:
        easeout .09 yoffset 8
        easein .11 yoffset 20
        repeat 2

transform rw_sink(delay):
    subpixel True
    offset (0,20)
    pause delay
    ease .3 yoffset 39
    pause .14
    ease .35 yoffset 20

transform rw_shiver(delay):
    subpixel True
    offset (0,20)
    pause delay
    block:
        ease .06 xoffset -7
        ease .06 xoffset 7
        repeat 4
    ease .09 xoffset 0

transform rw_nod_off(delay):
    subpixel True
    offset (0,20)
    pause delay
    ease .58 offset (7,52)
    pause .12
    easeout .12 offset (-1,14)
    ease .18 offset (0,20)

transform rw_huff(delay):
    subpixel True
    offset (0,20)
    pause delay
    easeout .11 xoffset 23
    ease .14 xoffset -8
    ease .18 xoffset 0

init python:
    def rw_reaction(motion, delay):
        animation={"당황":rw_shake,"놀람":rw_hop,"꽈당":rw_stumble,"기쁨":rw_hop,
                   "장난":rw_tease,"웃음":rw_chuckle,"수줍":rw_shy,"슬픔":rw_sink,
                   "화남":rw_huff,"토라짐":rw_huff,"활짝":rw_hop,"울상":rw_sink,
                   "공포":rw_shiver,"경악":rw_shake,"졸림":rw_nod_off,"불평":rw_huff}.get(motion)
        return animation(delay) if animation else rw_still

    def rw_role():
        if actor=="F":
            return partner
        return int(actor) if actor in ("0","1","2") else None

    def rw_say_line():
        role=rw_role()
        if role is None:
            who=CH_guest if actor.startswith("M") else {"P":CH_hero,"N":CH_narrator,"D":CH_novel}[actor]
            renpy.say(who,rw.game_title(body))
        else:
            p=friends[role]
            who=getattr(renpy.store,"CH_"+p["name"],CH_friend)
            renpy.say(who,rw.game_title(body),who_color=rw.hair_base(p))

    def rw_directed():
        return rw_generated() or scene_type in ("fork","end","aside","out","school","home_visit","confront","reconciled")

    def rw_scene_night():
        return night or (scene_type in ("out","end","home_visit") and rw_evening_out)

    def rw_stage_presence():
        global visible_cast, male, partner
        import rw_presence
        if scene_type=="school" and rw_class_slots is not None:
            # A returning side conversation may have changed both the mounted
            # people and 'partner'. Recover the class from its actual lines.
            visible_cast,_heard=rw_presence.school(rows,pos,rw_class_slots,friends)
            if visible_cast and partner not in visible_cast:
                partner=visible_cast[0]
        elif scene_type in ("out","ai","aside","fork","end","home_visit","confront","reconciled"):
            same=rw_backdrop==(place,rw_scene_night()) and (previous==place or scene_type!="out")
            held=list(rw_onstage) if same else []
            if pos==0 and (scene_type in ("end","fork","confront","reconciled") or (scene_type=="out" and not rw_first_meet)):
                held=[partner]
            elif actor in ("N","P") and rw_mood in rw.FACES and partner in visible_cast:
                held=[partner]
            visible_cast=rw_presence.step(friends,(partner,),held,actor,body,partner,
                                          anonymous=scene_type=="out" and rw_first_meet)
        else:
            # The authored introduction has its own reveal and departure cues.
            return
        if visible_cast and not actor.startswith("M"):
            male=""

    def rw_seat(index):
        import rw_presence
        x=rw_presence.position(index,len(rw_onstage)+int(bool(male_onstage)))
        return Position(xalign=x,xanchor=.5,yalign=1.0)

    def rw_stage_beat():
        global rw_reaction_id, rw_pending_sound, rw_last_accent
        slot=rw_role()
        if rw_directed():
            slot=rw.acting.target(actor,slot,rw_onstage,friends,body,rw_mood)
        elif actor=="N" and len(rw_onstage)==1:
            slot=rw_onstage[0]
        if slot not in rw_onstage:
            return None,0,""
        prior=rw_faces.get(slot,0)
        if not rw_directed():
            motion=rw_motion(slot)
            face=rw.expression(body,rw_mood) if actor!="N" else prior
            return slot,3 if motion=="꽈당" else face,motion

        # Reopening the same line (e.g. cancelling input) must not replay
        # a reaction or advance the expression a second time.
        line=(day,place,scene_type,pos,actor,body,slot,rw_mood)
        if line==rw_reaction_id and slot in rw_faces:
            return slot,prior,""
        rw_reaction_id=line
        beat=(day,place,scene_type,pos,slot) if scene_type!="school" else None
        face,motion=rw.acting.resolve(actor,body,rw_mood,prior,beat)
        if rw_reading_fast:
            motion=""
        elif motion in ("놀람","당황","경악","공포") and pos-rw_last_accent>=4:
            rw_pending_sound=motion if motion in ("놀람","당황") else "놀람"
            rw_last_accent=pos
        return slot,face,motion

    def rw_motion(slot):
        global rw_reaction_id
        if slot!=rw_role() and not (actor=="N" and len(rw_onstage)==1):
            return ""
        line=(day,place,pos,body,slot)
        if line==rw_reaction_id:
            return ""
        if any(w in body for w in ("꽈당","쿠당탕","철퍼덕")):
            move="꽈당"
        elif rw_pending_sound in ("당황","놀람"):
            move=rw_pending_sound
        elif any(w in body for w in ("당황","아차","어버버","부끄러","부끄럽")):
            move="당황"
        elif slot==rw_role() and rw.expression(body,rw_mood)==3:
            move="놀람"
        else:
            return ""
        rw_reaction_id=line
        return move

    def rw_visit_clothes():
        return rw_home_outfit if place in ("living","bedroom") else False

    def rw_mount(slot,face,motion,entering=False):
        p=friends[slot]
        street=rw_onstage_home or (day>1 and place not in ("school","classroom"))
        if rw_onstage_home:
            # A choice during this visit never changes the saved outfit.
            p=dict(p,casual=rw_onstage_home if rw_onstage_home in (2,3) else rw.casual_outfit(p))
        position=((rw_bust if p["kit"]==0 else center) if len(rw_onstage)==1 and not male_onstage
                  else rw_seat(rw_onstage.index(slot)))
        swim=place in ("pool","beach")
        renpy.show("CH_"+p["name"],what=rw_portrait(p,face,street,stage=True,swim=swim),
                   at_list=[rw_reaction(motion,.46 if entering else .15),position],zorder=slot+1)

    def rw_enter(held=None):
        global rw_faces, rw_onstage, rw_onstage_home
        rw_onstage_home=rw_visit_clothes()
        rw_faces={i:f for i,f in (held or {}).items() if i in visible_cast}
        rw_onstage=tuple(visible_cast)
        target,expression,motion=rw_stage_beat()
        for slot in rw_onstage:
            face=expression if slot==target else (held or {}).get(slot,0)
            rw_faces[slot]=face
            rw_mount(slot,face,motion if slot==target else "",entering=True)

    def rw_expression_change():
        global rw_onstage_home
        slot,face,motion=rw_stage_beat()
        if rw_onstage and rw_onstage_home!=rw_visit_clothes():
            rw_onstage_home=rw_visit_clothes()
            if slot is not None:
                rw_faces[slot]=face
            for index in rw_onstage:
                rw_mount(index,rw_faces.get(index,0),motion if index==slot else "")
            return True
        if slot is None:
            return False
        if rw_faces.get(slot)==face and not motion:
            return False
        rw_faces[slot]=face
        rw_mount(slot,face,motion)
        return True

label rw_exit_cast:
    if male_onstage:
        hide rw_guest
        with dissolve
        $ male_onstage=""
    if rw_onstage:
        python:
            for slot in rw_onstage:
                renpy.hide("CH_"+friends[slot]["name"])
            rw_onstage=()
            rw_onstage_home=False
            rw_faces={}
        with dissolve
    return

label rw_set_scene(location, evening, stage=1):
    if rw_backdrop != (location,evening) or stage!=rw_backdrop_stage:
        call rw_exit_cast
        $ rw_backdrop=(location,evening)
        $ rw_backdrop_stage=stage
        if location=="map":
            scene expression "gui/rw/seoul.svg" as city_map
            if evening:
                show expression Solid("#271d55a3") as twilight
            with fade
        else:
            scene expression rw_bg(location,evening,stage) as scenic_view
            if evening and location=="aquarium" and stage==2:
                show expression Solid("#151f595e") as twilight
            with fade
    return

label rw_stage:
    call rw_set_scene(place,rw_scene_night(),rw_view if scene_type in ("out","end") else 1)
    if male_onstage!=male or tuple(visible_cast)!=rw_onstage:
        # Recompose the group in a single dissolve. A guest gets his own seat
        # and never replaces the students or resets their expressions.
        if male_onstage and male_onstage!=male:
            hide rw_guest
        python:
            for slot in rw_onstage:
                if slot not in visible_cast:
                    renpy.hide("CH_"+friends[slot]["name"])
            male_onstage=male
            rw_enter(dict(rw_faces))
        if male:
            show expression ("images/people/"+male+".svg") as rw_guest at rw_seat(len(rw_onstage))
        with dissolve
    else:
        $ rw_changed = rw_expression_change()
        if rw_changed:
            with Dissolve(.03 if rw_reading_fast else .16)
    return
