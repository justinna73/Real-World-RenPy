"""Synthesize the original Real World startup chime with Python alone."""
import array
from math import cos, exp, pi, sin, sqrt, tau
from pathlib import Path
import sys
import wave


RATE = 44100
FRAMES = int(1.6 * RATE)  # The startup animation takes 1.7 seconds.
DEFAULT = Path(__file__).resolve().parents[1] / "game/audio/boot.wav"


def synthesize():
    left = [0.] * FRAMES
    right = [0.] * FRAMES
    # A low pulse, three quick keys, then a soft two-note resolution
    # as the progress bar starts moving again after its pause.
    for at, midi, level, decay, pan in (
        (.015, 50, .56, .21, 0),
        (.060, 69, .72, .25, -.30),
        (.178, 74, .67, .27, .03),
        (.306, 78, .60, .32, .28),
        (.670, 76, .40, .20, -.20),
        (.884, 62, .66, .38, -.12),
        (.920, 81, .53, .32, .16),
    ):
        hz = 440 * 2 ** ((midi - 69) / 12)
        l, r = cos((pan + 1) * pi / 4), sin((pan + 1) * pi / 4)
        start = round(at * RATE)
        for i in range(start, FRAMES):
            t = (i - start) / RATE
            phase = tau * hz * t
            attack = 1 - exp(-t / .009)
            sparkle = .52 * exp(-t / .058) * sin(phase * 2.002)
            tone = sin(phase + sparkle) + .2 * sin(phase * 1.003)
            sample = level * attack * exp(-t / decay) * tone
            left[i] += l * sample
            right[i] += r * sample

    # A subtle stereo reflection and a smooth release, even on headphones.
    echo = round(.083 * RATE)
    for i in range(echo, FRAMES):
        fade = .5 - .5 * cos(pi * min(1, (FRAMES - 1 - i) / (.18 * RATE)))
        left[i] = fade * (left[i] + .14 * right[i - echo])
        right[i] = fade * (right[i] + .14 * left[i - echo])
    rms = sqrt(sum(x*x + y*y for x, y in zip(left, right)) / (2 * FRAMES))
    peak = max(max(map(abs, left)), max(map(abs, right)))
    gain = 32767 * min(.078 / rms, .5 / peak)
    pcm = array.array("h", (round(v * gain) for pair in zip(left, right) for v in pair))
    if sys.byteorder == "big":
        pcm.byteswap()
    return pcm.tobytes()


def write(destination):
    destination.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(destination), "wb") as output:
        output.setparams((2, 2, RATE, FRAMES, "NONE", "not compressed"))
        output.writeframes(synthesize())


if __name__ == "__main__":
    write(Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT)
