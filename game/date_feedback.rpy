# Only the final choice's own reward matters, even if the heart meter is full.
default rw_date_result = None

init python:
    def rw_outing_reward(memory, gain):
        global rw_date_result
        rw_bond(partner, memory, gain)
        rw_date_result = gain if date_event else None

    def rw_date_feedback(gain):
        if gain > 0:
            return "왠지 좋은 느낌이다.", "audio/date_good.wav"
        if gain < 0:
            return "왠지 잘못 선택한 것 같다.", "audio/date_bad.wav"
        return "음… 이게 아닌가?", ""

# Keep the last CG after the actors leave. This is one ordinary narrator line,
# outside both the generated continuation and the award path.
label rw_date_closing:
    $ body, rw_date_sound = rw_date_feedback(rw_date_result)
    $ rw_date_result = None
    if rw_reading_fast=="all":
        return
    $ actor, rw_mood = "N", ""
    $ rows = [(place, actor, body)]
    $ pos = 0
    if not rw_reading_fast or not rw_can_skip():
        $ rw_reading_fast = False
        $ renpy.block_rollback()
        if rw_date_sound:
            $ renpy.music.play(rw_date_sound, channel="sound", loop=False, relative_volume=.92)
        $ rw_say_line()
        $ rw_finish_line()
    $ rows = []
    return
