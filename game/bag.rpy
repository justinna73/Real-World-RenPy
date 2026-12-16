define 5 rw_gift_icons = tuple("gui/gifts/"+x+".svg" for x in life.GIFT_ICONS)
define 5 rw_gift_info = life.GIFT_INFO

define rw_bag_menu = (
    ("휴대폰","phone","#236452"),
    ("학생증","student","#305186"),
    ("친구 수첩","contacts","#674283"),
    ("선물","present","#963654"),
)

init python:
    def rw_gift_rows(category,shop):
        contents=[i for i in range(len(life.GIFTS)) if (shop or bag_items[i]>0)
                  and (not category or life.gift_category(i)==category)]
        return sorted(contents,key=life.gift_tier) if category else contents

transform rw_bag_lift:
    subpixel True
    on hover:
        easeout .13 yoffset -8
    on idle:
        easein .13 yoffset 0

screen rw_bag():
    modal True
    zorder 100
    style_prefix "rw"
    $ rw_mobile_action=([Hide("rw_bag"),Jump("rw_apps_menu")] if renpy.get_screen("rw_night_menu") else [Hide("rw_bag"),Return(("apps",None))] if renpy.get_screen("rw_phone") and not rw.checking() and renpy.get_screen_variable("mode",screen="rw_phone")=="chat" else Show("rw_apps"))
    if renpy.get_screen("rw_map"):
        $ rw_mobile_action=[Hide("rw_bag"),Return("apps")]
    default inventory=False
    default gift_slot=-1
    default gift_filter=""
    key "game_menu" action (SetScreenVariable("inventory",False) if inventory else Hide("rw_bag"))
    key "K_F2" action Hide("rw_bag")
    if inventory:
        use rw_gift_browser("bag",gift_filter,gift_slot)
    else:
        add Solid("#28162eae")
        fixed:
            align (.5,.5)
            xysize (1310,550)
            add milk xysize (1310,550)
            add "gui/student/pack_button.svg" pos (52,45)
            text "내 가방" pos (145,46) style "rw_title"
            textbutton "닫기" id "bag_close" pos (1106,45) xsize 150 background wine text_color "#fff" action Hide("rw_bag")
            for n,entry in enumerate(rw_bag_menu):
                $ choice,label_id,tone=entry
                button:
                    id ("bag_"+label_id if n!=3 else "bag_gifts")
                    alt choice
                    pos (51+n*308,153)
                    xysize (284,336)
                    padding (0,0)
                    background None
                    hover_background None
                    action (rw_mobile_action,Show("rw_student"),Show("rw_book"),SetScreenVariable("inventory",True))[n]
                    at rw_bag_lift
                    fixed:
                        xysize (284,336)
                        add ("gui/bag/"+label_id+".svg")
                        text choice xcenter 142 ycenter 282 font rw_bold size 34 color tone

screen rw_gift_shop():
    modal True
    default gift_slot=-1
    default gift_filter=""
    key "game_menu" action Return()
    use rw_gift_browser("shop",gift_filter,gift_slot)

