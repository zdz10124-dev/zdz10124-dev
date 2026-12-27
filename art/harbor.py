"""Draw the harbor from scratch. Run with Python 3.10+; no dependencies."""
from collections import defaultdict
from math import sin, cos, sqrt
from pathlib import Path
from random import Random

OUT = Path(__file__).resolve().parent
W, H = 432, 144
rng = Random(10124)
rand, pick = rng.randint, rng.choice
INK, DEEP, BLUE, LILAC = '171433', '24204c', '35306b', '7264ad'
PINK, ORANGE, GOLD, WARM, WHITE = 'ef6991', 'ff9266', 'ffca69', 'ffe5a1', 'fff4d0'
layers = []
left, right = 0, W
pixels = {}


def rect(x, y, w, h, c):
    for j in range(max(0, y), min(H, y+h)):
        for i in range(max(0, x), min(W, x+w)):
            pixels[i, j] = c


def dot(x, y, c):
    rect(x, y, 1, 1, c)


def line(x, y, u, v, c):
    steps = max(abs(u-x), abs(v-y), 1)
    for i in range(steps+1):
        dot(round(x+(u-x)*i/steps), round(y+(v-y)*i/steps), c)


def path(c, *pts):
    for p, q in zip(pts, pts[1:]):
        line(*p, *q, c)


def poly(c, *pts):
    edges = list(zip(pts, pts[1:]+pts[:1]))
    for j in range(min(p[1] for p in pts), max(p[1] for p in pts)):
        cuts = sorted(round(x+(j-y)*(u-x)/(v-y)) for (x, y), (u, v) in edges
                      if min(y, v) <= j < max(y, v))
        for a, b in zip(cuts[::2], cuts[1::2]):
            rect(a, j, b-a, 1, c)
    path(c, *pts, pts[0])


def oval(x, y, w, h, c):
    for j in range(-h, h+1):
        dx = round(w*sqrt(1-(j/(h+.35))**2))
        rect(x-dx, y+j, 2*dx+1, 1, c)


def shade(a, b, t):
    def ch(i):
        return round(int(a[i:i+2], 16)*(1-t) + int(b[i:i+2], 16)*t)
    return ''.join(f'{ch(i):02x}' for i in (0, 2, 4))


def gradient(*stops):
    for (y, a), (z, b) in zip(stops, stops[1:]):
        for j in range(y, z):
            rect(0, j, W, 1, shade(a, b, (j-y)/(z-y)))


def save_layer(name):
    # Pack adjacent scanline runs before writing the vector paths.
    runs = defaultdict(list)
    for y in range(H):
        x = left
        while x < right:
            color = pixels.get((x, y))
            if not color:
                x += 1
                continue
            a = x
            while x < right and pixels.get((x, y)) == color:
                x += 1
            runs[a, x-a, color].append(y)
    colors = defaultdict(list)
    for (x, w, color), ys in runs.items():
        start = ys[0]
        for j, k in zip(ys, ys[1:]+[-1]):
            if k != j+1:
                colors[color].append(f'M{x} {start}h{w}v{j-start+1}H{x}Z')
                start = k
    content = ''.join(f'<path fill="#{c}" d="{"".join(d)}"/>\n' for c, d in colors.items())
    if content:
        layers.append(f'<g id="{name}">\n{content}</g>')
    pixels.clear()


def sparkle(x, y, c, r=1):
    rect(x-r, y, 2*r+1, 1, c)
    rect(x, y-r, 1, 2*r+1, c)
    dot(x, y, WHITE)


