# All navigation is screen-local. Opening a calendar or record never advances
# the RINE clock, changes the current contact or spends a city activity.
init python:
    def rw_app_month(month):
        # Sunday-first calendar using the game's own reference date.
        first=days.START.replace(month=month,day=1)
        start=(first-days.START).days+1
        length=(first.replace(month=month+1)-first).days
        return start,length,(first.weekday()+1)%7

    def rw_app_event(index):
        on=days.school_date(index)
        # Include the adjacent holidays outside the playable part of March/August.
        holiday=days._DAYS_OFF.get(on) or {
            (3,1):"삼일절", (3,2):"삼일절 대체공휴일",
            (8,15):"광복절", (8,17):"광복절 대체공휴일",
        }.get((on.month,on.day))
        if holiday:
            return holiday,rose
        event={1:"입학식",days.SUMMER_START-1:"여름방학식",days.SUMMER_START:"여름방학 시작",
               days.LAST_DAY:"여름방학 마지막 날",days.LAST_DAY+1:"개학식"}.get(index)
        if event:
            return event,sea
        if days.summer(index):
            return "여름방학",sea
        if on.weekday()>=5:
            return "주말",("#4372ab" if on.weekday()==5 else rose)
        return "등교일" if 1<=index<=days.LAST_DAY else "학기 전후",ink

# The upper camera slot separates the date from the clock on every phone.
screen rw_phone_status(date_index, time_text):
    style_prefix "rw"
    text rw_date_text(date_index) pos (57,32) size 21 font rw_bold color sea
    text time_text id "rine_clock" pos (536,32) xanchor 1.0 size 21 font rw_bold color sea

style rw_app_button is button:
    padding (0,0)
    background None
    hover_background light
    yminimum 0

style rw_app_button_text is default:
    font rw_bold
    size 25
    color sea
    hover_color rose
    insensitive_color "#c6b6c3"
    align (.5,.5)

