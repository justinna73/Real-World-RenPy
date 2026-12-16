# Compatibility for saves inside the previous follow-up scene. New outings use
# the prepared endings in events.rpy and never enter this old branch.
default rw_fork_tail=""
default rw_fork_raw=""
default rw_fork_options=[]
default rw_fork_count=0

init python:
    import rw_forks
    import rw_forks_local

    def rw_fork_context(lines):
        return "\n".join(line[1].partition(":")[0]+" "+line[2] for line in lines[-9:])[-450:]

    def rw_fork_receive():
        global rw_story_offset,rw_fork_raw,rw_fork_options,rw_fork_count,rw_total
        packet=rw.story_chunk(rw_story_token,rw_story_offset)
        if packet is None:
            return
        ok,raw,rw_story_offset,done=packet
        if done:
            rw_story_close()
        if not ok:
            renpy.notify(raw)
            return
        rw_fork_raw+=raw
        main,choices=rw_forks.parse(rw_fork_raw,written)
        if done:
            rw_fork_options=choices
            rw_fork_raw=""
            if not choices and not rw_fork_count:
                return
        for role,text in main[rw_fork_count:]:
            rows.append((place,role,text))
            rw_total+=rw.count(text)
        rw_fork_count=len(main)

    def rw_fork_offline():
        global rw_fork_options,rw_total
        main,rw_fork_options=rw_forks_local.build(written,place,friends[partner],day,rw_fork_tail)
        for role,text in main:
            rows.append((place,role,text))
            rw_total+=rw.count(text)

    def rw_fork_finish(index):
        caption,ending,memory=rw_fork_options[index]
        rw_bond(partner,"내가 한 말 ‘"+written[:36]+"’ · "+memory[:70],0,"관계")
        return [(place,"P",caption)]+[(place,role,text) for role,text in ending]

label rw_fork_start:
    $ rw_pairs=[]
    $ opts=[]
    $ rw_suggestions=[]
    $ rw_fork_options=[]
    $ rw_fork_count=0
    $ rw_fork_raw=chat_note=""
    $ rw_story_offset=0
    $ rw_story_token=""
    $ rows=[(place,"P",written)]
    $ scene_type="fork"
    if rw.connected():
        $ rw_story_token=rw.start_story(rw_forks.request(written,place,friends[partner],day,rw_fork_tail,hero,rw_voice.profile(study,fitness,money)[2],rw_context()))
    jump rw_begin

label rw_fork_more:
    while rw_story_token:
        if not rw_story_ready():
            call screen rw_loading(True)
            if not _return:
                $ rw_story_close()
                jump rw_fork_more
        $ rw_fork_receive()
        if pos<len(rows):
            if pos==1 and not rw_reading_fast:
                call screen rw_personal_intro
            jump rw_read_page
    if not rw_fork_options:
        $ rw_fork_raw=""
        $ rw_fork_offline()
        jump rw_read_page
    $ rw_reading_fast=False
    $ rw_fork_tail=rw_fork_context(rows)
label rw_fork_pick:
    call screen rw_choose("어떻게 할까?",[(i,item[0]) for i,item in enumerate(rw_fork_options)])
    if not isinstance(_return,int) or not 0<=_return<len(rw_fork_options):
        jump rw_fork_pick
    $ rows=rw_fork_finish(_return)
    $ rw_fork_tail=written=""
    $ rw_fork_options=[]
    $ rw_fork_count=0
    $ scene_type="end"
    jump rw_begin
