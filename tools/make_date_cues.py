"""Build the original date-ending cues using the project's stereo renderer."""
import numpy as np

from make_cues import RATE, TAU, bell, place, write


def sparkle():
    t = np.arange(round(1.22 * RATE)) / RATE
    stereo = np.zeros((len(t), 2))
    # A syncopated D major flourish, with a softer glint above the final D.
    for at, note, gain, pan, decay in (
        (.008, 74, .93, -.25, .13), (.094, 78, .8, .14, .15),
        (.167, 81, .8, -.1, .19), (.283, 86, 1., .19, .29),
        (.305, 78, .32, -.21, .24), (.338, 93, .16, -.33, .16),
    ):
        bell(stereo, t, at, note, gain, pan, decay)
    return stereo


def boing():
    t = np.arange(round(1.08 * RATE)) / RATE
    stereo = np.zeros((len(t), 2))
    # A sliding rubbery twang followed by a smaller rebound an octave lower.
    for at, base, gain, pan in ((.008, 151, 1., -.14), (.396, 75.5, .88, .15)):
        u = np.maximum(0, t - at)
        wobble = .31 * np.sin(TAU * u * 8.5) * np.exp(-u * 6.)
        hz = base * (1. + 1.18 * np.exp(-u * 9.) + wobble)
        phase = TAU * np.cumsum(np.where(u > 0, hz, 0.)) / RATE
        attack = (1. - np.exp(-u * 290.)) ** 2
        voice = np.sin(phase) + .56 * np.sin(phase * 2.) + .18 * np.sin(phase * 3.)
        place(stereo, voice * attack * np.exp(-u * 5.9) * gain, pan)
    return stereo


if __name__ == "__main__":
    write("date_good.wav", sparkle())
    write("date_bad.wav", boing())