screen rw_apps(live=False):
    modal True
    key rw_text_guard action NullAction()
    zorder 130
    style_prefix "rw"
    default app_page="home"
    default app_focus=rw_clock_stamp()[0]
    default app_month=max(3,min(8,days.school_date(app_focus).month))
    $ app_today,app_clock=rw_clock_stamp()
    $ app_booked=bool(plan and 0<=plan["slot"]<len(friends))
    $ app_close=Return("close") if live else Hide("rw_apps")
    $ app_return=SetScreenVariable("app_page","home") if app_page!="home" else app_close
    $ app_open=Return("rine") if live else Show("rw_phone_view")
    key "game_menu" action app_return
    key "K_F2" action app_return
    add Solid("#171125b0")
    fixed:
        align (.5,.5)
        xysize (720,1020)
        add "gui/rw/phone.svg"
        use rw_phone_status(app_today,app_clock)
        if app_page=="home":
            text "내 휴대폰" pos (52,76) font rw_bold size 37 color sea
        else:
            textbutton "앱 목록" id "apps_back" style "rw_app_button" pos (38,66) xysize (136,65) action app_return
            text ("달력" if app_page=="calendar" else "오X워치 전적") xcenter 360 ycenter 99 font rw_bold size 33 color sea
        textbutton "닫기" id ("apps_close" if live else "view_close") style "rw_app_button" pos (552,66) xysize (123,65) action app_close

        if app_page=="home":
            $ app_unread=sum(1 for item in friends if item.get("unread"))
            add AlphaMask(Crop((0,39,632,278),Transform(rw_bg("hill",night),xysize=(632,356))),milk) pos (44,177)
            add "gui/apps/veil.svg" pos (44,177)
            text rw_date_text(app_today) pos (80,213) color "#fff9ed" font rw_bold size 28
            text app_clock pos (75,255) size 85 font "DejaVuSans.ttf" bold True color "#ffffff" kerning -3
            text ("서울   ·   "+rw_app_event(app_today)[0]) pos (82,377) size 25 font rw_bold color "#ffe9bf"
            $ app_schedule=[SetScreenVariable("app_focus",app_today),SetScreenVariable("app_month",max(3,min(8,days.school_date(app_today).month))),SetScreenVariable("app_page","calendar")]
            $ app_grid=(("rine","RINE","메시지" if live else "대화 기록",app_open),("map","서울 지도","장소 보기",Show("rw_map_preview")),("calendar","달력","약속 보기",app_schedule),("ox","오X워치 전적","팀 기록",SetScreenVariable("app_page","ox")))
            for idx,(code,caption,detail,open_app) in enumerate(app_grid):
                button:
                    id ("apps_"+code)
                    style "rw_app_button"
                    pos (44+324*(idx%2),486+157*(idx//2))
                    xysize (308,141)
                    background (rw_mint if idx==0 else milk)
                    action open_app
                    fixed:
                        add ("gui/apps/"+code+".svg") pos (19,23) xysize (93,93)
                        text caption pos (128,33) size (26 if code=="ox" else 31) font rw_bold color ink
                        text detail pos (129,80) size 23 color "#7a6074"
                        if code=="rine" and app_unread:
                            add pink pos (83,17) xysize (37,37)
                            text str(app_unread) xcenter 101 ycenter 35 size 22 color "#ffffff" font rw_bold

        elif app_page=="calendar":
            $ app_first,app_length,app_offset=rw_app_month(app_month)
            for delta,label_name in ((-1,"이전 달"),(1,"다음 달")):
                $ candidate_month=app_month+delta
                textbutton label_name:
                    id ("apps_prev" if delta<0 else "apps_next")
                    style "rw_app_button"
                    pos (46 if delta<0 else 536,169)
                    xysize (138,60)
                    sensitive (3<=candidate_month<=8)
                    action [SetScreenVariable("app_month",candidate_month),SetScreenVariable("app_focus",rw_app_month(candidate_month)[0])]
            text (rw_locale._MONTHS[app_month-1]+" 2026" if rw_locale.english() else "2026년 %d월"%app_month) xcenter 360 ycenter 197 size 34 font rw_bold
            for col,weekday in enumerate(("Su","Mo","Tu","We","Th","Fr","Sa") if rw_locale.english() else "일월화수목금토"):
                text weekday xcenter (90+90*col) ycenter 263 size 23 font rw_bold color (rose if col==0 else "#4372ab" if col==6 else ink)
            add Solid("#eddce5") pos (46,293) xysize (628,2)
            for offset in range(app_length):
                $ cell_index=app_first+offset
                $ marked=cell_index==app_today
                $ focused=cell_index==app_focus
                $ cell_label,cell_color=rw_app_event(cell_index)
                $ appointment=app_booked and plan["day"]==cell_index
                button:
                    id ("apps_day_%d"%(offset+1))
                    style "rw_app_button"
                    xcenter (90+90*((app_offset+offset)%7))
                    ycenter (331+59*((app_offset+offset)//7))
                    xysize (72,55)
                    background (pink if marked else light if focused else rw_mint if days.summer(cell_index) else None)
                    hover_background (pink if marked else light)
                    action SetScreenVariable("app_focus",cell_index)
                    alt (rw_date_text(cell_index)+" "+cell_label)
                    fixed:
                        text str(offset+1) xcenter 36 ycenter 26 size 25 font rw_bold color ("#fff" if marked else cell_color)
                        if appointment:
                            add Solid("#ffb323") pos (23,46) xysize (26,5)
            text "분홍색은 오늘   ·   민트색은 방학" pos (59,671) size 21 color "#7a6074"
            textbutton "오늘" id "apps_today" style "rw_app_button" pos (541,654) xysize (119,57) action [SetScreenVariable("app_month",max(3,min(8,days.school_date(app_today).month))),SetScreenVariable("app_focus",app_today)]
            add Solid("#eddce5") pos (46,720) xysize (628,2)
            text rw_date_text(app_focus) pos (61,748) size 24 font rw_bold
            text rw_app_event(app_focus)[0] xpos 656 xanchor 1.0 ypos 748 size 24 font rw_bold color rw_app_event(app_focus)[1]

        if app_page in ("home","calendar"):
            $ jump_date=plan["day"] if app_booked else app_today
            button:
                id "apps_plan"
                style "rw_app_button"
                pos (44,815)
                xysize (632,137)
                background light
                hover_background rw_mint
                action [SetScreenVariable("app_month",max(3,min(8,days.school_date(jump_date).month))),SetScreenVariable("app_focus",jump_date),SetScreenVariable("app_page","calendar")]
                fixed:
                    if app_booked:
                        $ app_partner=friends[plan["slot"]]
                        add rw_avatar(app_partner) pos (23,21) xysize (94,94)
                        text (("데이트" if plan.get("date") else "약속")+"    ·    "+rw_date_text(jump_date)+(" 휴일" if days.free_day(jump_date) else " 방과 후")) pos (143,22) size 24 color rose font rw_bold
                        text (app_partner["name"]+"    /    "+rw_spot_label(plan["place"])+"  "+plan.get("time","")) pos (143,69) font rw_bold size 28 substitute False
                    else:
                        text "다가오는 약속" pos (32,22) size 24 color rose font rw_bold
                        text "아직 잡힌 약속이 없어요." pos (32,67) size 28 font rw_bold
        elif app_page=="ox":
            text "함께한 파트너" pos (54,183) font rw_bold size 30
            text ("총 %d판"%sum(p.get("ox_games",0) for p in friends)) xpos 656 xanchor 1.0 ypos 188 color rose size 25 font rw_bold
            if not friends:
                add "gui/apps/ox.svg" xcenter 360 ycenter 418
                text "아직 등록된 친구가 없어요." xcenter 360 ycenter 552 size 29 font rw_bold
            for idx,item in enumerate(friends):
                $ record=rw_ox.ensure(item)
                fixed:
                    pos (44,246+217*idx)
                    xysize (632,201)
                    add milk xysize (632,201)
                    add rw_avatar(item) pos (25,32) xysize (136,136)
                    text record["name"] pos (184,29) font rw_bold size 31 substitute False
                    text ("%d판  %d승"%(record["ox_games"],record["ox_wins"])) xpos 596 xanchor 1.0 ypos 35 size 24 color rose font rw_bold
                    text ("실력 %d    ·    잠재력 %d"%(record["ox_skill"],record["ox_potential"])) pos (185,93) size 24 color sea
                    add Solid("#eadde8") pos (186,147) xysize (410,13)
                    add Solid("#bcacd9") pos (186,147) xysize (int(410*record["ox_potential"]/100),13)
                    add Solid("#e44870") pos (186,147) xysize (int(410*record["ox_skill"]/100),13)
            text "밤에 방에서 컴퓨터를 켜면 같이 할 수 있어요." xcenter 360 ycenter 934 size 23 color "#7a6074"
