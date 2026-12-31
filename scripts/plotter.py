"""Single-stroke lettering, like a pen plotter on an engineering drawing. Baseline y=0, cap height 14."""
BOWL_L = "M0 -4.7A4 4.7 0 1 1 0 -4.69"   # joins a stem on its left (b, p)
BOWL_R = "M8 -4.7A4 4.7 0 1 1 8 -4.71"   # joins a stem on its right (a, d, g)
GLYPHS = {  # char: (width, path)
    "A": (10, "M0 0L5 -14L10 0M1.8 -5H8.2"), "B": (8.6, "M0 0V-14H5A3.4 3.4 0 0 1 5 -7.2H0M5 -7.2A3.6 3.6 0 0 1 5 0H0"),
    "C": (9.6, "M9.6 -11A5.4 7 0 1 0 9.6 -3"), "D": (10.5, "M0 0V-14H3.5A7 7 0 0 1 3.5 0Z"),
    "E": (8, "M8 -14H0V0H8M0 -7.2H6.5"), "I": (0, "M0 0V-14"), "M": (11, "M0 0V-14L5.5 -4L11 -14V0"),
    "P": (8.8, "M0 0V-14H5A3.8 3.8 0 0 1 5 -6.4H0"), "R": (9, "M0 0V-14H5A3.8 3.8 0 0 1 5 -6.4H0M4.5 -6.4L9 0"),
    "S": (8.8, "M8.6 -11.6C8 -13.4 6.6 -14 4.6 -14C2 -14 .4 -12.6 .4 -10.6C.4 -6 8.8 -8.4 8.8 -3.6C8.8 -1.4 7.2 0 4.6 0C2.2 0 .5 -.9 0 -2.8"),
    "T": (9, "M0 -14H9M4.5 -14V0"),
    "W": (14, "M0 -14L3.5 0L7 -11L10.5 0L14 -14"),
    "a": (8, "M8 -9.4V0" + BOWL_R), "b": (8, "M0 -14V0" + BOWL_L), "c": (7.2, "M7.2 -7.8A4 4.7 0 1 0 7.2 -1.6"),
    "d": (8, "M8 -14V0" + BOWL_R), "e": (8, "M0 -4.9H8A4 4.7 0 1 0 7 -1.7"), "f": (4.8, "M5 -14C3 -14 2 -13 2 -11V0M0 -9.4H4.6"),
    "g": (8, "M8 -9.4V1C8 4 6.5 5 4 5C2.3 5 1.2 4.5 .5 3.6" + BOWL_R),
    "h": (7.2, "M0 -14V0M0 -5.5C0 -8 1.6 -9.4 3.8 -9.4C6.2 -9.4 7.2 -8 7.2 -5.8V0"), "i": (0, "M0 -9.4V0M0 -13.2V-12.6"),
    "k": (7, "M0 -14V0M6.5 -9.4L0 -3.6M2.4 -5.7L7 0"), "l": (0, "M0 -14V0"),
    "m": (11.6, "M0 -9.4V0M0 -5.8C0 -8 1.2 -9.4 3 -9.4C5 -9.4 5.8 -8 5.8 -6V0M5.8 -5.8C5.8 -8 7 -9.4 8.8 -9.4C10.8 -9.4 11.6 -8 11.6 -6V0"),
    "n": (7.2, "M0 -9.4V0M0 -5.5C0 -8 1.6 -9.4 3.8 -9.4C6.2 -9.4 7.2 -8 7.2 -5.8V0"), "o": (8, "M4 -9.4A4 4.7 0 1 1 3.99 -9.4Z"),
    "p": (8, "M0 -9.4V5" + BOWL_L), "r": (4.4, "M0 -9.4V0M0 -5.5C0 -8 1.6 -9.4 4.4 -9.4"),
    "s": (6.3, "M6 -7.8C5.5 -9 4.5 -9.4 3.2 -9.4C1.4 -9.4 .3 -8.5 .3 -7.1C.3 -4 6.3 -5.6 6.3 -2.4C6.3 -.9 5.1 0 3.2 0C1.5 0 .4 -.6 0 -1.9"),
    "t": (5, "M2 -12.5V-2.5C2 -.8 3 0 5 0M0 -9.4H4.8"), "u": (7.2, "M0 -9.4V-3.6C0 -1.4 1 0 3.4 0C5.6 0 7.2 -1.4 7.2 -3.9M7.2 -9.4V0"),
    "v": (7.4, "M0 -9.4L3.7 0L7.4 -9.4"), "w": (11.2, "M0 -9.4L2.8 0L5.6 -8L8.4 0L11.2 -9.4"),
    "x": (7, "M0 -9.4L7 0M7 -9.4L0 0"), "y": (7.6, "M0 -9.4L3.9 0M7.6 -9.4L3 2.6C2.4 4.3 1.6 5 0 5"), "z": (7, "M0 -9.4H7L0 0H7"),
}


def plot(text, x, y, scale, color, weight=2.6, draw=None):
    """Lettering at (x, y). draw=(start, per_letter) seconds makes the pen write it once on load."""
    out, cx, n = [], 0, 0
    for ch in text:
        if ch == " ":
            cx += 7
            continue
        width, d = GLYPHS[ch]
        style = f' class="pen" style="animation-delay:{draw[0] + n * draw[1]:.2f}s"' if draw else ""
        out.append(f'<path pathLength="1" d="{d}" transform="translate({cx:.1f})"{style}/>')
        cx += width + 3.6
        n += 1
    return (f'<g transform="translate({x} {y}) scale({scale})" fill="none" stroke="{color}" stroke-width="{weight / scale:.2f}" '
            f'stroke-linecap="round" stroke-linejoin="round">{"".join(out)}</g>')


def plot_width(text, scale):
    return (sum(7 if c == " " else GLYPHS[c][0] + 3.6 for c in text) - 3.6) * scale