screen rw_gift_browser(mode,category,requested):
    style_prefix "rw"
    $ shop=mode=="shop"
    $ picking=mode=="present"
    $ items=rw_gift_rows(category,shop)
    $ slot=requested if requested in items else (items[0] if items else -1)
    $ tabs=("",)+tuple(life.GIFT_CATEGORIES)
    add Solid("#27162ec2")
    fixed:
        xysize (1500,860)
        align (.5,.5)
        yoffset (46 if shop else 0)
        add milk xysize (1500,860)
        if shop:
            add "gui/gifts/awning.svg" ypos -92
        text ("선물 가게" if shop else "선물 고르기" if picking else "내 선물") pos (46,48) style "rw_title"
        if shop:
            hbox:
                pos (358,57)
                spacing 12
                add "gui/student/cap.svg" xysize (47,47)
                text str(study) font rw_bold color "#3655a1" yalign .5 size 30
                null width 12
                add "gui/student/dumbbell.svg" xysize (47,47)
                text str(fitness) font rw_bold color rose yalign .5 size 30
                null width 12
                add "gui/student/banknote.svg" xysize (47,47)
                text (format(money,",")+"원") font rw_bold color sea yalign .5 size 30
        hbox:
            xanchor 1.0
            pos (1454,47)
            spacing 15
            if shop:
                textbutton "가방 열기" id "shop_bag" background light action Show("rw_bag")
                textbutton "나가기" id "shop_back" background wine text_color "#ffffff" action Return()
            elif picking:
                textbutton "취소" id "present_cancel" background wine text_color "#ffffff" action Return(-1)
            else:
                textbutton "가방으로" id "bag_back" background light action SetScreenVariable("inventory",False)
                textbutton "닫기" id "bag_close" background wine text_color "#ffffff" action Hide("rw_bag")
        add Solid("#eac6ce") pos (46,139) xysize (1408,2)
        if not shop and not any(bag_items):
            vbox:
                align (.5,.59)
                spacing 17
                add "gui/bag/present.svg" xysize (213,252) xalign .5
                text "아직 선물이 없어요." font rw_bold size 38 xalign .5
                text "선물 가게에서 산 물건이 여기에 담겨요." style "rw_small" xalign .5
        else:
            hbox:
                pos (46,163)
                spacing 8
                for tab_index,tab in enumerate(tabs):
                    textbutton (tab or "전체"):
                        id (mode+"_tab_"+str(tab_index))
                        xysize ((838-8*(len(tabs)-1))//len(tabs),65)
                        padding (4,4)
                        background (wine if category==tab else light)
                        text_color ("#fff" if category==tab else ink)
                        text_size (21 if len(tab)>4 else 25)
                        action [SetScreenVariable("gift_filter",tab),SetScreenVariable("gift_slot",-1)]
            if items:
                viewport:
                    pos (46,249)
                    xysize (838,572)
                    mousewheel True
                    draggable True
                    scrollbars "vertical"
                    vscrollbar_xsize 13
                    vscrollbar_base_bar Solid("#efd9df")
                    vscrollbar_thumb Solid("#d35371")
                    vscrollbar_unscrollable "hide"
                    vbox:
                        spacing 12
                        for start_at in range(0,len(items),5):
                            hbox:
                                spacing 11
                                for idx in items[start_at:start_at+5]:
                                    $ locked=shop and not life.gift_can_buy(idx,money,study,fitness)
                                    $ marked=slot==idx
                                    $ product=life.GIFTS[idx][0]
                                    button:
                                        id (mode+"_item_"+str(idx))
                                        alt product
                                        xysize (153,157)
                                        padding (0,0)
                                        background (wine if marked else Transform("gui/bag/tile.svg",xysize=(153,157)))
                                        hover_background (wine if marked else rw_mint)
                                        action SetScreenVariable("gift_slot",idx)
                                        fixed:
                                            xysize (153,157)
                                            add Transform(rw_gift_icons[idx],alpha=.45 if locked else 1.0) xcenter 76 ypos 2 xysize (103,103)
                                            if locked:
                                                add "gui/bag/lock.svg" pos (108,6) xysize (38,38)
                                            text product xcenter 76 ycenter 113 font rw_bold size (16 if rw_locale.english() or len(product)>8 else 18) color ("#fff" if marked else ink)
                                            text (format(life.GIFTS[idx][1],",")+"원" if shop else str(bag_items[idx])+"개") xcenter 76 ycenter 137 size 18 font rw_bold color ("#ffc9d6" if marked else rose)
                use rw_gift_detail(mode,slot)
            else:
                text "이 분류에는 보관 중인 선물이 없어요." align (.5,.6) font rw_bold size 32

screen rw_gift_detail(mode,idx):
    style_prefix "rw"
    $ title,price,base=life.GIFTS[idx]
    fixed:
        pos (914,163)
        xysize (540,658)
        add "gui/bag/details.svg"
        add rw_gift_icons[idx] xcenter 270 ypos 9 xysize (211,211)
        vbox:
            pos (22,22)
            spacing 5
            text life.gift_category(idx) size 21 color rose font rw_bold
            text ("%d단계"%life.gift_tier(idx)) size 21 color "#996477"
        text ("보유 %d개"%bag_items[idx]) xanchor 1.0 pos (518,22) size 21 color sea font rw_bold
        text title xcenter 270 ycenter 246 size (32 if rw_locale.english() else 38) font rw_bold
        text rw_gift_info[idx] xcenter 270 ycenter 319 xmaximum 469 text_align .5 size 24 line_spacing 4
        if mode=="shop":
            $ can_buy,status_label,status_text,buy_label=life.gift_offer(idx,money,study,fitness)
            $ status_color=sea if can_buy else rose
            text "가격" xpos 31 ycenter 413 size 26
            text (format(price,",")+"원") xpos 507 ycenter 413 xanchor 1.0 size 34 font rw_bold
            text "필요" xpos 31 ycenter 465 size 23
            text life.gift_condition(idx) id "shop_requirements" xpos 507 ycenter 465 xanchor 1.0 xmaximum 410 size 22 font rw_bold
            text status_label xpos 31 ycenter 517 size 23 color status_color
            text status_text id "shop_balance" xpos 507 ycenter 517 xanchor 1.0 xmaximum 410 size 22 font rw_bold color status_color
            textbutton buy_label:
                id "shop_buy"
                style "rw_primary"
                insensitive_background light
                text_insensitive_color "#884458"
                xysize (476,75)
                pos (32,560)
                sensitive can_buy
                action Function(rw_buy,idx)
        elif mode=="present":
            text "이 선물을 건넬까요?" xcenter 270 ycenter 446 font rw_bold size 32
            text "가방에서 한 개를 꺼냅니다." xcenter 270 ycenter 501 style "rw_small"
            textbutton "선물 주기" id "present_give" style "rw_primary" xysize (476,75) pos (32,560) action Return(idx)
        else:
            text ("보관 중인 수량   %d개"%bag_items[idx]) xcenter 270 ycenter 467 font rw_bold size 32
            text ("오늘은 이미 선물을 건넸어요." if gifted else "하루에 한 명에게 한 개만 줄 수 있어요.") xcenter 270 ycenter 540 style "rw_small"

# This viewer only changes its own screen variables. Opening a thread does not
# mark it as read, select a nighttime contact or change a pending appointment.
screen rw_phone_view():
    modal True
    key rw_text_guard action NullAction()
    zorder 135
    style_prefix "rw"
    default thread=-1
    default earlier=0
    $ view_day,view_clock=rw_clock_stamp()
    $ active=0<=thread<len(friends)
    $ contact=friends[thread] if active else None
    $ booked=bool(plan and 0<=plan["slot"]<len(friends) and (not active or plan["slot"]==thread))
    key "game_menu" action (SetScreenVariable("thread",-1) if active else Hide("rw_phone_view"))
    key "K_F2" action Hide("rw_phone_view")
    add Solid("#1b1427ad")
    fixed:
        align (.5,.5)
        xysize (720,1020)
        add "gui/rw/phone.svg"
        use rw_phone_status(view_day,view_clock)
        text "RINE" pos (55,74) size 45 font "DejaVuSans.ttf" bold True color sea
        if active:
            hbox:
                xcenter 348
                ycenter 103
                spacing 13
                add rw_avatar(contact) xysize (60,60)
                text contact["name"] yalign .5 font rw_bold size 30 substitute False
            textbutton "목록" id "view_inbox" pos (539,68) text_size 25 background None text_color sea action SetScreenVariable("thread",-1)
        else:
            text "대화 목록" xcenter 360 ycenter 103 size 31 font rw_bold
        if booked:
            $ when=rw_date_text(plan["day"])
            $ whom=friends[plan["slot"]]["name"]
            frame:
                pos (42,175)
                xysize (636,122)
                padding (23,14)
                background rw_mint
                vbox:
                    spacing 7
                    text (("데이트" if plan.get("date") else "약속")+"    ·    "+when) color sea size 24 font rw_bold
                    text (whom+"   /   "+rw_spot_label(plan["place"])+"  "+plan.get("time","")) size 29 font rw_bold substitute False
        else:
            text "예정된 약속이 없어요." pos (54,191) style "rw_small"
        $ top=318 if booked else 253
        if not friends:
            vbox:
                xcenter 360
                ycenter 512
                spacing 18
                text "아직 연락처가 없어요." font rw_bold size 33 xalign .5
                text "새 친구를 만나면 여기에 표시돼요." style "rw_small" xalign .5
        elif not active:
            vbox:
                pos (42,top)
                spacing 16
                for idx,person in enumerate(friends):
                    $ preview=rw_display(life.last_text(person) or "아직 대화가 없어요.")
                    button:
                        id ("view_contact_"+str(idx))
                        xysize (636,147)
                        padding (17,16)
                        background (rw_mint if person.get("unread") else light)
                        hover_background milk
                        action [SetScreenVariable("earlier",0),SetScreenVariable("thread",idx)]
                        hbox:
                            spacing 20
                            add rw_avatar(person) xysize (112,112)
                            vbox:
                                yalign .5
                                spacing 11
                                text (person["name"]+("   ·   새 메시지" if person.get("unread") else "")) font rw_bold size 28 color sea substitute False
                                text (preview[:16]+("…" if len(preview)>16 else "")) size 24 substitute False
        elif not contact.get("messages"):
            text "아직 주고받은 메시지가 없어요." xcenter 360 ycenter 512 size 29
        else:
            viewport:
                pos (42,top)
                xysize (636,832-top)
                mousewheel True
                draggable True
                yinitial 1.0
                use rw_rine_bubbles(contact,earlier)
        add Solid("#efd8df") pos (42,852) xysize (636,2)
        textbutton "홈 화면" id "view_rine_close" style "rw_primary" pos (62,882) xysize (596,70) action Hide("rw_phone_view")
