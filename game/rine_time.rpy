default rw_night_day = 0
default rw_night_seconds = 0.0
default rw_night_seed = 0
# Saves made before the faster clock used ten seconds per game minute.
default rw_night_rate = 10.0

init python:
    import rw_clock

    def rw_clock_pause():
        global rw_night_seconds
        # Preserve the fraction of a second between the last timer event and
        # pressing Send. Rapidly switching contacts cannot freeze the clock.
        if rw_clock.timer.mark is not None:
            rw_night_seconds=rw_clock.timer.tick(rw_night_seconds)
        rw_clock.timer.pause()

    def rw_clock_start():
        global rw_night_day,rw_night_seconds,rw_night_seed,rw_night_rate
        rw_clock_pause()
        if rw_night_day!=day:
            rw_night_day=day
            rw_night_seconds=0.0
            rw_night_rate=rw_clock.SECONDS_PER_MINUTE
            rw_night_seed=renpy.random.randrange(1<<30)

    def rw_clock_restore():
        global rw_night_seconds,rw_night_rate
        rw_clock.timer.pause()
        rw_night_seconds=rw_clock.restore_seconds(rw_night_seconds,rw_night_rate)
        rw_night_rate=rw_clock.SECONDS_PER_MINUTE
        if night and rw_night_day!=day:
            rw_clock_start()

    def rw_clock_stamp():
        if night and rw_night_day==day:
            return rw_clock.stamp(day,rw_night_seconds)
        return (day,"19:00" if night or used_social else "16:00")

    def rw_asleep(slot):
        if not night or rw_night_day!=day or not 0<=slot<len(friends):
            return False
        return rw_clock.asleep(day,friends[slot]["name"],rw_night_seed,rw_night_seconds)

    def rw_clock_blocked():
        return (not night or
                not any(renpy.get_screen(name) for name in
                    ("rw_phone","rw_pc_boot","rw_select_partner","rw_ox_ready",
                     "rw_ox_run","rw_ox_result","rw_ox_chat")) or
                any(renpy.get_screen(name) for name in
                    ("rw_bag","rw_book","rw_student","rw_setup","rw_phone_view","rw_apps","confirm")) or
                (not renpy.is_in_test() and not renpy.display.interface.keyboard_focused))

    def rw_clock_interrupt():
        if rw_clock.timer.mark is not None and rw_clock_blocked():
            rw_clock_pause()

    # Suspend on game menus, bag overlays and nested interactions. The active
    # chat/list or computer screen resumes the same saved time.
    config.context_callbacks.append(rw_clock_pause)
    config.interact_callbacks.append(rw_clock_interrupt)

    def rw_clock_tick():
        global rw_night_seconds
        if rw_clock_blocked():
            rw_clock_pause()
            return
        if rw_night_day!=day:
            rw_clock_start()
        old=rw_clock.minute(rw_night_seconds)
        rw_night_seconds=rw_clock.timer.tick(rw_night_seconds)
        if old!=rw_clock.minute(rw_night_seconds):
            renpy.restart_interaction()

screen rw_pc_clock(cx=None,cy=None):
    on "show" action Function(rw_clock_tick,_update_screens=False)
    on "hide" action Function(rw_clock_pause,_update_screens=False)
    if night and rw_night_seconds<rw_clock.MAX_SECONDS:
        timer .25 repeat True modal True action Function(rw_clock_tick,_update_screens=False)
    if cx is not None:
        $ pc_day,pc_time=rw_clock_stamp()
        text (rw_date_text(pc_day)+"   ·   "+pc_time) xcenter cx ycenter cy font rw_bold size 27 color "#fff6df" outlines [(2,"#181532",0,1)]

transform rw_gift_bounce:
    subpixel True
    zoom .83
    easeout .22 zoom 1.06
    easein .14 zoom 1.0

screen rw_sent_present(idx,stamp):
    fixed:
        xysize (388,358)
        xalign 1.0
        add "gui/phone/gift_card.svg"
        hbox:
            xcenter 194
            ycenter 36
            spacing 9
            add "gui/phone/gift.svg" xysize (34,34) yalign .5
            text "선물을 보냈습니다" size 24 font rw_bold color sea yalign .5
        add rw_gift_icons[idx] xysize (194,194) xcenter 194 ycenter 160 at rw_gift_bounce
        text life.GIFTS[idx][0] size 28 xmaximum 356 font rw_bold color ink xcenter 194 ycenter 276 text_align .5 substitute False
        text "RINE  GIFT" font "DejaVuSans.ttf" bold True size 17 color sea xpos 26 ycenter 329
        if stamp:
            text stamp size 18 color sea xanchor 1.0 xpos 363 ycenter 329

screen rw_rine_bubbles(person,offset,waiting=False):
    style_prefix "rw"
    $ entries,has_older,has_newer=rw_clock.page(life.thread(person),offset,life.sent_gift)
    vbox:
        spacing 13
        xsize 625
        if has_older:
            textbutton "이전 대화 보기" id "rine_older" xalign .5 text_size 22 background light action SetScreenVariable("earlier",offset+1)
        for date,mine,msg,stamp_text,gift_id in entries:
            if date is not None:
                hbox:
                    xalign .5
                    spacing 15
                    add Solid("#e5cbd5") xysize (149,2) yalign .5
                    text rw_date_text(date) size 21 color "#815069" font rw_bold
                    add Solid("#e5cbd5") xysize (149,2) yalign .5
            if gift_id is not None:
                use rw_sent_present(gift_id,stamp_text)
            else:
                frame:
                    xalign (1.0 if mine else 0.0)
                    background (rw_mint if mine else light)
                    padding (21,14)
                    vbox:
                        spacing 4
                        text rw.game_title(msg) size 26 xmaximum 462 line_spacing 4 substitute False
                        if stamp_text:
                            text stamp_text size 18 color (sea if mine else "#805366") xalign 1.0
        if has_newer:
            textbutton "다음 대화 보기" id "rine_newer" xalign .5 text_size 22 background rw_mint action SetScreenVariable("earlier",offset-1)
        elif waiting:
            text "…" size 25 color sea xmaximum 475 substitute False
