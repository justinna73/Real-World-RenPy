# The two function keys normally open Ren'Py developer diagnostics.
init 1 python:
    for _rw_command, _rw_key in (("progress_screen", "K_F2"), ("performance", "K_F3")):
        if _rw_key in config.keymap.get(_rw_command, ()):
            config.keymap[_rw_command].remove(_rw_key)

# Install BELOW the input widget. Text and IME events reach the input first.
# Also absorb stray developer hotkeys during RINE replies when no input exists.
define rw_text_guard = ("developer", "console", "director", "reload_game", "launch_editor",
                        "inspector", "full_inspector", "bubble_editor", "choose_renderer")

screen rw_bag_button():
    button:
        id "rw_bag_open"
        xysize (76,70)
        padding (0,0)
        background None
        hover_background None
        action Show("rw_bag")
        alt "가방 열기   F2"
        add "gui/student/pack_button.svg" align (.5,.5)

screen rw_pocket_keys():
    key "K_F2" action Show("rw_bag")
    key "K_F3" action ShowMenu("history")

define config.overlay_screens += ["rw_pocket"]

# Sit above the active play screen and below the modal inventory.
screen rw_pocket():
    zorder 90
    if hero and not main_menu:
        use rw_pocket_keys
        if renpy.get_screen("rw_phone"):
            fixed:
                pos (74,158)
                xysize (76,70)
                use rw_bag_button
        elif renpy.get_screen("rw_arcade_round") or renpy.get_screen("rw_arcade_run"):
            fixed:
                pos (1820,36)
                xysize (76,70)
                use rw_bag_button
        elif any(renpy.get_screen(s) for s in ("rw_choose","rw_prompt","rw_loading","rw_difficulty","rw_result","rw_arcade_ready","choice")):
            fixed:
                pos (1798,38)
                xysize (76,70)
                use rw_bag_button
