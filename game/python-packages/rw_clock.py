"""Shared RINE and computer night timing. Save elapsed time, never system time."""
import hashlib
import time

START = 22*60 + 30
LIMIT = 27*60
SECONDS_PER_MINUTE = 5.0
MAX_SECONDS = (LIMIT - START) * SECONDS_PER_MINUTE
PAGE = 40


def minute(seconds):
    return START + int(min(MAX_SECONDS,max(0,seconds)) // SECONDS_PER_MINUTE)


def stamp(day,seconds):
    value = minute(seconds)
    return day+value//1440, "%02d:%02d" % (value//60 % 24,value % 60)


def restore_seconds(elapsed,old_rate):
    """Keep the previous in-world time, including fractional minutes, on load."""
    if old_rate != SECONDS_PER_MINUTE:
        elapsed = elapsed * SECONDS_PER_MINUTE / old_rate
    return min(MAX_SECONDS,max(0.0,elapsed))


def bedtime(day,name,seed=0):
    # One stable draw per character and evening. Reopening a conversation,
    # loading or reordering contacts must not reroll this time.
    data = ("%d|%d|%s" % (seed,day,name)).encode("utf-8")
    draw = int.from_bytes(hashlib.sha256(data).digest()[:4],"big") % 6
    return (24,24,25,25,26,27)[draw] * 60


def asleep(day,name,seed,elapsed):
    return minute(elapsed) >= bedtime(day,name,seed)


class NightTimer:
    """The monotonic reference lives in this module, outside the save."""
    def __init__(self):
        self.mark = None

    def pause(self):
        self.mark = None

    def tick(self,elapsed,now=None):
        if now is None:
            now = time.monotonic()
        previous,self.mark = self.mark,now
        if previous is None:
            return elapsed
        delta = now-previous
        # Skip a suspended process, including a laptop waking from sleep.
        if 0 < delta <= 2.0:
            return min(MAX_SECONDS,elapsed+delta)
        return elapsed


timer = NightTimer()


def message_stamp(record):
    # Legacy saves contain no time. Their original day is still valid.
    if len(record)>3 and record[3]:
        return record[3]
    return record[0],""


def page(messages,offset,gift_lookup=None):
    """offset zero is the latest page. Group by calendar day across midnight."""
    end = max(0,len(messages)-max(0,offset)*PAGE)
    start = max(0,end-PAGE)
    previous = None
    result = []
    for record in messages[start:end]:
        date,stamp_text = message_stamp(record)
        line = (date if date!=previous else None,record[1],record[2],stamp_text)
        result.append(line if gift_lookup is None else line+(gift_lookup(record),))
        previous = date
    return result,start>0,end<len(messages)
