# Keep one set of save IDs and use Ren'Py's persistent language preference.
init -5 python hide:
    import rw_en_story
    with renpy.file("first_day.txt") as original, renpy.file("en_first_day.txt") as translated:
        rw_en_story.bind_opening(original.read().decode("utf-8-sig"), translated.read().decode("utf-8-sig"))

init -5 python:
    import rw_en_story
    import rw_locale
    import rw_en_display

    def rw_refresh_language():
        rw_locale.set_english(_preferences.language == "english")

    def rw_change_language(code):
        rw_locale.set_english(code=="english")
        renpy.change_language(code, force=True, rebuild=True)
        renpy.save_persistent()

    def rw_display(text):
        text=rw_en_story.translate_opening(text)
        if not rw_locale.english() or not rw_en_display.korean(text):
            return text
        return rw_en_display.render(text, getattr(renpy.store,"friends",()) or (), getattr(renpy.store,"hero",""))

    config.language_callbacks["english"].append(rw_refresh_language)
    config.language_callbacks[None].append(rw_refresh_language)
    rw_refresh_language()
    config.replace_text = rw_display

screen rw_language_picker():
    hbox:
        spacing 8
        for code,label in ((None,"한국어"),("english","English")):
            textbutton label:
                id ("rw_english" if code else "rw_korean")
                action Function(rw_change_language,code)
                style "rw_button"
                xysize (167,56)
                padding (8,4)
                background (wine if _preferences.language==code else milk)
                hover_background pink
                text_color ("#fff" if _preferences.language==code else ink)
                text_hover_color "#fff"
                text_size 24
                text_font rw_bold
