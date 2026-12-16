define config.main_menu_music = "audio/title.ogg"
define config.main_menu_music_fadein = 1.3
define rw_tracks = {
    "피아노": ("title.ogg", .86),
    "일상": ("day.ogg", .22),
    "활기": ("upbeat.ogg", .17),
    "개그": ("comic.ogg", .32),
    "공포": ("horror.ogg", .50),
    "긴장": ("suspense.ogg", .67),
    "밤": ("night.mp3", .93),
}
define rw_effects = {
    "당황": ("fluster.wav", .94),
    "놀람": ("surprise.mp3", .94),
    "발견": ("pop.wav", .55),
    "종": ("bell.wav", .83),
    "초인종": ("doorbell.wav", .94),
    "열기": ("latch.wav", .94),
}

init python:
    def rw_music(mood):
        filename,level=rw_tracks[mood]
        renpy.music.play("audio/"+filename,channel="music",loop=True,if_changed=True,
                         fadeout=.65,fadein=.85,relative_volume=level)

    def rw_effect(cue):
        if cue:
            filename,level=rw_effects[cue]
            renpy.music.play("audio/"+filename,channel="sound",loop=False,relative_volume=level)

    def rw_ambience(location,evening):
        if evening:
            return "밤"
        return {"station":"활기","playground":"활기","hill":"피아노","river":"피아노"}.get(location,"일상")

    def rw_cue(row):
        if len(row)>3:
            return row[3],row[4]
        if scene_type=="ai" and actor=="D":
            return "피아노",""
        effect=""
        if rw_role() is not None and not rw_directed():
            if "당황" in body or "아차" in body:
                effect="당황"
            elif rw.expression(body,rw_mood)==3:
                effect="놀람"
        return rw_ambience(place,night),effect

default rw_pending_sound = ""
