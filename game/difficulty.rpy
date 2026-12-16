define rw_level_inks = ("#236351","#345a9c","#b0324a","#674095")
define rw_level_stat = {"job":"소지금", "study":"공부", "fitness":"체력"}

transform rw_card_lift:
    subpixel True
    on hover:
        easeout .12 yoffset -7
    on idle:
        easein .13 yoffset 0

screen rw_difficulty(kind):
    modal True
    style_prefix "rw"
    default reward_page=0
    $ highest=rw_level(kind)
    $ current={"study":study,"fitness":fitness,"job":money}[kind]
    $ progress_info=("공부 %d   ·   급여 +%d%%"%(study,study) if kind=="job" else rw_level_stat[kind]+" %d / 100"%current)
    $ count=4 if highest>=4 else 3
    $ panel_width=384*count+76
    add Solid("#241633c2")
    key "game_menu" action (SetScreenVariable("reward_page",0) if reward_page else Return(0))
    fixed:
        align (.5,.5)
        xysize (panel_width,806)
        add milk xysize (panel_width,806)
        text life.ACTIVITIES[kind][1] pos (54,37) color rose font rw_bold size 26
        if not reward_page:
            text "난이도 선택" pos (51,78) style "rw_title"
            text progress_info pos (380,99) style "rw_small"
            textbutton "활동 다시 고르기" id "level_back" pos (panel_width-52,52) xanchor 1.0 background wine text_color "#fff" action Return(0)
            add Solid("#efd1d9") pos (52,168) xysize (panel_width-104,2)
            for lv in range(1,count+1):
                $ xx=52+384*(lv-1)
                $ possible=lv<=highest
                $ tone=rw_level_inks[lv-1]
                $ hint="  ·  ".join(s.strip() for s in arc_hints[kind][lv-1].split("·"))
                button:
                    id ("level_info_"+str(lv))
                    pos (xx,193)
                    xysize (356,63)
                    padding (0,0)
                    background None
                    hover_background light
                    action SetScreenVariable("reward_page",lv)
                    hbox:
                        align (.5,.5)
                        spacing 10
                        add "gui/rank/info.svg" xysize (35,35)
                        text "보상 보기" size 25 font rw_bold color "#963750" yalign .5
                button:
                    id ("level_"+str(lv))
                    pos (xx,278)
                    xysize (356,460)
                    padding (0,0)
                    background None
                    hover_background None
                    sensitive possible
                    action Return(lv)
                    at rw_card_lift
                    fixed:
                        xysize (356,460)
                        add ("gui/rank/level_%d.svg"%lv)
                        if not possible:
                            add "gui/rank/lock.svg"
                        text rw_level_names[lv-1] xcenter 178 ycenter 270 size 38 font rw_bold color (tone if possible else "#fff")
                        text hint xmaximum 324 xcenter 178 ycenter 318 text_align .5 line_spacing 3 size 23 color (ink if possible else "#fff3fa")
                        text arcade.clock_hint(kind,lv) xcenter 178 ycenter 354 size 22 color (tone if possible else "#fff3fa")
                        if possible:
                            text "도전하기" xcenter 178 ycenter 406 font rw_bold size 27 color tone
                        else:
                            $ need=life.UNLOCKS[kind][lv-2]
                            $ condition=("최고 소지금 "+format(need,",")+"원" if kind=="job" else rw_level_stat[kind]+" "+str(need)+" 이상")
                            text condition xcenter 178 ycenter 406 font rw_bold size 23 color "#fff"
        else:
            text (rw_level_names[reward_page-1]+"  ·  등급별 보상") style "rw_title" pos (51,78)
            textbutton "닫기" id "level_info_back" xanchor 1.0 pos (panel_width-52,52) background wine text_color "#fff" action SetScreenVariable("reward_page",0)
            add Solid("#efd1d9") pos (52,168) xysize (panel_width-104,2)
            text (arc_hints[kind][reward_page-1]+"   /   "+arcade.clock_hint(kind,reward_page)) pos (53,210) size 29 font rw_bold
            text progress_info xanchor 1.0 pos (panel_width-55,215) style "rw_small"
            $ tile=(panel_width-164)//5
            for i,grade in enumerate(life.GRADES):
                $ score=(100,90,70,50,0)[i]
                $ gain=rw_progress.reward(kind,score,reward_page,study,fitness)[1]
                $ score_range=("100점","90점","70~80점","50~60점","0~40점")[i]
                $ success_range=("10회","9회","7~8회","5~6회","0~4회")[i]
                fixed:
                    pos (52+(tile+15)*i,290)
                    xysize (tile,338)
                    add (rw_mint if i==0 else light) xysize (tile,338)
                    add ("gui/rank/%s.svg"%grade) xcenter (tile//2) ypos 15
                    text ("성공 "+success_range) xcenter (tile//2) ypos 161 color ink font rw_bold size 25
                    text score_range xcenter (tile//2) ypos 198 color "#74405a" size 22
                    text ("+"+format(gain,",")+"원" if kind=="job" else rw_level_stat[kind]+" +"+str(gain)) xcenter (tile//2) ypos 245 font rw_bold size 30 color (sea if i==0 else ink)
                    text (("총 "+format(current+gain,",")+"원") if kind=="job" else "총 %d / 100"%(current+gain)) xcenter (tile//2) ypos 292 size 21 color "#74405a"
            if kind!="fitness":
                text "제한 시간이 다 되면 즉시 종료돼요. 남은 횟수는 모두 실패로 계산해요." pos (54,652) color rose size 24
            if reward_page>highest:
                $ need=life.UNLOCKS[kind][reward_page-2]
                text (("최고 소지금 "+format(need,",")+"원" if kind=="job" else rw_level_stat[kind]+" "+str(need))+"부터 도전할 수 있어요.") style "rw_small" pos (54,703)
            else:
                if kind=="job":
                    text "공부 1점마다 급여가 1% 올라요. 위 금액은 보너스를 포함한 실제 급여예요." style "rw_small" pos (54,703)
                elif kind=="fitness":
                    text "체력은 최대 100점이에요. 25점에 도달하는 날부터 하루에 두 가지 활동을 할 수 있어요." style "rw_small" pos (54,703)
                else:
                    text "공부는 최대 100점이에요. 1점마다 아르바이트 급여가 1% 올라요." style "rw_small" pos (54,703)
