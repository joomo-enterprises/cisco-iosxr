#!/usr/bin/env python3
"""Pure-graphic (no writings) companions for the Cisco IOS XR series."""
import os
import math
from PIL import Image, ImageDraw

OUT = "/mnt/d/k/internetworking/owlman/Cisco-IOSXR/other_images"
os.makedirs(OUT, exist_ok=True)
W, H = 1200, 675
BG = (13, 15, 20); PANEL = (24, 28, 40); PANEL2 = (32, 37, 54); GRID = (28, 33, 47)
BLUE = (96, 165, 250); CYAN = (80, 200, 230); RED = (240, 72, 62)
AMBER = (245, 184, 61); GREEN = (74, 222, 128); VIOLET = (139, 124, 246)
WHITE = (240, 242, 248); GREY = (150, 158, 178)


def new():
    img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img)
    for x in range(0, W, 40): d.line([(x, 0), (x, H)], fill=GRID, width=1)
    for y in range(0, H, 40): d.line([(0, y), (W, y)], fill=GRID, width=1)
    d.rectangle([0, 0, W, 12], fill=(20, 22, 30)); d.rectangle([0, H - 12, W, H], fill=(20, 22, 30))
    return img, d


def panel(d, x, y, w, h, fill=PANEL, outline=(52, 60, 84), width=2, radius=16):
    d.rounded_rectangle([x, y, x + w, y + h], radius=radius, fill=fill, outline=outline, width=width)


def arrow(d, x1, y1, x2, y2, col=BLUE, w=4, size=12):
    d.line([(x1, y1), (x2, y2)], fill=col, width=w)
    a = math.atan2(y2 - y1, x2 - x1)
    p1 = (x2 - size * math.cos(a - math.pi / 6), y2 - size * math.sin(a - math.pi / 6))
    p2 = (x2 - size * math.cos(a + math.pi / 6), y2 - size * math.sin(a + math.pi / 6))
    d.polygon([p1, (x2, y2), p2], fill=col)


def save(img, n): img.save(os.path.join(OUT, n), quality=92)


# p1 — chassis with RP, cards and a live core
img, d = new()
panel(d, 60, 100, 1080, 470)
d.rounded_rectangle([140, 160, 1060, 480], radius=12, outline=BLUE, width=4, fill=PANEL2)
d.rounded_rectangle([180, 190, 1020, 260], radius=8, outline=CYAN, width=3, fill=PANEL)
d.ellipse([700, 205, 730, 235], outline=GREEN, width=4)
for i in range(5):
    d.rounded_rectangle([180 + i * 172, 300, 330 + i * 172, 440], radius=8, outline=GREY, width=3, fill=PANEL)
    for k in range(4):
        d.rectangle([200 + i * 172, 320 + k * 26, 310 + i * 172, 336 + k * 26], outline=(100, 108, 130), width=1)
for i in range(5):
    d.line([(255 + i * 172, 296), (255 + i * 172, 266)], fill=GREY, width=3)
    arrow(d, 255 + i * 172, 266, 255 + i * 172, 252, col=GREY, w=3, size=7)
save(img, "part1.jpg")

# p2 — installed-base hub with orbit rings
img, d = new()
panel(d, 60, 100, 1080, 470)
for r in (200, 145, 90):
    d.ellipse([600 - r, 335 - r * 0.62, 600 + r, 335 + r * 0.62], outline=(52, 60, 84), width=2)
d.ellipse([560, 300, 640, 370], outline=AMBER, width=5, fill=PANEL2)
d.ellipse([588, 322, 612, 348], fill=AMBER)
for a in range(0, 360, 18):
    x = 600 + 470 * math.cos(math.radians(a)); y = 335 + 280 * math.sin(math.radians(a))
    if x < 90 or x > 1110 or y < 120 or y > 550: continue
    d.line([(600, 335), (x, y)], fill=(52, 60, 84), width=2)
    d.ellipse([x - 10, y - 10, x + 10, y + 10], outline=CYAN if a % 54 == 0 else GREY, width=3)
save(img, "part2.jpg")

# p3 — four roles around a router core
img, d = new()
panel(d, 60, 100, 1080, 470)
d.rounded_rectangle([450, 270, 750, 400], radius=12, outline=BLUE, width=4, fill=PANEL2)
for k in range(3):
    d.line([(480, 300 + k * 30), (720, 300 + k * 30)], fill=GREY, width=3)
# table icon
for k in range(3):
    d.line([(180, 180 + k * 22), (330, 180 + k * 22)], fill=CYAN, width=3)