def sky():
    gradient((0, '231b58'), (20, '4e3b90'), (38, '9656b0'), (54, 'df689d'),
             (70, 'ff917c'), (88, 'ffcd87'), (105, 'ffdf92'))
    # Bands of high cloud, the bright side facing the western horizon.
    for x, y, w, h in [(24, 36, 59, 12), (77, 45, 58, 4), (103, 60, 54, 8),
                        (9, 71, 63, 4), (239, 25, 27, 2), (400, 33, 65, 11),
                        (343, 46, 40, 4), (250, 55, 45, 5), (420, 73, 65, 12),
                        (163, 37, 24, 1), (280, 65, 58, 2)]:
        base = pixels[x, y]
        lower = {j: pixels[x, j] for j in range(y, y+h+2)}
        tint = shade(base, '563185', .48)
        rim = shade(base, 'ffbc72', .57)
        for i in range(17):
            u = rand(-w+6, w-6)
            a = rand(3, max(4, w//3))
            b = rand(1, max(1, round(h*(1-abs(u)/w))))
            oval(x+u, y-rand(0, 1), a, b, tint)
        for j in range(y, y+h+2):
            rect(x-w-18, j, 2*w+37, 1, lower[j])
        for i in range(11):
            u = rand(-w, w)
            rect(x+u, y+rand(-2, 3), rand(5, 24), 1, pick([base, rim, rim]))
    for _ in range(94):
        x, y = rand(0, W-1), rand(1, 43)
        dot(x, y, shade(pixels[x, y], WARM, rand(20, 84)/100))
    for x, y in [(94, 11), (264, 14), (180, 28), (369, 9), (49, 23), (330, 30)]:
        sparkle(x, y, 'ffb8a1')
    save_layer('dusk')
    for x, y in [(133, 24), (217, 8), (344, 18), (399, 26), (77, 29)]:
        sparkle(x, y, WARM, 2)
    save_layer('stars')
    for i in range(22):
        dot(188-i, 12+i//3, shade(WHITE, '503d91', i/22))
    sparkle(188, 12, WARM)
    save_layer('meteor')
    oval(188, 81, 24, 24, 'ffde8a')
    oval(188, 81, 23, 23, 'fff4bf')
    for x, y, w in [(150, 71, 24), (196, 75, 33), (152, 84, 45),
                    (180, 89, 46), (165, 91, 29), (129, 95, 84)]:
        rect(x, y, w, 1, 'ffbc7c')
        rect(x+6, y+1, w//2, 1, 'ffe296')
    for x, y in [(141, 72), (212, 46), (224, 42), (231, 50), (356, 40), (367, 38)]:
        path(DEEP, (x-3, y-1), (x, y+1), (x+2, y-1), (x+3, y-1))


def shore():
    for j, c in enumerate(['cf7092', '965493', '644487']):
        for x in range(W):
            h = int((11-j*3 + 4*sin(x*.04+j)+3*cos(x*.13+j)+2*sin(x*.26))
                    * min(1, abs(x-189)/73)) + rand(0, 1)
            rect(x, 104-h, 1, h, c)
    for x in [*range(0, 160, 4), *range(220, 432, 4)]:
        h = rand(2, max(3, min(18, abs(x-186)//5)))
        c = pick(['624483', '573c7d', '774787'])
        rect(x, 105-h, rand(3, 8), h, c)
        if h > 10:
            rect(x+2, 100-h, 1, 6, c)
            dot(x+2, 100-h, PINK)
        for i in range(h//2):
            dot(x+rand(0, 3), rand(105-h, 103), pick([GOLD, ORANGE, 'cd7393']))
    gradient((104, 'e17b99'), (108, 'a35e9f'), (116, '6952a3'),
             (128, '403e86'), (144, '212554'))
    for i in range(355):
        x, y = rand(0, 431), rand(104, 143)
        c = shade(pixels[x, y], pick([DEEP, 'ffaca2', '796dd1']), rand(15, 56)/100)
        rect(x, y, rand(2, 12), 1, c)
    for i in range(104):
        y = rand(104, 143)
        x = round(rng.gauss(187, 13+(y-104)*.47))
        c = pick([WARM, GOLD, ORANGE]) if y < 115 else pick([PINK, ORANGE, 'bd66a7'])
        rect(x-rand(2, 11), y, rand(1, 19), 1, c)
    save_layer('bay')
    for i in range(38):
        x, y = rand(0, 431), rand(105, 142)
        rect(x, y, rand(2, 8), 1, pick([WARM, 'ed94ae', '938be0']))
    for x, y in [(158, 113), (184, 123), (211, 110), (391, 134), (358, 119)]:
        sparkle(x, y, WARM)
    save_layer('ripples')

def whale():
    sea, aqua, cyan = '2763a2', '3c9fbe', '76dae0'
    belly, buff = 'e09db1', 'ffdab5'
    # A dark reflection stays on the water when the whale rises.
    for j in range(106, 136):
        w = (140-j)*2
        rect(rand(289, 303)-w, j, w*2, 1,
             pick(['342968', '453683', '392f76', '584397']))
    for _ in range(42):
        rect(rand(243, 353), rand(109, 134), rand(2, 9), 1, pick([LILAC, '4385bc']))
    save_layer('reflection')
    # Tail flukes, back and folded throat.
    body = [(229, 88), (232, 82), (242, 75), (253, 71), (271, 68),
            (304, 66), (329, 68), (352, 75), (369, 83), (380, 85),
            (388, 82), (393, 74), (387, 73), (380, 69), (372, 59),
            (366, 55), (378, 56), (389, 59), (396, 64), (398, 67),
            (400, 59), (405, 53), (414, 48), (422, 46), (418, 52),
            (416, 61), (411, 68), (402, 73), (400, 82), (394, 91),
            (382, 98), (364, 103), (335, 108), (307, 111), (270, 111),
            (251, 108), (239, 104), (231, 98), (228, 93)]
    poly(INK, *body)
    poly(sea, (230, 88), (233, 83), (245, 75), (272, 69), (304, 67),
         (328, 69), (351, 76), (368, 84), (381, 87), (391, 83),
         (396, 73), (385, 70), (371, 57), (388, 60), (399, 69),
         (403, 57), (412, 51), (419, 48), (414, 62), (402, 71), (394, 88),
         (380, 95), (356, 101), (308, 109), (266, 108), (240, 102), (230, 94))
    poly(aqua, (231, 87), (235, 82), (247, 75), (272, 69), (304, 67),
         (329, 70), (354, 78), (329, 75), (294, 77), (274, 75), (250, 79))
    path(cyan, (233, 84), (245, 76), (258, 72), (283, 70), (321, 69),
         (345, 74), (368, 84), (380, 86), (389, 83), (394, 75))
    path(cyan, (373, 58), (387, 61), (397, 68))
    path(cyan, (399, 67), (402, 59), (408, 53), (418, 48))
    poly('273972', (231, 94), (263, 93), (297, 90), (322, 92), (339, 88),
         (366, 91), (383, 89), (393, 83), (397, 75), (401, 72), (399, 82),
         (392, 91), (380, 97), (337, 107), (306, 110), (268, 110), (246, 106))
    poly(belly, (230, 94), (239, 96), (259, 95), (275, 91), (292, 98),
         (313, 101), (345, 101), (367, 99), (336, 107), (305, 110),
         (271, 110), (253, 107), (240, 103), (234, 99))
    poly(buff, (231, 94), (243, 96), (260, 95), (276, 92), (287, 98),
         (310, 103), (277, 105), (257, 104), (243, 102), (235, 99))
    for x in range(241, 285, 9):
        path('b9789e', (x, 96 if x < 268 else 94), (x+5, 102),
             (x+13, min(109, 106+(x-241)//8)))
    path(INK, (229, 92), (235, 94), (252, 95), (265, 93), (275, 90), (277, 88))
    path(WARM, (230, 93), (235, 95), (250, 96), (264, 94))
    for x, y in [(247, 81), (252, 80), (255, 82), (263, 78), (275, 81),
                 (314, 83), (326, 85), (344, 80), (347, 82), (358, 85), (381, 89)]:
        rect(x, y, rand(1, 3), 1, cyan)
    oval(288, 88, 4, 4, '28467e')
    oval(288, 88, 3, 3, INK)
    rect(286, 86, 2, 2, WHITE)
    dot(289, 90, aqua)
    rect(283, 93, 8, 1, PINK)
    poly(INK, (305, 96), (319, 96), (325, 103), (334, 111),
         (351, 116), (345, 119), (333, 121), (322, 119), (311, 112), (306, 105))
    poly(sea, (305, 95), (318, 95), (324, 104), (334, 113), (346, 116),
         (332, 119), (318, 114), (310, 107))
    path(aqua, (306, 97), (311, 106), (319, 113), (332, 118), (344, 117))
    path('273972', (316, 101), (325, 111), (334, 115))
    for x, y in [(228, 101), (234, 104), (361, 104), (397, 96)]:
        path('9adbe2', (x-4, y-3), (x, y), (x+8, y+1))


def pine(x, y, h):
    rect(x-1, y-h, 2, h, DEEP)
    for z in range(y-h, y-3, 3):
        w = (z-y+h)//4+2
        poly('244d68', (x, z), (x-w, z+5), (x+w, z+5))
        line(x, z, x-w, z+5, '54a696')
        line(x+1, z+2, x+w, z+5, DEEP)


def house(x, y, w, h, side, roof):
    z = y-h
    rect(x, z, w, h, DEEP)
    rect(x+1, z+1, w-2, h-1, side)
    rect(x+1, z+1, w//3, h-1, 'df7864')
    if w > 14:
        rect(x+w-5, z-7, 3, 6, DEEP)
        rect(x+w-5, z-6, 1, 4, PINK)
    poly(DEEP, (x-2, z+1), (x+3, z-5), (x+w-4, z-5), (x+w+1, z+1))
    poly(roof, (x, z), (x+4, z-5), (x+w-4, z-5), (x+w, z))
    rect(x+3, z-5, w-6, 1, GOLD)
    for a in range(x+2, x+w-2, 4):
        for b in range(z+3, y-1, 5):
            rect(a, b, 2, 3, pick([GOLD, WHITE, WARM, BLUE]))


def town():
    poly(DEEP, (249, 71), (266, 62), (287, 58), (315, 58), (344, 66),
         (352, 73), (321, 71), (303, 73), (275, 71))
    for x in range(262, 348, 5):
        pine(x, 68, rand(11, 19) + (8 if 279 < x < 331 else -2))
    house(267, 66, 16, 11, 'ad5778', 'df4860')
    house(306, 65, 15, 16, LILAC, 'f26156')
    house(321, 66, 12, 9, '9c537b', PINK)
    house(336, 69, 10, 7, '9c537b', 'e24851')
    pine(265, 68, 14)
    pine(333, 67, 20)
    pine(352, 72, 11)
    # Lighthouse
    poly(DEEP, (285, 66), (289, 34), (302, 34), (306, 66))
    for j in range(35, 65):
        w = 5+(j-35)//10
        red = 41 <= j < 47 or 54 <= j < 60
        rect(296-w, j, 2*w, 1, 'e74b5c' if red else 'ffe0a4')
        rect(297, j, w-1, 1, 'a83756' if red else 'bc869a')
        dot(296-w, j, ORANGE if red else WHITE)
    for j in [37, 49, 61]:
        rect(294, j, 2, 3, DEEP)
    rect(286, 33, 20, 2, INK)
    rect(287, 32, 18, 1, 'ac5580')
    rect(289, 24, 14, 8, DEEP)
    rect(291, 25, 10, 7, ORANGE)
    rect(292, 25, 7, 6, GOLD)
    rect(293, 26, 5, 4, WHITE)
    rect(295, 13, 1, 10, INK)
    poly(PINK, (295, 14), (288, 15), (284, 14), (287, 18), (295, 17))
    poly(DEEP, (286, 24), (295, 18), (305, 24))
    poly('f55060', (289, 23), (295, 19), (302, 23))
    line(288, 23, 295, 19, GOLD)
    house(282, 68, 11, 7, 'ac6483', PINK)
    house(300, 68, 15, 9, '985170', 'ef544f')
    for x in range(254, 351):
        y = 67+round(((x-296)/23)**2)+rand(0, 2)
        rect(x, y-1, 1, 3, pick(['295065', '38887c', '387470']))
        dot(x, y-2, pick(['8aae73', '529d75', 'ffbe6c']))
    save_layer('island')

def cable(x1, y1, x2, y2, sag, c):
    for x in range(x1, x2+1):
        t = (x-x1)/(x2-x1)
        y = round(y1+(y2-y1)*t+4*sag*t*(1-t))
        dot(x, y, c)


def sign():
    glyphs = {
        'A': ('01110', '11011', '11011', '11111', '11011', '11011', '11011'),
        'R': ('11110', '11011', '11011', '11110', '11100', '11011', '11011'),
        'C': ('01111', '11000', '11000', '11000', '11000', '11000', '01111'),
        'D': ('11110', '11011', '11011', '11011', '11011', '11011', '11110'),
        'E': ('11111', '11000', '11000', '11110', '11000', '11000', '11111'),
    }
    rect(2, 24, 80, 26, INK)
    rect(4, 22, 76, 26, INK)
    rect(5, 24, 74, 22, 'a53a73')
    rect(4, 25, 76, 20, 'e15575')
    rect(6, 24, 72, 1, 'ffa98a')
    rect(6, 26, 72, 18, '421f4a')
    rect(5, 45, 74, 1, '8e376a')
    for x in range(7, 78, 5):
        dot(x, 25, WARM)
        dot(x, 44, WARM)
    for k, char in enumerate('ARCADE'):
        for j, row in enumerate(glyphs[char]):
            for i, v in enumerate(row):
                if v == '1':
                    x, y = 7+k*12+i*2+(6-j)//3, 28+j*2
                    rect(x, y+2, 2, 2, 'b03a56')
                    rect(x, y, 2, 2, [WHITE, WARM, WARM, GOLD, GOLD, ORANGE, ORANGE][j])


def shop():
    # Utility lines lead past the illuminated marquee.
    for x in (12, 37):
        rect(x, 11, 2, 30, INK)
    rect(7, 16, 38, 2, INK)
    rect(10, 13, 32, 1, INK)
    for x in (9, 17, 23, 28, 34, 42):
        rect(x, 10, 1, 6, BLUE)
    cable(13, 12, 91, 38, 12, INK)
    cable(13, 6, 91, 41, 8, INK)
    cable(-4, 7, 91, 35, 9, INK)
    cable(91, 37, 149, -12, 10, INK)
    cable(91, 41, 178, -14, 15, INK)
    rect(89, 30, 4, 86, INK)
    rect(92, 30, 1, 62, '764477')
    for y in (35, 40):
        rect(82, y, 18, 2, INK)
        for x in (83, 87, 95, 98):
            rect(x, y-2, 1, 3, INK)
    path(INK, (91, 62), (99, 54), (104, 54))
    rect(92, 54, 11, 1, INK)
    rect(98, 55, 9, 2, INK)
    rect(99, 57, 7, 2, GOLD)
    rect(100, 57, 5, 1, WHITE)
    for y in (68, 69, 78, 81, 91):
        rect(89, y, 4, 1, LILAC)
    rect(0, 46, 75, 66, INK)
    rect(0, 58, 72, 51, BLUE)
    rect(0, 68, 68, 39, DEEP)
    for x in (2, 22, 43):
        rect(x, 70, 19, 37, INK)
        rect(x+1, 71, 17, 32, 'df5757')
        rect(x+1, 72, 17, 27, ORANGE)
        rect(x+1, 73, 17, 20, GOLD)
        rect(x+1, 76, 17, 8, WARM)
        rect(x+3, 74, 12, 1, WHITE)
        rect(x+5, 75, 11, 1, WARM)
        rect(x+2, 71, 1, 32, 'ba4b61')
        rect(x+1, 78, 17, 2, '69305e')
    for x in (4, 24, 45):
        rect(x, 86, 13, 18, DEEP)
        rect(x+1, 87, 11, 2, PINK)
        rect(x+2, 87, 8, 1, 'ffc187')
        rect(x+2, 91, 9, 6, LILAC)
        rect(x+3, 91, 7, 5, '4689ab')
        rect(x+4, 92, 4, 2, '9fe3d5')
        rect(x, 99, 13, 1, PINK)
        dot(x+8, 98, GOLD)
        rect(x+2, 97, 1, 2, INK)
        dot(x+2, 97, 'ee445b')
    rect(0, 48, 80, 5, DEEP)
    rect(0, 49, 80, 1, LILAC)
    rect(0, 51, 80, 1, 'ffc877')
    rect(0, 55, 78, 3, '9e4c73')
    rect(0, 57, 82, 10, INK)
    for x in range(0, 77, 8):
        a, b = ('f85368', 'ad355d') if x % 16 == 0 else (WARM, 'e98864')
        rect(x, 57, 8, 6, a)
        rect(x, 63, 8, 2, b)
        rect(x+1, 65, 6, 1, b)
        rect(x+2, 58, 6, 1, shade(a, WHITE, .5))
    rect(0, 107, 75, 2, LILAC)
    rect(0, 109, 79, 2, BLUE)
    rect(0, 111, 79, 1, PINK)
    # Soda machine
    rect(61, 78, 20, 33, INK)
    rect(62, 79, 18, 31, 'ad3960')
    rect(64, 79, 16, 29, 'f55f69')
    rect(65, 81, 14, 13, WARM)
    for y in (82, 86, 90):
        for x in range(66, 78, 3):
            rect(x, y, 2, 3, pick([PINK, BLUE, '599da7', ORANGE]))
            dot(x, y, WHITE)
    rect(65, 95, 14, 1, INK)
    rect(74, 97, 5, 4, DEEP)
    rect(74, 97, 4, 1, GOLD)
    rect(66, 103, 12, 3, DEEP)
    sign()


def shrub(x, y, w, h):
    oval(x, y, w, h, INK)
    for _ in range(w*h//2):
        u = rand(-w, w)
        v = round(-h*sqrt(1-(u/w)**2))+rand(-2, 6)
        rect(x+u, y+v, rand(1, 3), rand(1, 3),
             pick(['28485e', '366070', '3b827e', '44406f', DEEP] if v < -h//2 else [DEEP, INK]))
    for _ in range(w//3):
        i, j = x+rand(-w, w), y+rand(-h, 0)
        rect(i, j, 2, 2, pick(['b74c82', 'e46989', '9a4c82']))
        dot(i, j, 'ffb284')


def pier():
    shop()
    for x in (83, 105, 130):
        rect(x, 115, 7, 29, INK)
        rect(x+6, 122, 1, 16, '774170')
        rect(x, 122, 5, 1, BLUE)
        for j in (0, 1, 2):
            line(x+2, 128+j, x+14, 117+j, INK)
    rect(0, 112, 145, 8, INK)
    rect(0, 112, 144, 3, '9d5078')
    rect(0, 112, 144, 1, 'ff9b6d')
    rect(0, 116, 144, 1, '503260')
    for x in range(1, 142, 8):
        line(x, 114, x+3, 112, DEEP)
        dot(x, 116, INK)
    poly(INK, (0, 108), (44, 110), (72, 118), (81, 134),
         (106, 140), (111, 143), (0, 143))
    for x, y, a in [(8, 108, 22), (23, 117, 14), (42, 126, 18),
                    (62, 135, 17), (83, 145, 16), (423, 147, 21)]:
        shrub(x, y, a, 13)
    for x, y, a in [(4, 60, 10), (1, 65, 6), (9, 55, 7)]:
        shrub(x, y, a, 6)
    # A tackle box and the same pink five-by-five face as the profile.
    rect(96, 104, 13, 8, INK)
    rect(97, 105, 11, 6, '498ba3')
    rect(97, 105, 11, 2, '99e1d3')
    rect(101, 106, 3, 2, BLUE)
    for x in (116, 128):
        rect(x, 105, 7, 7, INK)
        rect(x+1, 106, 5, 4, 'f0639a')
        rect(x+2, 110, 6, 2, INK)
    poly(INK, (111, 85), (115, 85), (115, 80), (121, 80), (121, 85),
         (128, 85), (128, 80), (134, 80), (134, 85), (138, 85),
         (138, 101), (134, 101), (134, 106), (115, 106), (115, 101), (111, 101))
    rect(112, 86, 26, 14, 'c1457c')
    rect(114, 86, 24, 13, 'ed699e')
    for x in (116, 129):
        rect(x, 81, 5, 6, 'ed699e')
        rect(x, 81, 5, 1, 'ffb897')
    rect(116, 100, 18, 6, 'd54e85')
    rect(118, 100, 16, 5, 'ed699e')
    rect(117, 86, 20, 1, 'ffb799')
    for x in (122, 132):
        rect(x, 90, 3, 5, INK)
        rect(x, 90, 2, 2, WHITE)
    rect(118, 95, 4, 1, 'ffac98')
    rect(135, 95, 3, 1, 'ffac98')
    path(INK, (127, 95), (128, 96), (130, 96), (131, 95))
    rect(115, 100, 20, 2, GOLD)
    rect(116, 102, 18, 1, 'ad3a60')
    path(GOLD, (115, 100), (109, 97), (105, 97), (100, 95))
    path(ORANGE, (115, 101), (109, 98), (105, 98), (100, 96))
    path(INK, (130, 107), (142, 96), (149, 91), (157, 88), (163, 88), (167, 90))
    path('ffe69a', (140, 97), (148, 91), (156, 88), (163, 87))
    rect(167, 91, 1, 33, WARM)
    rect(133, 101, 5, 5, INK)
    rect(134, 102, 3, 3, PINK)
    save_layer('pier')
    rect(164, 124, 7, 4, DEEP)
    rect(165, 122, 5, 5, 'ec505d')
    rect(165, 124, 5, 2, WHITE)
    rect(159, 128, 16, 1, 'ffae9a')
    save_layer('float')

MOTION = """
@media (prefers-reduced-motion: no-preference) {
  #stars { animation: twinkle 3s steps(4) infinite alternate }
  #ripples { animation: shine 2s steps(4) infinite alternate }
  #island { animation: rise 3.6s steps(3) infinite alternate }
  #float { animation: rise 1.8s steps(3) infinite alternate }
  #meteor { animation: trail 12s steps(36) infinite }
}
@keyframes twinkle { from { opacity: .2 } to { opacity: 1 } }
@keyframes shine { from { opacity: .3 } to { opacity: .95 } }
@keyframes rise { from { transform: translateY(1px) } to { transform: translateY(-2px) } }
@keyframes trail {
  0%, 84% { opacity: 0; transform: translate(15px,-5px) }
  86% { opacity: 1 }
  94%, 100% { opacity: 0; transform: translate(-39px,13px) }
}
"""


def render():
    global left, right
    # The browser may not forward motion preferences to embedded SVGs.
    # <picture> in the README can select a truly static file instead.
    still = OUT / 'still'
    still.mkdir(exist_ok=True)
    for name, left, right, title in (
        ('arcade', 0, 108, 'Astra 游戏厅'),
        ('fishing', 108, 216, '钓到月亮'),
        ('whale', 216, 432, '鲸背小镇'),
    ):
        rng.seed(10124)
        layers.clear()
        sky()
        shore()
        whale()
        town()
        pier()
        w = right-left
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w*4}" height="{H*4}" '
               f'viewBox="{left} 0 {w} {H}" shape-rendering="crispEdges">\n'
               f'<title>{title}</title>\n<style>{MOTION}</style>\n'
               + '\n'.join(layers) + '\n</svg>\n')
        (OUT / (name + '.svg')).write_text(svg, encoding='utf-8', newline='\n')
        static = svg.replace(f'<style>{MOTION}</style>\n', '')
        (still / (name + '.svg')).write_text(static, encoding='utf-8', newline='\n')


if __name__ == '__main__':
    render()
