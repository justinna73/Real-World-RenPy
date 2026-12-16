transform rw_card_arrive:
    subpixel True
    alpha .0 zoom .65
    easeout .28 alpha 1. zoom 1.04
    easein .16 zoom 1.

transform rw_wipe:
    alpha .0
    xoffset -480
    easein .22 alpha .5
    easeout .52 alpha .0 xoffset 500

screen rw_discovery(loc):
    modal True
    style_prefix "rw"
    add Solid("#1b1827c7")
    frame:
        at rw_card_arrive
        align (.5,.5)
        background milk
        padding (44,37)
        vbox:
            spacing 19
            text "새로운 장소 발견" xalign .5 size 30 color rose font rw_bold
            text rw.PLACES[loc] style "rw_title" xalign .5
            fixed:
                xysize (960,438)
                add rw_bg(loc,True) xysize (960,438) fit "cover"
                add Solid("#fff7d5") xysize (90,438) xalign .5 at rw_wipe
            textbutton "지도에 추가됨" id "discover_ok" style "rw_primary" action Return(True) xalign .5 xsize 380
    key "dismiss" action Return(True)

screen rw_result():
    modal True
    style_prefix "rw"
    add Solid("#190e2c99")
    frame:
        align (.5,.5)
        background milk
        padding (72,41)
        vbox:
            xsize 730
            spacing 20
            text (life.ACTIVITIES[activity][1]+"   /   "+rw_level_names[difficulty-1]) xalign .5 size 30 font rw_bold
            add ("gui/rank/"+grade+".svg") xysize (240,240) xalign .5 at rw_card_arrive
            text (("시간 종료    " if rw_arcade_timed_out else "")+str(score)+"점") style "rw_title" xalign .5
            text ("성공 %d회    /    실패 %d회"%(score//10,10-score//10)) xalign .5 size 26 color ink
            text (rw_gain_log or day_log) xalign .5 color rose font rw_bold
            if activity=="job":
                text ("공부 보너스 +%d%% 포함   ·   소지금 %s원"%(study,format(money,","))) style "rw_small" xalign .5
            elif activity=="study":
                text ("공부 %d / 100   ·   아르바이트 급여 +%d%%"%(study,study)) style "rw_small" xalign .5
            else:
                text ("체력 %d / 100"%fitness) style "rw_small" xalign .5
            if new_level:
                text (rw_level_names[rw_level(activity)-1]+" 난이도 해금") size 27 color sea xalign .5
            if rw_done_today and rw_progress.remaining(rw_done_today,fitness):
                text ("체력 25 달성! 오늘부터 활동을 하나 더 할 수 있어요." if rw_bonus_unlocked else "오늘은 다른 활동을 하나 더 할 수 있어요.") size 25 color sea xalign .5
                hbox:
                    spacing 18
                    textbutton "집으로 돌아가기" background light id "go_home" xsize 356 action Return(True)
                    textbutton "다른 활동 고르기" style "rw_primary" id "try_another" xsize 356 action Return("another")
            else:
                textbutton "집으로 돌아가기" style "rw_primary" id "go_home" xfill True action Return(True)
