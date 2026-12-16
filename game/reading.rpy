# Dynamic lines share one say statement, so Ren'Py's statement IDs cannot
# identify which dialogue a player has read. Persist opaque fingerprints only.
default persistent.rw_seen_lines = set()
default rw_reading_fast = False
default rw_read_version = 0

init python:
    def rw_line_key(index):
        import hashlib, json
        line = rows[index][:3]
        role = line[1].split(":", 1)[0]
        contact = ""
        if scene_type in ("out", "end", "ai", "aside", "fork"):
            if 0 <= partner < len(friends):
                contact = friends[partner]["name"]
        elif role in ("0", "1", "2") and int(role) < len(friends):
            contact = friends[int(role)]["name"]
        identity = (scene_type, rows[0][:3], index, line, contact)
        data = json.dumps(identity, ensure_ascii=False, separators=(",", ":"))
        return hashlib.blake2b(data.encode("utf-8"), digest_size=16).digest()

    def rw_can_skip():
        if not 0 <= pos < len(rows):
            return False
        # Advancing the last line of an incomplete reply would issue a paid
        # continuation. Always leave that step to an explicit player input.
        if rw_generated() and pos == len(rows)-1 and rw_total < rw_needed():
            return False
        return rw_line_key(pos) in persistent.rw_seen_lines

    def rw_finish_line():
        if 0 <= pos < len(rows):
            persistent.rw_seen_lines.add(rw_line_key(pos))

    def rw_restore_reader():
        global rw_reading_fast, rw_read_version
        rw_reading_fast = False
        if not rw_read_version:
            # Older saves retain the actual rows for the current scene.
            # Don't mark the open line or guess what was seen in other scenes.
            for index in range(min(pos, len(rows))):
                persistent.rw_seen_lines.add(rw_line_key(index))
            rw_read_version = 1

style rw_read_button is button:
    padding (0,0)
    background None
    hover_background light
    selected_background pink
    selected_hover_background pink
    insensitive_background None

screen rw_reader(deep, side_panel, long_name):
    $ seen = rw_can_skip()
    $ running = rw_reading_fast=="all" or (rw_reading_fast=="seen" and seen)
    $ halt = SetVariable("rw_reading_fast", False)
    $ begin = SetVariable("rw_reading_fast", "seen")
    $ begin_all = SetVariable("rw_reading_fast", "all")
    $ save_now = [halt] + QuickSave(message="빠른 저장을 마쳤어요.")
    $ load_now = [halt, QuickLoad()]
    $ hide_now = [halt, HideInterface()]
    $ log_now = [halt, ShowMenu("history")]
    key "mousedown_4" action log_now
    key "mousedown_5" action (begin if seen and not running else NullAction())
    key "K_F5" action save_now
    key "K_F9" action load_now
    key "hide_windows" action hide_now
    key "K_SPACE" action (halt if running else Return(True))
    if running:
        key "game_menu" action halt
        key "dismiss" action halt
        timer .060 action Return(True) modal True

    # The bust layout reserves the left part of this edge for the name tag.
    $ narrow = side_panel and long_name
    $ captions = ("읽은 대사","전체 스킵","퀵저장","퀵로드","숨기기") if side_panel else ("읽은 대사 스킵","전체 스킵","빠른 저장","빠른 불러오기","화면 숨기기")
    $ widths = (103,103,82,82,82) if narrow else (115,115,96,96,96) if side_panel else (209,165,162,206,182)
    $ actions = (halt if rw_reading_fast=="seen" else begin,halt if rw_reading_fast=="all" else begin_all,save_now,load_now,hide_now)
    $ icons = ("skip","all","save","load","eye")
    frame:
        xanchor 1.0
        yanchor .5
        pos (1816, (198 if deep else 582 if side_panel else 784))
        padding (8,7)
        background milk
        hbox:
            yalign .5
            spacing 3
            for index in range(5):
                if index:
                    add Solid("#e8c6d0") xysize (2,24) yalign .5
                $ enabled = (seen if index == 0 else FileLoadable(1,page="quick") if index == 3 else True)
                $ active = running and ((index==0 and rw_reading_fast=="seen") or (index==1 and rw_reading_fast=="all"))
                $ caption = ("중지" if side_panel else "스킵 중지") if active else captions[index]
                button:
                    id ("rw_read_skip","rw_all_skip","rw_quicksave","rw_quickload","rw_hide_ui")[index]
                    style "rw_read_button"
                    xysize (widths[index],54)
                    sensitive enabled
                    selected active
                    action actions[index]
                    alt ("읽은 대사 스킵" if index==0 and not running else caption)
                    hbox:
                        align (.5,.5)
                        spacing 10
                        if not side_panel:
                            add Transform("gui/reading/"+("pause" if active else icons[index])+".svg",alpha=1.0 if enabled else .45) yalign .5 xysize (27,27)
                        text caption font rw_bold size (20 if narrow else 22 if side_panel else 24) yalign .5 color ("#ffffff" if active else ink if enabled else "#977584")

screen rw_personal_intro():
    modal True
    add Solid("#fff8f5ea")
    vbox:
        align (.5,.5)
        spacing 19
        text "UNIQUE EVENT" font rw_bold color rose size 112 kerning 5 xalign .5
        text "AI가 생성한 당신만의 이야기입니다." font rw_bold color ink size 32 xalign .5
    key "dismiss" action Return(True)
    timer 2.1 action Return(True) modal True
