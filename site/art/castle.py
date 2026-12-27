# /// script
# requires-python = ">=3.10"
# dependencies = ["Pillow>=10"]
# ///
"""Draw the Vampiric Web landscape. Run with uv run castle.py."""

from itertools import pairwise
from math import cos, pi, sin, sqrt
from pathlib import Path
from random import Random

from PIL import Image, ImageDraw

WIDTH, HEIGHT = 520, 320
LAKE = 250
rng = Random(74)
rand = rng.randint
choice = rng.choice
image = Image.new("RGB", (WIDTH, HEIGHT))
draw = ImageDraw.Draw(image)


def rgb(value):
    if isinstance(value, str):
        return bytes.fromhex(value.lstrip("#"))
    return value


def blend(a, b, amount):
    t = min(1, max(0, amount))
    return tuple(round(x * (1 - t) + y * t) for x, y in zip(rgb(a), rgb(b)))


def ramp(stops, v):
    for (a, c), (b, d) in pairwise(stops):
        if v <= b:
            return blend(c, d, (v - a) / (b - a))
    return tuple(rgb(stops[-1][1]))


def rect(x, y, w, h, fill):
    if w > 0 and h > 0:
        draw.rectangle((x, y, x + w - 1, y + h - 1), fill)


def line(x, y, x1, y1, fill):
    draw.line((x, y, x1, y1), fill)


def dot(x, y, fill):
    draw.point((x, y), fill)


def poly(points, fill):
    draw.polygon(points, fill)


def disk(x, y, r, fill):
    draw.ellipse((x - r, y - r, x + r, y + r), fill)