# sliders
for k in range(3):
    d.line([(870, 180 + k * 24), (1020, 180 + k * 24)], fill=(52, 60, 84), width=3)
    d.ellipse([890 + k * 35, 174 + k * 24, 904 + k * 35, 188 + k * 24], fill=AMBER)
# label stack
for k in range(3):
    d.rounded_rectangle([200 + k * 10, 470 + k * 18, 320 + k * 10, 486 + k * 18], radius=4, outline=VIOLET, width=3)
# pulse
pts = [(870 + k * 26, 480 + (0 if k % 2 == 0 else 26)) for k in range(6)]
d.line(pts, fill=GREEN, width=4)
for cx, cy in ((255, 191), (945, 204), (260, 496), (935, 493)):
    dx, dy = 600 - cx, 335 - cy
    ts = []
    if dx:
        ts += [(450 - cx) / dx, (750 - cx) / dx]
    if dy:
        ts += [(270 - cy) / dy, (400 - cy) / dy]
    ts = [t for t in ts if 0 < t <= 1]
    t = min(ts) if ts else 0
    arrow(d, cx, cy, cx + dx * t, cy + dy * t, col=(52, 60, 84), w=2, size=6)
save(img, "part3.jpg")

# p4 — balance: closed vendor box vs open stack
img, d = new()
panel(d, 60, 100, 1080, 470)
d.line([(600, 150), (600, 490)], fill=GREY, width=6)
d.line([(340, 210), (860, 210)], fill=BLUE, width=6)
d.polygon([(600, 490), (535, 530), (665, 530)], fill=GREY)
d.line([(340, 210), (285, 320)], fill=GREY, width=3)
d.line([(340, 210), (395, 320)], fill=GREY, width=3)
d.arc([255, 285, 425, 375], 0, 180, fill=BLUE, width=5)
d.rounded_rectangle([285, 300, 395, 370], radius=6, outline=BLUE, width=3, fill=PANEL2)
d.line([(300, 320), (380, 320)], fill=BLUE, width=3)
d.line([(860, 210), (805, 320)], fill=GREY, width=3)
d.line([(860, 210), (915, 320)], fill=GREY, width=3)
d.arc([775, 285, 945, 375], 0, 180, fill=AMBER, width=5)
for k in range(3):
    d.rounded_rectangle([800, 300 + k * 18, 920, 314 + k * 18], radius=3, outline=AMBER, width=3, fill=PANEL2)
save(img, "part4.jpg")

# p5 — RP / DB / line cards
img, d = new()
panel(d, 60, 100, 1080, 470)
d.rounded_rectangle([180, 150, 1020, 240], radius=10, outline=CYAN, width=4, fill=PANEL2)
d.ellipse([560, 175, 640, 215], outline=CYAN, width=3)
d.line([(600, 240), (600, 300)], fill=GREY, width=4)
d.ellipse([540, 300, 660, 380], outline=VIOLET, width=4, fill=PANEL2)
d.line([(560, 320), (640, 320)], fill=VIOLET, width=3)
d.line([(560, 340), (640, 340)], fill=VIOLET, width=3)
d.line([(560, 360), (640, 360)], fill=VIOLET, width=3)
for i in range(3):
    x = 220 + i * 260
    d.rounded_rectangle([x, 440, x + 200, 540], radius=8, outline=GREY, width=3, fill=PANEL2)
    arrow(d, 600, 384, x + 100, 436, col=GREY, w=2, size=7)
save(img, "part5.jpg")

# p6 — flat heartbeat, kernel block, leak
img, d = new()
panel(d, 60, 100, 1080, 470)
d.line([(120, 220), (380, 220)], fill=GREEN, width=4)
pts = [(380, 220), (420, 160), (460, 280), (500, 220), (540, 220)]
d.line(pts, fill=GREEN, width=4)
d.line([(540, 220), (760, 220)], fill=RED, width=4)
d.rectangle([760, 170, 900, 270], outline=RED, width=4, fill=PANEL2)
d.line([(800, 200), (860, 200)], fill=RED, width=3)
d.line([(800, 230), (860, 230)], fill=RED, width=3)
# bucket with droplets
d.polygon([(980, 360), (1100, 360), (1080, 470), (1000, 470)], outline=AMBER, fill=PANEL2)
d.line([(980, 360), (1100, 360)], fill=AMBER, width=4)
for k in range(3):
    x = 1010 + k * 24
    d.ellipse([x, 500 + k * 10, x + 14, 514 + k * 10], fill=AMBER)
save(img, "part6.jpg")

