screen rw_present_picker():
    modal True
    default gift_slot=-1
    default gift_filter=""
    key "game_menu" action Return(-1)
    use rw_gift_browser("present",gift_filter,gift_slot)
