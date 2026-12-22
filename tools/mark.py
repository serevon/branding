"""Generate every SEREVON brand file. Usage: python3 tools/mark.py <outline-binary>

The mark is the DSD S: a capital S filled only with vertical pulse columns from a
first-order 1-bit sigma-delta modulator, the method DSD uses to encode sound.
Numbers come from RFC-0002 (serevon/serevon docs/rfc/0002-brand.md).
"""
import math
import subprocess
import sys

BONE, BLACK = "#F2EDE4", "#111111"
TAGLINE = "A native macOS music player for people who own their music and care how it sounds."
FONT = "fonts/Michroma-Regular.ttf"
RX, RY, STROKE = 112, 82, 104          # bowls 224 x 164, on a 512 square
CUT_TOP_X, CUT_BOTTOM_X = 352, 160     # terminals cut straight, on the pulse grid
COL, X0, PERIOD = 4, 48, 416           # 4-unit columns from x 48 to 464


def centerline(t0=-8, t1=172, n=1400):
    top, bot = (256, 256 - RY), (256, 256 + RY)
    pts = []
    for i in range(n + 1):  # top bowl: past the upper-right cut, over the top, down to the middle
        th = math.radians(t0 + (-270 - t0) * i / n)
        pts.append((top[0] + RX * math.cos(th), top[1] + RY * math.sin(th)))
    for i in range(1, n + 1):  # bottom bowl: round the right, past the lower-left cut
        th = math.radians(-90 + (t1 + 90) * i / n)
        pts.append((bot[0] + RX * math.cos(th), bot[1] + RY * math.sin(th)))
    return pts


def letter_outline():
    """The S as one filled shape: a stroked path renders seams in masks."""
    pts, left, right = centerline(), [], []
    for i, (x, y) in enumerate(pts):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        n = math.hypot(dx, dy)
        nx, ny = -dy / n, dx / n
        left.append((x + nx * STROKE / 2, y + ny * STROKE / 2))
        right.append((x - nx * STROKE / 2, y - ny * STROKE / 2))
    ring = left[::3] + [left[-1]] + right[::-1][::3] + [right[0]]
    return "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in ring) + " Z"


def pulse_columns():
    """One period of the 1-bit stream; the pattern repeats every PERIOD units."""
    cols, acc = [], 0.0
    for x in range(X0, X0 + PERIOD, COL):
        acc += 0.60 + 0.32 * math.sin(2 * math.pi * (x - X0) / PERIOD)
        if acc >= 1:
            acc -= 1
            cols.append(x)
    return cols


OUTLINE, COLUMNS = letter_outline(), pulse_columns()


def mark_body(fg, uid, animated=False):
    """The mark's content in 512-unit space: mask plus columns."""
    cut = (f'<rect x="{CUT_TOP_X}" y="0" width="{512 - CUT_TOP_X}" height="176" fill="black"/>'
           f'<rect x="0" y="336" width="{CUT_BOTTOM_X}" height="176" fill="black"/>')
    mask = (f'<mask id="{uid}"><rect width="512" height="512" fill="black"/>'
            f'<path d="{OUTLINE}" fill="white"/>{cut}</mask>')
    reps = (0, PERIOD) if animated else (0,)
    bars = "".join(f'<rect x="{x + r}" y="0" width="{COL}" height="512" fill="{fg}"/>' for r in reps for x in COLUMNS)
    group = f'<g class="flow">{bars}</g>' if animated else bars
    return f'<defs>{mask}</defs><g mask="url(#{uid})">{group}</g>'


def mark_svg(fg, bg=None):
    back = f'<rect width="512" height="512" fill="{bg}"/>' if bg else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512">'
            f'{back}{mark_body(fg, "s")}</svg>\n')


def outline(binary, text, size, tracking):
    out = subprocess.run([binary, FONT, text, "0", str(size), str(tracking)],
                         capture_output=True, text=True, check=True).stdout.split("\n")
    return float(out[0]), out[1]


def banner_svg(binary, fg, bg, animated):
    _, word = outline(binary, "SEREVON", 64, 0.22)
    tag_w, tag = outline(binary, TAGLINE, 17, 0.01)
    scale = min(1.0, 680 / tag_w)
    style = ('<style>@keyframes flow{from{transform:translateX(0)}to{transform:translateX(-416px)}}'
             '.flow{animation:flow 8s linear infinite}</style>') if animated else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1100 275" width="1100" height="275">{style}'
            f'<rect width="1100" height="275" fill="{bg}"/>'
            f'<svg x="70" y="37" width="200" height="200" viewBox="0 0 512 512">{mark_body(fg, "b", animated)}</svg>'
            f'<path transform="translate(320 140)" d="{word}" fill="{fg}"/>'
            f'<path transform="translate(322 190) scale({scale:.3f})" d="{tag}" fill="{fg}" fill-opacity="0.72"/>'
            f'</svg>\n')


def main(binary):
    files = {
        "serevon-mark-bone-on-black.svg": mark_svg(BONE, BLACK),
        "serevon-mark-black-on-bone.svg": mark_svg(BLACK, BONE),
        "serevon-mark-bone.svg": mark_svg(BONE),
        "serevon-mark-black.svg": mark_svg(BLACK),
        "banner.svg": banner_svg(binary, BONE, BLACK, False),
        "banner-light.svg": banner_svg(binary, BLACK, BONE, False),
        "banner-animated.svg": banner_svg(binary, BONE, BLACK, True),
        "banner-animated-light.svg": banner_svg(binary, BLACK, BONE, True),
    }
    for name, body in files.items():
        with open(name, "w") as f:
            f.write(body)


if __name__ == "__main__":
    main(sys.argv[1])
