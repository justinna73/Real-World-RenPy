# Each title view keeps one backdrop while the player is in menus.
define rw_themes = (("hill",False,False),("river",False,True),("station",True,False),("market",True,True))
init python:
    def rw_pick_title():
        import random
        return random.SystemRandom().choice(rw_themes)

    def rw_cast_preview(cast):
        keys=("kit","back","front","color","hair_hue","glasses","uniform","casual","tint","bond")
        return [dict({key:p[key] for key in keys},jiwoo=p.get("jiwoo",False),dating=p.get("dating",False)) for p in cast[:3]]

    def rw_save_title(data):
        if hero:
            data["rw_cast"]=rw_cast_preview(friends)

    def rw_saved_cast():
        import re
        slots=renpy.list_saved_games(regexp=r"^(\d+|quick|auto)-\d+$",fast=True)
        recent=sorted(slots,key=lambda s:(renpy.slot_json(s) or {}).get("_ctime",0),reverse=True)
        for slot in recent:
            try:
                saved=(renpy.slot_json(slot) or {}).get("rw_cast")
                if saved is None:
                    # Earlier versions have no portrait metadata.
                    saved=(renpy.get_save_data(slot) or {}).get("friends",[])
                if saved is not None:
                    return sorted(rw_cast_preview(saved),key=lambda p:(p["dating"],p["bond"]))
            except Exception:
                continue
        return []

    def rw_title_x(size,index):
        # Draw the closest friend last and in the centre.
        return {1:(1340,),2:(1090,1555),3:(912,1736,1320)}[size][index]

    config.save_json_callbacks.append(rw_save_title)
