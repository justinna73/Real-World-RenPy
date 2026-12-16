init python:
    import rw_voice

define rw_stat_icons = ("gui/student/cap.svg", "gui/student/dumbbell.svg", "gui/student/banknote.svg")
define rw_stat_names = ("공부", "체력", "소지금")
define rw_stat_colors = ("#3655a1", "#b3354b", "#147056")

style rw_id_text is default:
    font rw_bold
    size 31
    color ink
    line_spacing 0

screen rw_stats():
    button:
        id "stats_card"
        xysize (680,82)
        background None
        padding (0,0)
        action Show("rw_student")
        fixed:
            xysize (680,82)
            add "gui/student/strip.svg"
            $ numbers=(str(study),str(fitness),format(money,",")+"원")
            for i in range(3):
                $ xx=i*194
                add rw_stat_icons[i] pos (xx+13,12) xysize (58,58)
                text rw_stat_names[i] style "rw_id_text" pos (xx+83,10) color rw_stat_colors[i] size 21
                text numbers[i] style "rw_id_text" pos (xx+83,37) size (28 if len(numbers[i])<=10 else 22) hover_color rose

screen rw_student():
    modal True
    zorder 185
    key "game_menu" action Hide("rw_student")
    add Solid("#22152ccc")
    fixed:
        xysize (1360,824)
        align (.5,.5)
        add "gui/student/card.svg"
        text "서울   ·   하늘고등학교" style "rw_id_text" pos (181,31) size 25 color "#ffe5b9"
        text "학생증" style "rw_id_text" pos (179,67) size 54 kerning 9 color "#fff"
        text rw_date_text() style "rw_id_text" xanchor 1.0 pos (1110,59) size 33 color "#fff8ed"
        textbutton "닫기" style "rw_button" id "student_close" align (1.0,0.0) offset (-55,44) xsize 152 action Hide("rw_student")
        add "images/people/boy.svg" id "student_portrait" pos (57,219) xysize (244,366)
        text "이름" style "rw_id_text" pos (346,222) color "#895769" size 25
        text (hero or "신입생") style "rw_id_text" pos (343,266) size (min(48,252//max(1,len(hero)))) xmaximum 274 substitute False
        for i,entry in enumerate((("학년","1학년"),("학급","3반"),("번호","17번"),("친구","%d명"%len(friends)))):
            text entry[0] style "rw_id_text" pos (346,375+58*i) size 26 color "#895769"
            text entry[1] style "rw_id_text" xanchor 1.0 pos (598,369+58*i)
        text "학번" style "rw_id_text" pos (410,675) size 23 color "#895769"
        text "10317" style "rw_id_text" pos (410,708) size 35 kerning 5
        $ numbers=("%d / 100"%study,"%d / 100"%fitness,format(money,",")+"원")
        for i in range(3):
            $ yy=(303,491,656)[i]
            add rw_stat_icons[i] xpos 716 ycenter yy xysize (96,96)
            $ line_y=yy-20 if i<2 else yy
            text rw_stat_names[i] style "rw_id_text" xpos 841 ycenter line_y color rw_stat_colors[i] size 36
            text numbers[i] style "rw_id_text" xanchor 1.0 xpos 1300 ycenter line_y size (min(54,530//len(numbers[i])))
            if i==0:
                text ("아르바이트 급여 +%d%%"%study) style "rw_id_text" xpos 841 ycenter (yy+36) size 24 color "#684458"
            elif i==1:
                text ("하루 두 가지 활동 가능" if fitness>=25 else "체력 25부터 하루 두 가지 활동 가능") style "rw_id_text" xpos 841 ycenter (yy+36) size 24 color "#684458"
        $ voice_title,voice_summary,_voice_hint=rw_voice.profile(study,fitness,money)
        text voice_title style "rw_id_text" xpos 716 ycenter 734 size 28 color rose
        text voice_summary style "rw_id_text" xpos 716 ycenter 776 size 24 color "#684458"
