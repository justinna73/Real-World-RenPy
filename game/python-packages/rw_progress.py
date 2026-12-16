"""Shared rewards, daily activity limits and capped stats for Real World."""
import rw_life as life

CAP = 100
SECOND_ACTIVITY = 25


def capacity(fitness):
    return 2 if fitness >= SECOND_ACTIVITY else 1


def remaining(done, fitness):
    return max(0,capacity(fitness)-len(done))


def available(kind,done,fitness):
    return kind in life.ACTIVITIES and kind not in done and remaining(done,fitness)>0


def reward(kind,score,difficulty,study,fitness):
    """The same net gain is used on the grade cards and on completion."""
    if kind not in life.ACTIVITIES:
        raise ValueError("Unknown activity")
    grade,base = life.reward(kind,score,difficulty)
    if kind=='job':
        # Calculate in won without floating-point rounding at rate boundaries.
        gain = base + base*min(CAP,max(0,study))//100
    else:
        current = study if kind=='study' else fitness
        gain = min(base,max(0,CAP-current))
    return grade,gain


def finish(kind,score,difficulty,study,fitness,money,done):
    """Any returned result consumes one attempt, even a timeout or early stop."""
    if not available(kind,done,fitness):
        raise ValueError("No attempt available today")
    grade,gain = reward(kind,score,difficulty,study,fitness)
    if kind=='study':
        study+=gain
    elif kind=='fitness':
        fitness+=gain
    else:
        money+=gain
    return study,fitness,money,list(done)+[kind],grade,gain
