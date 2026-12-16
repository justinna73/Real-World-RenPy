"""Contact and map changes. The caller owns the store, saves and RNG."""
import re
import unicodedata


def _mentions(name, others):
    """Match the full name, or an unambiguous given name and Korean particles."""
    name = unicodedata.normalize("NFC", name).strip()
    if not name:
        raise ValueError("Contact has no name")
    pattern = re.escape(name)
    if len(name) >= 3 and not any(p["name"].endswith(name[1:]) for p in others):
        # Do not discard unrelated sentences like '지우개를 빌렸다.'
        pattern += (r"|(?<![가-힣])" + re.escape(name[1:]) +
                    r"(?=님|씨|한테|에게|이랑|랑|하고|까지|부터|처럼|보다|밖에|"
                    r"[은는이가을를와과의도만아야](?![가-힣])|[^가-힣]|$)")
    match = re.compile(pattern)
    return lambda text: match.search(unicodedata.normalize("NFC", text)) is not None


def remove(cast, story, plan, slot):
    """Forget one zero-based slot, keeping other contacts and their date intact."""
    if type(slot) is not int or not 0 <= slot < len(cast):
        raise IndexError("Invalid contact slot")
    remaining = [p for i, p in enumerate(cast) if i != slot]
    mentions = _mentions(cast[slot]["name"], remaining)
    newcast = []
    for role, previous in enumerate(remaining):
        person = dict(previous, role=role)
        person["events"] = [e for e in previous.get("events", ()) if not mentions(e)]
        if "messages" in previous:
            # RINE messages are (day, sent_by_player, body).
            person["messages"] = [m for m in previous["messages"] if not mentions(m[2])]
            if previous.get("unread") and not any(not m[1] for m in person["messages"]):
                person["unread"] = False
        for key in ("bio", "detail", "trait", "hobby"):
            if person.get(key) and mentions(person[key]):
                person[key] = "산책" if key == "hobby" else ""
        newcast.append(person)

    newstory = "\n".join(row for row in story.splitlines() if not mentions(row))
    newplan = None
    if plan:
        target = plan.get("slot")
        if type(target) is int and 0 <= target < len(cast) and target != slot:
            newplan = dict(plan, slot=target - int(target > slot))
    return newcast, newstory, newplan


def roll(rng, spots, size):
    """Map slots appear once each. -1 introduces someone and -2 is a local scene."""
    if type(size) is not int or not 0<=size<=3:
        raise ValueError("Expected zero to three contacts")
    keys=list(dict.fromkeys(s if isinstance(s,str) else s[0] for s in spots))
    new=min(max(0,len(keys)-size), 0 if size==3 else 2 if size else 3)
    values=(list(range(size))+[-1]*new+[-2]*len(keys))[:len(keys)]
    rng.shuffle(values)
    return dict(zip(keys,values))


def restore(roll,slot):
    """Bring a contact back from home without displacing an existing person."""
    if slot in roll.values():
        return
    for empty in (-2,-1):
        for key,value in roll.items():
            if value==empty:
                roll[key]=slot
                return


def move(roll,slot,place):
    """Move a friend's marker to an appointment; relocate a displaced encounter."""
    if place not in roll and place!="living":
        return
    previous=next((k for k,v in roll.items() if v==slot),None)
    if previous==place:
        return
    if previous is None and place in roll and roll[place]!=-2:
        # A home appointment has no regular pin to swap. Reclaim its empty
        # marker first so the new destination's occupant remains on the map.
        restore(roll,slot)
        previous=next((k for k,v in roll.items() if v==slot),None)
    if previous is not None:
        roll[previous]=roll.get(place,-2)
    if place in roll:
        roll[place]=slot