def sky():
    stops = [
        (0, "241d43"),
        (48, "422877"),
        (108, "9252bc"),
        (150, "e763af"),
        (190, "ff9f80"),
        (230, "ffbc94"),
    ]
    for y in range(LAKE):
        rect(0, y, WIDTH, 1, ramp(stops, 3 * (y // 3)))
    for _ in range(420):
        x, y = rand(0, WIDTH - 1), rand(0, 135)
        lit = choice(["#d79fe8", "#ffe3df", "#96a3ef", "#ee93df"])
        dot(x, y, blend(image.getpixel((x, y)), lit, rand(1, 7) / 8))
    for x, y in [(104, 69), (166, 32), (246, 48), (285, 12), (399, 22), (459, 65), (496, 40)]:
        rect(x - 1, y, 3, 1, "#ffe5b9")
        rect(x, y - 2, 1, 5, "#fff4df")
        for i in (-1, 1):
            dot(x + 2 * i, y, "#ff9bc1")
            dot(x, y + 3 * i, "#d78bce")


def moon(x, y, radius):
    # A quantized corona wraps the light side of the architecture.
    for j in range(-radius - 35, radius + 36):
        for i in range(-radius - 35, radius + 36):
            p = (x + i, y + j)
            if p[1] < 0:
                continue
            gap = (sqrt(i * i + j * j) - radius) // 3
            if 0 <= gap < 12:
                dot(*p, blend(image.getpixel(p), "#ff97e3", 0.61 * (1 - gap / 12) ** 2))
    for r, c in [(radius + 2, "#ee8dce"), (radius + 1, "#ffcae0"), (radius, "#fff4ce")]:
        disk(x, y, r, c)
    for j in range(-radius + 1, radius):
        i = int(sqrt((radius - 1) ** 2 - j * j))
        c = ramp(
            [(-radius, "fffbe5"), (-30, "fff7d5"), (10, "ffedcc"), (radius, "ffb8d1")], (j // 8) * 8
        )
        rect(x - i, y + j, 2 * i + 1, 1, c)
    # Lightly indicated lunar maria, confined to the rim.
    for dx, dy, size in [
        (-37, -36, 13),
        (-51, -11, 9),
        (-17, -48, 5),
        (31, -45, 5),
        (49, -22, 8),
        (40, 24, 10),
        (24, 39, 14),
    ]:
        for _ in range(21):
            i, j = dx + rand(-size, size), dy + rand(-size, size)
            if i * i + j * j < (radius - 6) ** 2:
                w = rand(1, 6)
                c = blend(image.getpixel((x + i, y + j)), "#ffa6cb", rand(1, 3) / 10)
                rect(x + i - w // 2, y + j, w, rand(1, 3), c)


def cloud(x, y, length, h, palette, thin=False):
    # Build a broken lenticular cloud from wind-swept banks of pixels.
    shadow, body, edge = palette
    bank = []
    for _ in range(max(6, length // 4)):
        u = rng.random()
        width = rand(5, 25)
        a = round(x + u * length)
        b = y - round(h * sin(u * pi) * rng.uniform(0.33, 1))
        bank.append((a, b, width, max(1, y + 2 - b)))
    for a, b, w, z in bank:
        rect(a - w // 2 + 3, b, w, z + 1, edge)
    for a, b, w, z in bank:
        rect(a - w // 2 + 1, b - 1, w, max(1, z - 1), body)
        if z > 3 and not thin:
            rect(a - w // 2, b - 1, w, z - 3, shadow)
            rect(a - w // 2 + 2, b - 2, max(3, w - 5), z - 2, shadow)
            rect(a - w // 2 + 3, b - 3, max(3, w - 9), z - 3, shadow)
    for _ in range(max(3, length // 11)):
        a, b = rand(x - 15, x + length + 19), rand(y, y + 6)
        rect(a, b, rand(2, 19), 1, choice([edge, body]))
    for _ in range(length // 8):
        a = rand(x - 15, x + length + 19)
        rect(a, y - rand(1, 3), rand(2, 14), 1, choice([body, edge]))


def clouds():
    upper = ("#482675", "#6e378e", "#a652aa")
    pink = ("#82409d", "#ba52af", "#f783bd")
    low = ("#ba4e9b", "#ed629f", "#ffc78f")
    for a, b, l, h, palette in [
        (-12, 53, 140, 16, upper),
        (107, 66, 90, 8, upper),
        (431, 50, 128, 11, upper),
        (471, 80, 92, 11, upper),
        (72, 93, 142, 15, pink),
        (167, 104, 120, 7, pink),
        (-12, 147, 158, 12, low),
        (130, 140, 85, 6, low),
        (394, 113, 156, 11, pink),
        (426, 137, 68, 5, low),
        (222, 135, 74, 4, low),
    ]:
        cloud(a, b, l, h, palette)
    cloud(245, 111, 61, 3, ("#f897c7", "#f493c6", "#ffbbd6"), True)
    cloud(392, 83, 53, 3, ("#cd70bd", "#ee8fca", "#ffc2dc"), True)


def mountain(knots, base, light, haze, scale):
    heights = []
    for (x0, y0), (x1, y1) in pairwise(knots):
        noise = 0
        for x in range(x0, x1):
            noise = noise * 0.69 + rng.uniform(-1, 1) * scale
            y = round(y0 + (x - x0) / (x1 - x0) * (y1 - y0) + noise)
            heights.append(y)
            line(x, y, x, LAKE, base)
    for x in range(0, WIDTH, 2):
        if x + 2 < WIDTH and heights[x] < heights[x + 2]:
            y, h = heights[x], rand(5, 24)
            poly([(x, y), (x + 1, y + 1), (x + h // 2, y + h)], light)
    for j in range(8):
        y = LAKE - 7 * (8 - j)
        for x in range(WIDTH):
            if heights[x] + 7 <= y:
                rect(x, y, 1, 7, blend(base, haze, j / 8))


def pine(x, base, h, c, light=None):
    rect(x, base - h, max(1, h // 85), h, c)
    for j in range(4, h - 1, max(2, h // 21)):
        w = max(1, int(j * rng.uniform(0.13, 0.23)))
        y = base - h + j
        for sign in [-1, 1]:
            b = rand(1, max(2, w))
            poly([(x, y - b), (x + sign * w, y + b // 2), (x, y + 1)], c)
            line(x, y - b // 2, x + sign * w, y + b // 2 + 1, c)
            if h > 36:
                for i in range(2, w, 2):
                    a = y - b + round(i / w * 1.4 * b)
                    line(x + sign * i, a, x + sign * (i + rand(1, 3)), a + rand(2, 5), c)
            if light and j > 11 and w > 3:
                for q in range(w // 2, w, 2):
                    new_y = y - b + round(q / w * 1.4 * b)
                    line(x + sign * q, new_y - 2, x + sign * (q + 1), new_y + 4, c)
            if light and rng.random() < 0.64:
                line(x + sign * (w - 2), y + b // 2 - 1, x + sign * w, y + b // 2, light)


def hills():
    mountain(
        [
            (0, 147),
            (80, 168),
            (99, 139),
            (145, 172),
            (192, 123),
            (205, 138),
            (211, 136),
            (246, 173),
            (293, 155),
            (343, 173),
            (388, 146),
            (414, 162),
            (462, 124),
            (519, 157),
            (520, 157),
        ],
        "#ae4e96",
        "#eb73a0",
        "#ffac98",
        1.9,
    )
    mountain(
        [
            (0, 171),
            (101, 161),
            (144, 183),
            (182, 161),
            (224, 186),
            (262, 163),
            (359, 181),
            (403, 157),
            (427, 178),
            (458, 146),
            (520, 137),
        ],
        "#733f89",
        "#a85598",
        "#f695ad",
        1.4,
    )
    for _ in range(55):
        x, y = rand(80, 500), rand(185, 244)
        rect(x, y, rand(12, 46), rand(1, 2), blend(image.getpixel((x, y)), "#ffa3be", 0.28))
    for x in range(WIDTH):
        y = round(203 + 12 * sin(x / 18) + 18 * sin(x / 42))
        line(x, y, x, LAKE, "#512e6e")
        if x % 3 == 0:
            pine(x, y + 2, rand(7, 17), "#512e6e")
    for y in range(210, LAKE):
        for x in range(WIDTH):
            if image.getpixel((x, y)) == (81, 46, 110):
                dot(x, y, blend("#512e6e", "#aa5998", round((y - 210) / 5) / 8))


INK, WALL, SLATE, LIT = "#1d1635", "#3f265b", "#2d1c49", "#9b497e"
ROSE, FLAME = "#ff427e", "#ffd38c"


def lancet(x, y, w, h, lit=True):
    r = w // 2
    rect(x - r - 1, y + r, w + 2, h - r + 1, INK)
    poly([(x - r - 1, y + r), (x, y - 2), (x + r + 1, y + r)], INK)
    rect(x - r, y + r, w, h - r, ROSE if lit else "#301d43")
    if lit:
        poly([(x - r, y + r), (x, y), (x + r, y + r)], "#f44e84")
        rect(x - r, y + r + 1, max(1, r), h - r - 2, choice(["#ff9178", FLAME]))
    if w > 3:
        rect(x, y + 2, 1, h - 2, INK)
        rect(x - r, y + r + 2, w, 1, INK)
    rect(x - r - 1, y + h + 1, w + 2, 1, "#77416e")


def wall(x, y, w, h):
    rect(x, y, w, h, INK)
    rect(x + 1, y, w - 3, h, SLATE)
    rect(x + 1, y, max(2, w // 3), h, WALL)
    rect(x + 1, y, 1, h, LIT)
    for _ in range(w * h // 45):
        a, b = rand(x + 1, x + w - 5), y + rand(1, h - 1)
        rect(a, b, rand(1, 4), 1, choice([INK, WALL, "#54305e"]))


def roof(x, y, w, height):
    half = w // 2
    top = y - height
    # Curved Gothic outline with steep facets and copper eaves.
    for j in range(height):
        u = j / height
        k = round(half * (u**1.6))
        rect(x - k, top + j, 2 * k + 1, 1, INK)
        rect(x - k + 1, top + j, k * 2 // 3, 1, "#67366c" if j % 5 else "#985081")
        rect(x, top + j, k // 2, 1, SLATE)
        if k > 2:
            dot(x - k, top + j, "#e77691")
    rect(x - half, y, w + 1, 2, INK)
    rect(x - half + 1, y, half + 1, 1, LIT)
    line(x, top - 5, x, top + 3, INK)
    dot(x, top - 6, "#ffe9ae")


def tower(x, y, w, spire, foot, beacon=False):
    a = x - w // 2
    wall(a, y + 1, w, foot - y)
    rect(a, y + 5, w, 2, INK)
    rect(a - 1, y + 4, w + 2, 1, "#7e4274")
    rect(a - 2, y + 1, w + 4, 3, INK)
    for i in range(a - 1, a + w, 3):
        rect(i, y + 2, 2, 2, WALL)
    roof(x, y, w + 6, spire)
    h = min(16, w)
    for j in range(y + 10, foot - h, h + 10):
        if w >= 14:
            for offset in (-4, 0, 4):
                lancet(x + offset, j, 3, h - abs(offset), beacon or rng.random() < 0.48)
        else:
            lancet(x, j, 3, h, beacon or rng.random() < 0.6)
        rect(a - 1, j + h + 3, w + 2, 2, INK)
        rect(a, j + h + 3, w, 1, "#65406c")
    if beacon:
        for sign in (-1, 1):
            rect(x + sign * (w // 2 - 2), y + 8, 1, foot - y - 8, "#784172")
        # A tiny raised dormer on the spire.
        poly([(x - 3, y - 7), (x, y - 17), (x + 3, y - 7)], INK)
        rect(x - 1, y - 12, 2, 5, "#ff6b8d")


def rose_window(x, y, r):
    for size, c in [(r + 2, INK), (r + 1, "#924272"), (r, INK), (r - 1, "#f93681")]:
        disk(x, y, size, c)
    for i in range(8):
        z = i * pi / 4
        line(x, y, x + round(r * cos(z)), y + round(r * sin(z)), INK)
    disk(x, y, r // 2, INK)
    disk(x, y, r // 2 - 1, "#ff727c")
    disk(x, y, 1, "#ffde92")


def citadel():
    # The keep rises from the island in a handful of clustered silhouettes.
    tower(284, 116, 9, 39, 181)
    tower(365, 88, 12, 43, 158)
    tower(318, 83, 14, 39, 148)
    tower(347, 90, 14, 48, 149)
    tower(334, 76, 21, 53, 157, True)
    # Split pennant catching the last light.
    poly(
        [(334, 17), (322, 13), (309, 16), (302, 15), (311, 19), (307, 23), (322, 20), (334, 24)],
        "#c72a68",
    )
    line(315, 15, 324, 13, "#ff657e")
    line(325, 14, 334, 17, "#ff7792")
    line(334, 11, 334, 25, INK)
    disk(334, 10, 1, FLAME)
    # Chapel with a many-paned west window.
    wall(285, 136, 97, 43)
    poly([(296, 137), (318, 96), (349, 96), (375, 137)], INK)
    for j in range(12):
        rect(318 - j, 99 + 3 * j, 31 + 3 * j, 1, "#45265b")
    poly([(304, 134), (333, 89), (359, 134)], "#753e72")
    poly([(306, 134), (333, 92), (357, 134)], INK)
    poly([(311, 134), (333, 100), (354, 134)], WALL)
    wall(312, 133, 43, 45)
    rose_window(333, 126, 10)
    for x in range(315, 354, 6):
        lancet(x, 145, 3, 17, x != 327)
    tower(296, 116, 15, 53, 183, True)
    tower(310, 129, 10, 41, 182)
    tower(364, 120, 18, 47, 185, True)
    tower(381, 136, 12, 49, 184)
    tower(394, 150, 9, 26, 193)
    # Battlements.
    wall(269, 167, 128, 20)
    for a in range(268, 398, 5):
        rect(a, 163, 3, 6, INK)
        rect(a, 163, 3, 1, LIT)
        rect(a + 1, 164, 1, 3, WALL)
    rect(267, 168, 132, 2, INK)
    for a in range(274, 398, 8):
        rect(a, 173, 2, 6, INK)
        if rng.random() < 0.45:
            rect(a, 174, 1, 4, ROSE)
    tower(270, 151, 12, 26, 190)
    tower(348, 165, 12, 25, 192)
    tower(384, 164, 12, 28, 195)
    # Projecting gatehouse.
    wall(280, 152, 33, 36)
    poly([(277, 152), (294, 136), (315, 152)], INK)
    line(277, 152, 294, 136, LIT)
    tower(282, 159, 8, 29, 186)
    tower(310, 159, 8, 23, 186)
    lancet(296, 161, 11, 23)
    rect(292, 174, 9, 11, INK)
    for x in [290, 302]:
        rect(x, 174, 1, 11, ROSE)
    rect(315, 181, 81, 3, INK)


def island():
    # Crag faces fracture toward the waterline.
    poly(
        [(213, LAKE), (244, 226), (273, 180), (388, 180), (401, 189), (418, 224), (446, LAKE)], INK
    )
    for x in range(250, 420, 5):
        y = 187 + max(0, 266 - x, x - 391) * 2 + rand(-5, 6)
        shift = (x - 320) // 5
        width = rand(6, 25)
        z = y + rand(27, 57)
        poly(
            [(x - 5, y), (x + width, y - 3), (x + shift, z), (x + shift - 4, z - 8)],
            choice([WALL, INK, SLATE]),
        )
        poly(
            [(x - 5, y), (x - 1, y), (x + shift - 3, z - 5)], choice([SLATE, "#70396a", "#482a5c"])
        )
    for _ in range(37):
        x = rand(260, 395)
        pine(x, 197 + rand(0, 10), rand(8, 21), INK)
    for _ in range(50):
        x = rand(220, 460)
        pine(x, LAKE, rand(12, 36), "#23183f")


def bridge():
    # Carve successive pointed arch openings in a climbing stone causeway.
    for i in range(5):
        x = 113 + 36 * i
        y = 197 - i * 3
        for j in range(36):
            dx = abs(j - 18)
            depth = 13 + round(2 * dx / 3 + (dx / 14) ** 5 * 11) if dx < 15 else 64
            h = y - j // 12
            rect(x + j, h, 1, depth, "#301c4b")
            rect(x + j, h + depth - 3, 1, 3, INK)
            rect(x + j, h + depth - 4, 1, 1, "#a14e85")
            rect(x + j, h, 1, 2, "#ef7d96")
            rect(x + j, h + 4, 1, 1, "#895186")
            if j % 3 == 0:
                rect(x + j, h - 3, 2, 3, INK)
        rect(x - 3, y + 4, 7, 58, INK)
        rect(x + 2, y + 5, 2, 56, "#573069")
        rect(x - 3, y - 6, 7, 10, SLATE)
        rect(x - 2, y - 13, 5, 9, INK)
        rect(x - 1, y - 11, 3, 5, ROSE)
        rect(x, y - 10, 1, 3, "#ffe0ac")
        rect(x - 3, y - 13, 7, 1, INK)
        dot(x, y - 14, INK)


def shoreline():
    # Dense spruce silhouettes break up the causeway ends and waterline.
    for x in range(WIDTH):
        t = min(1, abs(x - 326) / 226)
        y = round(246 - t**4 * 39 - 3 * sin(x / 20))
        line(x, y, x, LAKE, "#231539")
        if x % 3 == 0:
            pine(x, y + 6, rand(5, 15) + round(t**4 * rand(7, 25)), "#231539")
    for _ in range(115):
        x = rand(0, WIDTH)
        y = 245 + rand(-1, 4)
        rect(x, y, rand(2, 10), rand(1, 3), choice(["#372051", "#442b62", "#19132e"]))
    # Side of the island nearest the water catches reflected light.
    for x in range(225, 449, 3):
        y = rand(225, 240)
        pine(x, y + 6, rand(6, 15), "#1b1534")
        line(x, y + 2, x, 247, "#1b1534")


def water():
    shore = image.copy()
    for dy in range(HEIGHT - LAKE):
        for x in range(0, WIDTH, 2):
            sx = min(WIDTH - 1, max(0, x + rand(-2, 2)))
            sy = LAKE - 1 - max(0, int(dy * 3.12) + rand(-2, 2))
            c = shore.getpixel((sx, sy))
            reflect = blend(c, "#241742", 0.62)
            base = ramp([(0, "954187"), (9, "482864"), (44, "291942"), (69, "18152b")], dy)
            rect(x, LAKE + dy, 2, 1, blend(base, reflect, 0.5))
    for _ in range(1900):
        x, y = rand(0, WIDTH - 1), rand(LAKE + 2, HEIGHT - 1)
        c = image.getpixel((x, y))
        rect(x, y, rand(1, 12), 1, blend(c, choice(["#120d29", "#a656a3"]), rng.random() * 0.44))
    # Thin warm slivers below the windows, widening in the foreground.
    for center, color in [
        (149, ROSE),
        (185, FLAME),
        (221, ROSE),
        (257, FLAME),
        (297, "#ff409c"),
        (334, "#ff81ae"),
        (364, "#fd4fa7"),
    ]:
        for h in range(1, 66):
            if rng.random() > (0.48 if center < 280 else 0.8):
                continue
            dx = rand(-1 - h // 8, 1 + h // 8)
            c = blend(
                "#49245d",
                color,
                max(0, (0.52 if center < 280 else 0.8) - h / 69 + rng.random() * 0.4),
            )
            rect(center + dx, LAKE + h, rand(1, 4 + h // 7), 1, c)
    for _ in range(120):
        x, y = rand(220, 400), rand(LAKE, HEIGHT - 8)
        rect(x, y, rand(1, 8), 1, choice(["#ad4b96", "#d66baf", "#f891b3"]))
    for a in [185, 297, 332, 365]:
        for i in range(5):
            rect(a + rand(-7, 7), LAKE + rand(7, 33), rand(1, 5), 1, choice(["#ffd099", "#f363a5"]))


def frame():
    for s in [-1, 1]:
        edge = 0 if s == 1 else WIDTH - 1
        width = 244 if s == 1 else 134
        for i in range(width):
            x = edge + s * i
            h = 254 + int(56 * (i / width)) + int(3 * sin(i * 0.1))
            line(x, h, x, HEIGHT, "#141129")
            if i % 6 == 0:
                pine(x, h + 4, round(rand(30, 153) * (1 - i / width) ** 0.85) + 4, "#141129")
        for i in range(0, width, 8):
            x = edge + s * i
            h = 243 + int(76 * (i / width))
            pine(x, h + 17, round(rand(18, 172) * (1 - i / width)) + 11, "#0f1022", "#302049")
        for x, y, h in [(25, 283, 191), (53, 270, 119), (72, 292, 109), (112, 309, 77)]:
            pine(edge + s * x, y, h, "#100d21", "#36254c")
    for a, b, w in [(233, 308, 31), (390, 294, 31), (274, 317, 18), (197, 287, 19)]:
        poly([(a - w, b + 5), (a - 8, b - 1), (a, b - 2), (a + w, b + 5)], "#1a1231")
        rect(a - w, b + 6, 2 * w, 1, "#170f2c")
        line(a - 13, b, a + 1, b - 2, "#603166")


def bats():
    for x, y, s in [(231, 102, 1), (254, 84, 2), (273, 65, 1), (392, 67, 1), (426, 57, 2)]:
        for i in [-1, 1]:
            tilt = i * (1 if x % 2 == 0 else -1)
            poly(
                [
                    (x, y + s),
                    (x + i * 4 * s, y - 2 * s + tilt),
                    (x + i * 7 * s, y - s + tilt),
                    (x + i * 5 * s, y + tilt),
                    (x + i * 4 * s, y + s + tilt),
                    (x + i * 2 * s, y + s),
                    (x, y + 3 * s),
                ],
                "#261536",
            )
        rect(x - 1, y - 1, 3, 3 * s + 1, "#261536")


def lights():
    # Small halos on the bridge lanterns and stained glass.
    for x, y, radius, amount in [
        (333, 126, 18, 0.34),
        (334, 92, 12, 0.39),
        (296, 132, 15, 0.32),
        (364, 135, 14, 0.33),
        (296, 171, 11, 0.52),
        (325, 152, 13, 0.36),
        (346, 152, 13, 0.32),
        (257, 177, 8, 0.47),
        (221, 180, 9, 0.43),
        (185, 183, 9, 0.49),
        (149, 186, 8, 0.46),
    ]:
        for i in range(-radius, radius + 1):
            for j in range(-radius, radius + 1):
                dist = sqrt(i * i + j * j) / radius
                if dist < 1:
                    c = image.getpixel((x + i, y + j))
                    f = amount * (1 - dist**1.2) ** 2
                    dot(
                        x + i,
                        y + j,
                        tuple(min(255, round(old + f * new)) for old, new in zip(c, (255, 24, 48))),
                    )


def dusk():
    for x in range(WIDTH):
        for y in range(HEIGHT):
            a = max(0, 1 - x / 236) ** 1.5
            b = max(0, (y - 294) / 26) ** 2
            amount = max(a, b * 0.77)
            if amount:
                dot(x, y, blend(image.getpixel((x, y)), "#171521", amount))


def scene():
    sky()
    moon(346, 98, 69)
    clouds()
    hills()
    citadel()
    island()
    bridge()
    lights()
    shoreline()
    water()
    frame()
    bats()
    dusk()


if __name__ == "__main__":
    scene()
    image.save(Path(__file__).with_name("castle.png"), optimize=True)