# p7 — three weaknesses: broken lock, leaking vessel, cracked gear
img, d = new()
panel(d, 60, 100, 1080, 470)
# lock
d.arc([150, 190, 310, 350], 180, 360, fill=AMBER, width=8)
d.rounded_rectangle([160, 270, 300, 400], radius=10, outline=AMBER, width=4, fill=PANEL2)
d.line([(230, 300), (230, 360)], fill=AMBER, width=5)
d.line([(255, 330), (300, 300)], fill=RED, width=5)
# vessel
d.rounded_rectangle([480, 200, 700, 400], radius=14, outline=VIOLET, width=4, fill=PANEL2)
d.line([(500, 300), (680, 300)], fill=VIOLET, width=3)
for k in range(3):
    d.ellipse([540 + k * 40, 420 + k * 14, 556 + k * 40, 436 + k * 14], fill=VIOLET)
# gear
cx, cy = 930, 300
for a in range(0, 360, 45):
    x = cx + 90 * math.cos(math.radians(a)); y = cy + 90 * math.sin(math.radians(a))
    d.rectangle([x - 12, y - 12, x + 12, y + 12], fill=CYAN)
d.ellipse([cx - 80, cy - 80, cx + 80, cy + 80], outline=CYAN, width=5, fill=PANEL2)
d.ellipse([cx - 30, cy - 30, cx + 30, cy + 30], outline=CYAN, width=4)
d.line([(cx + 40, cy + 40), (cx + 80, cy + 90)], fill=RED, width=5)
save(img, "part7.jpg")

# p8 — parallel trains, one beacon, padlocked node
img, d = new()
panel(d, 60, 100, 1080, 470)
for i in range(4):
    y = 180 + i * 95
    d.line([(140, y), (1060, y)], fill=(52, 60, 84), width=4)
    for k in range(6):
        d.ellipse([200 + k * 150 - 9, y - 9, 200 + k * 150 + 9, y + 9], fill=BLUE if k < 4 else GREY)
    d.ellipse([900 - 16, y - 16, 900 + 16, y + 16], outline=RED, width=4)
d.line([(600, 130), (600, 160)], fill=AMBER, width=4)
d.polygon([(600, 120), (620, 145), (600, 170), (580, 145)], fill=AMBER)
# padlock on last row
d.arc([940, 490, 1000, 530], 180, 360, fill=RED, width=5)
d.rounded_rectangle([935, 515, 1005, 565], radius=6, outline=RED, width=4, fill=PANEL2)
save(img, "part8.jpg")

# p9 — two chains
img, d = new()
panel(d, 60, 100, 520, 470)
d.ellipse([120, 150, 200, 230], outline=AMBER, width=4)
d.line([(160, 230), (160, 290)], fill=AMBER, width=4)
for k in range(3):
    d.line([(110, 300 + k * 34), (230, 300 + k * 34)], fill=(52, 60, 84), width=4)
    d.ellipse([140 + k * 20, 292 + k * 34, 158 + k * 20, 310 + k * 34], fill=AMBER)
d.rounded_rectangle([100, 410, 260, 500], radius=8, outline=RED, width=4, fill=PANEL2)
for k in range(3):
    d.line([(120, 430 + k * 20), (240, 430 + k * 20)], fill=RED, width=3)
arrow(d, 160, 340, 160, 404, col=GREY, w=3, size=8)
panel(d, 620, 100, 520, 470)
d.line([(680, 200), (800, 200)], fill=CYAN, width=5)
d.line([(800, 200), (830, 160), (860, 250), (890, 200), (920, 200)], fill=CYAN, width=5)
d.line([(920, 200), (1020, 200)], fill=RED, width=5)
d.rectangle([1020, 160, 1090, 250], outline=RED, width=4, fill=PANEL2)
for r in (40, 65, 90):
    d.arc([790 - r, 360 - r, 790 + r, 360 + r], 200, 340, fill=RED, width=3)
for r in (40, 65, 90):
    d.arc([980 - r, 440 - r, 980 + r, 440 + r], 20, 160, fill=RED, width=3)
save(img, "part9.jpg")

# p10 — ladder and shield
img, d = new()
panel(d, 60, 100, 1080, 470)
for i in range(5):
    y = 500 - i * 70; x = 300 - i * 8
    d.rounded_rectangle([x, y, x + 330 + i * 16, y + 42], radius=8, fill=PANEL2,
                        outline=GREEN if i == 0 else GREY, width=3)
d.polygon([(880, 160), (990, 198), (990, 300), (880, 356), (770, 300), (770, 198)],
          fill=PANEL2, outline=GREEN, width=5)
d.line([(835, 250), (870, 290), (930, 210)], fill=GREEN, width=8)
d.line([(258, 520), (258, 160)], fill=(52, 60, 84), width=4)
save(img, "part10.jpg")
print("wrote", len(os.listdir(OUT)), "companions")