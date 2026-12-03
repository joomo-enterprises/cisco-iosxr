#!/usr/bin/env python3
"""Labeled heroes for the 10-part Cisco IOS XR / NX-OS hardening series."""
import os
import math
from PIL import Image, ImageDraw, ImageFont

DIR = "/mnt/d/k/internetworking/owlman/Cisco-IOSXR/images"
os.makedirs(DIR, exist_ok=True)
W, H = 1200, 675
BG = (13, 15, 20); PANEL = (24, 28, 40); PANEL2 = (32, 37, 54); GRID = (28, 33, 47)
BLUE = (96, 165, 250); CYAN = (80, 200, 230); RED = (240, 72, 62)
AMBER = (245, 184, 61); GREEN = (74, 222, 128); VIOLET = (139, 124, 246)
WHITE = (240, 242, 248); GREY = (150, 158, 178); DARKGREY = (100, 108, 130)
FDIR = "/usr/share/fonts/truetype/dejavu/"


def F(s, b=True):
    p = FDIR + ("DejaVuSans-Bold.ttf" if b else "DejaVuSans.ttf")
    if not os.path.exists(p):
        p = FDIR + "DejaVuSans.ttf"
    return ImageFont.truetype(p, s)


def new():
    img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img)
    for x in range(0, W, 60): d.line([(x, 0), (x, H)], fill=GRID, width=1)
    for y in range(0, H, 60): d.line([(0, y), (W, y)], fill=GRID, width=1)
    d.rectangle([0, 0, W, 10], fill=(20, 22, 30)); d.rectangle([0, H - 10, W, H], fill=(20, 22, 30))
    return img, d


def wrap(d, t, f, mw):
    out, cur = [], ""
    for w in t.split():
        x = (cur + " " + w).strip()
        if d.textlength(x, font=f) <= mw: cur = x
        else: out.append(cur); cur = w
    if cur: out.append(cur)
    return out


def header(d, t, s, c=BLUE):
    y = 26; f = F(34)
    for ln in wrap(d, t, f, 1080):
        d.text((60, y), ln, font=f, fill=c); y += 42
    d.text((60, y + 2), s, font=F(17, False), fill=GREY)
    return y + 30


def panel(d, x, y, w, h, fill=PANEL, outline=(52, 60, 84), width=2, radius=14):
    d.rounded_rectangle([x, y, x + w, y + h], radius=radius, fill=fill, outline=outline, width=width)


def center(d, cx, y, t, s, c, b=True):
    f = F(s, b); d.text((cx - d.textlength(t, font=f) / 2, y), t, font=f, fill=c)


def arrow(d, x1, y1, x2, y2, col=BLUE, w=3, size=10):
    d.line([(x1, y1), (x2, y2)], fill=col, width=w)
    a = math.atan2(y2 - y1, x2 - x1)
    p1 = (x2 - size * math.cos(a - math.pi / 6), y2 - size * math.sin(a - math.pi / 6))
    p2 = (x2 - size * math.cos(a + math.pi / 6), y2 - size * math.sin(a + math.pi / 6))
    d.polygon([p1, (x2, y2), p2], fill=col)


def box(d, x, y, w, h, t, s=None, c=BLUE, ts=18, ss=13):
    panel(d, x, y, w, h, outline=c, width=2)
    d.text((x + 16, y + 12), t, font=F(ts), fill=c)
    if s:
        yy = y + 12 + ts + 8
        for ln in wrap(d, s, F(ss, False), w - 32):
            d.text((x + 16, yy), ln, font=F(ss, False), fill=GREY); yy += ss + 6


def save(img, n): img.save(os.path.join(DIR, n), quality=92)


# ---------------------------------------------------------------- cover
img, d = new()
d.text((70, 120), "CISCO IOS XR", font=F(58), fill=BLUE)
d.text((70, 195), "The hardening release at the core", font=F(40), fill=WHITE)
d.text((70, 265), "OwlMan disclosure series — IOS XR / NX-OS, September 2026", font=F(20, False), fill=GREY)
d.text((70, 305), "Ten parts: the carrier edge, the defect backlog, and the patch matrix nobody owns.", font=F(17, False), fill=DARKGREY)
# ten traintrack bars
for i in range(10):
    x = 70 + i * 52
    d.rounded_rectangle([x, 420, x + 38, 428], radius=4, fill=RED if i in (6, 7) else BLUE)
d.text((70, 450), "Impact 7.27 · rank 6 of 26 · C=1 · uncovered 4.85 · SEC+AVAIL", font=F(17, False), fill=AMBER)
d.text((70, 480), "Patch state per-version · no single fixed release · closed source", font=F(16, False), fill=GREY)
# small chassis motif bottom right
panel(d, 780, 380, 350, 190, outline=(52, 60, 84))
for i in range(4):
    d.rounded_rectangle([800 + i * 80, 410, 864 + i * 80, 540], radius=6, outline=BLUE if i == 0 else GREY, width=2, fill=PANEL2)
d.text((800, 392), "RP", font=F(13), fill=CYAN)
save(img, "cover-banner.jpg")

# ---------------------------------------------------------------- p1
img, d = new()
header(d, "The operating system at the core of the Internet",
       "IOS XR carries transit for carriers — and September 2026 is a hardening release, not a war story")
panel(d, 60, 150, 520, 400)
# chassis
d.rounded_rectangle([100, 180, 540, 500], radius=10, outline=BLUE, width=3, fill=PANEL2)
d.rounded_rectangle([120, 200, 520, 270], radius=6, outline=CYAN, width=2, fill=PANEL)
d.text((136, 214), "ROUTE PROCESSOR", font=F(15), fill=CYAN)
d.text((136, 240), "BGP · IS-IS · policy · committed DB", font=F(12, False), fill=GREY)
for i in range(4):
    d.rounded_rectangle([120 + i * 100, 300, 210 + i * 100, 470], radius=6, outline=GREY, width=2, fill=PANEL)
    d.text((136 + i * 100, 312), f"LC{i}", font=F(13), fill=GREY)
    for k in range(4):
        d.rectangle([136 + i * 100, 350 + k * 26, 196 + i * 100, 366 + k * 26], outline=DARKGREY, width=1)
for i in range(4):
    arrow(d, 170 + i * 100, 300, 170 + i * 100, 275, col=GREY, w=2, size=6)
d.text((100, 515), "one image · many CPUs · one control plane", font=F(13, False), fill=DARKGREY)
for i, (t, s, c) in enumerate([
        ("Service-provider core", "ASR 9000 · NCS · CRS — the transit edge", BLUE),
        ("Closed image", "no diff, no audit, no source to read", AMBER),
        ("Per-version patch state", "train, platform and SMU decide the answer", RED)]):
    box(d, 620, 165 + i * 128, 520, 108, t, s, c, ts=19)
d.text((60, 580), "The vulnerability is a code-quality finding. The risk is the gap between the advisory and your inventory.", font=F(15, False), fill=AMBER)
save(img, "part1-hero.jpg")

# ---------------------------------------------------------------- p2
img, d = new()
header(d, "Thirty-nine million devices, one vendor",
       "Cisco's platform scale — and the slice of it that carries other networks' traffic")
stats = [("39M", "networking devices", BLUE), ("1B", "clients monthly", CYAN),
         ("28.7%", "Ethernet switch revenue (IDC)", GREY), ("~42%", "service-provider routing (Synergy)", GREY)]
for i, (n, s, c) in enumerate(stats):
    x = 60 + i * 270
    panel(d, x, 150, 250, 150)
    d.text((x + 22, 168), n, font=F(38), fill=c)
    for j, ln in enumerate(wrap(d, s, F(13, False), 210)):
        d.text((x + 22, 226 + j * 18), ln, font=F(13, False), fill=GREY)
panel(d, 60, 325, 1080, 230)
center(d, 600, 345, "POSITION, NOT COUNT", 20, AMBER)
d.text((100, 385), "An edge router holds the full Internet table and the policy that decides", font=F(16, False), fill=WHITE)
d.text((100, 412), "which customer reaches which destination.", font=F(16, False), fill=WHITE)
for i, (t, c) in enumerate([("steer", RED), ("blackhole", RED), ("intercept", RED), ("inject", AMBER)]):
    panel(d, 120 + i * 250, 455, 210, 70, outline=c, width=2)
    center(d, 225 + i * 250, 472, t, 20, c)
d.text((60, 580), "One compromised PE is attacker-writable routing policy at carrier scale.", font=F(15, False), fill=AMBER)
save(img, "part2-userbase.jpg")

# ---------------------------------------------------------------- p3
img, d = new()
header(d, "What a core router actually does",
       "Full table · policy · MPLS · telemetry — four jobs in one closed image")
cards = [("BGP full table", "≈1M IPv4 prefixes, attributes, communities, AS paths; convergence on every withdrawal", BLUE),
         ("RPL policy", "prefix-sets, community matches, local preference — plain text that bends traffic", AMBER),
         ("MPLS and services", "label swap, L3VPN, EVPN, segment routing, subscriber sessions", VIOLET),
         ("Telemetry and timing", "NetFlow/IPFIX, counters, BFD, SyncE and PTP for mobile backhaul", CYAN)]
for i, (t, s, c) in enumerate(cards):
    x, y = 60 + (i % 2) * 550, 150 + (i // 2) * 170
    box(d, x, y, 520, 140, t, s, c, ts=20, ss=14)
    gx, gy = x + 400, y + 96
    if i == 0:      # table rows
        for k in range(3):
            d.line([(gx, gy + k * 10), (gx + 90, gy + k * 10)], fill=c, width=3)
    elif i == 1:    # sliders
        for k in range(3):
            d.line([(gx, gy + k * 12), (gx + 90, gy + k * 12)], fill=(52, 60, 84), width=3)
            d.ellipse([gx + 20 + k * 25, gy + k * 12 - 5, gx + 30 + k * 25, gy + k * 12 + 5], fill=c)
    elif i == 2:    # label stack
        for k in range(3):
            d.rounded_rectangle([gx + k * 8, gy + k * 12, gx + 60 + k * 8, gy + 10 + k * 12], radius=3, outline=c, width=2)
    else:           # pulse
        pts = [(gx + k * 15, gy + (0 if k % 2 == 0 else 18)) for k in range(7)]
        d.line(pts, fill=c, width=3)
panel(d, 60, 500, 1080, 80)
d.text((80, 516), "Every job allocates state, every state has a lifetime, and every lifetime is a place", font=F(15), fill=WHITE)
d.text((80, 542), "where CWE-664 becomes a leak, a stale handle, or a panic.", font=F(14, False), fill=AMBER)
save(img, "part3-uses.jpg")

# ---------------------------------------------------------------- p4
img, d = new()
header(d, "What you trade for a single vendor",
       "Junos · Arista EOS · Nokia SR OS · FRR — each wins somewhere")
rows = [
    ("Cisco IOS XR", "integration · support · carrier feature depth", "price · closed image · contract-gated bugs", BLUE),
    ("Juniper Junos", "commit confirmed · policy ergonomics", "smaller SP share · own release model", GREEN),
    ("Arista EOS", "data-centre automation · single image", "shorter carrier-core history", AMBER),
    ("Nokia SR OS", "model-driven CLI · carrier services", "ecosystem size · different ops model", VIOLET),
    ("FRRouting", "open source · cost · you can read it", "you own integration and memory safety", CYAN),
]
for i, (p, w, l, c) in enumerate(rows):
    y = 148 + i * 84
    panel(d, 60, y, 1080, 72)
    d.text((80, y + 14), p, font=F(18), fill=c)
    d.text((300, y + 12), "wins: " + w, font=F(13, False), fill=WHITE)
    d.text((300, y + 40), "trades: " + l, font=F(13, False), fill=GREY)
d.text((60, 582), "The trade is not immunity: a closed image still has access-control, lifetime and arithmetic bugs.", font=F(15, False), fill=AMBER)
save(img, "part4-alternatives.jpg")

# ---------------------------------------------------------------- p5
img, d = new()
header(d, "Inside IOS XR: two planes, one defect number",
       "Route processor, line cards, committed database — and a bug ID that tells you nothing")
panel(d, 60, 150, 540, 390)
d.rounded_rectangle([90, 175, 570, 245], radius=8, outline=CYAN, width=3, fill=PANEL2)
d.text((108, 188), "ROUTE PROCESSOR", font=F(16), fill=CYAN)
d.text((108, 214), "BGP · IGP · RPL · configuration engine", font=F(12, False), fill=GREY)
d.rounded_rectangle([140, 285, 520, 340], radius=8, outline=VIOLET, width=3, fill=PANEL2)
center(d, 330, 296, "SYSDB / CDB", 15, VIOLET)
center(d, 330, 318, "committed state both planes read", 11, GREY, False)
for i in range(2):
    d.rounded_rectangle([100 + i * 250, 390, 320 + i * 250, 495], radius=8, outline=GREY, width=3, fill=PANEL)
    d.text((118 + i * 250, 404), f"LINE CARD {i}", font=F(14), fill=GREY)
    d.text((118 + i * 250, 428), "own CPU · own image", font=F(11, False), fill=DARKGREY)
    d.text((118 + i * 250, 448), "forwarding ASIC", font=F(11, False), fill=DARKGREY)
arrow(d, 330, 248, 330, 282, col=GREY, w=3, size=8)
arrow(d, 240, 343, 210, 387, col=GREY, w=2, size=7)
arrow(d, 420, 343, 450, 387, col=GREY, w=2, size=7)
panel(d, 630, 150, 510, 190)
d.text((650, 166), "CSCwd53591", font=F(22), fill=AMBER)
d.text((650, 200), "CSC  +  wd  +  53591", font=F(16), fill=WHITE)
d.text((650, 228), "prefix   letters   sequence", font=F(12, False), fill=GREY)
d.text((650, 262), "Severity, affected releases and first-fixed", font=F(13, False), fill=GREY)
d.text((650, 284), "live in a contract-gated database.", font=F(13, False), fill=RED)
panel(d, 630, 360, 510, 180)
d.text((650, 376), "THE EVIDENCE GAP", font=F(15), fill=AMBER)
d.text((650, 406), "No public per-CVE description.", font=F(14, False), fill=WHITE)
d.text((650, 432), "No public CVSS. No public version matrix.", font=F(14, False), fill=WHITE)
d.text((650, 462), "Not a research failure — a commercial gate.", font=F(13, False), fill=GREY)
d.text((60, 565), "A reload clears the symptom and destroys the evidence. Capture before you reboot.", font=F(15, False), fill=AMBER)
save(img, "part5-engine.jpg")

# ---------------------------------------------------------------- p6
img, d = new()
header(d, "The smaller failures: watchdogs, panics, leaks",
       "Five field defects that take networks down more often than the CVE")
items = [
    ("CSCwd53591", "watchdog reload", "heartbeat missed → card or RP reset", RED),
    ("CSCvz65993", "no mechanism published", "identifier only — do not invent one", GREY),
    ("CSCvr57551", "kernel panic", "whole RP restarts; all sessions drop", RED),
    ("CSCvo86286", "no mechanism published", "identifier only — do not invent one", GREY),
    ("CSCvx38752", "memory leak", "slow, monotonic, terminal at OOM", AMBER),
]
for i, (cid, t, s, c) in enumerate(items):
    y = 148 + i * 78
    panel(d, 60, y, 1080, 66, outline=c, width=2)
    d.text((80, y + 12), cid, font=F(16), fill=c)
    d.text((280, y + 10), t, font=F(17), fill=WHITE)
    d.text((600, y + 16), s, font=F(13, False), fill=GREY)
d.text((60, 560), "The log shows the watchdog expiry, not the reason the process blocked.", font=F(15, False), fill=WHITE)
d.text((60, 590), "Triage: preserve logs and cores first, reload second.", font=F(15, False), fill=AMBER)
save(img, "part6-failures.jpg")

# ---------------------------------------------------------------- p7
img, d = new()
header(d, "The first and most fundamental flaw: CVE-2026-20274",
       "A hardening release, three CWE families, no exploitation claim")
cwe = [("CWE-284", "Improper access control", "a principal reaches an operation above its level: CLI, API, management service", AMBER),
       ("CWE-664", "Resource lifetime", "leak, stale handle, use-after-free in long-running processes", VIOLET),
       ("CWE-682", "Incorrect calculation", "size, bound or counter wrong — corruption or crash under traffic shape", CYAN)]
for i, (n, t, s, c) in enumerate(cwe):
    x = 60 + i * 360
    panel(d, x, 150, 340, 190, outline=c, width=2)
    d.text((x + 16, 162), n, font=F(24), fill=c)
    d.text((x + 16, 208), t, font=F(16), fill=WHITE)
    for j, ln in enumerate(wrap(d, s, F(12, False), 300)):
        d.text((x + 16, 240 + j * 18), ln, font=F(12, False), fill=GREY)
panel(d, 60, 370, 1080, 150)
d.text((80, 386), "\u201ca comprehensive internal security review\u201d", font=F(19), fill=WHITE)
d.text((80, 420), "Internally discovered · not a response to exploitation · severity unverified", font=F(14, False), fill=AMBER)
d.text((80, 452), "CVE-2026-20274, -20275, -20276 and related identifiers", font=F(14, False), fill=GREY)
d.text((80, 482), "Individual CVSS and affected-version data not retrieved — Bug Search Tool is contract-gated.", font=F(12, False), fill=DARKGREY)
d.text((60, 560), "On a router the configuration is the forwarding behaviour: policy is the exploit primitive.", font=F(16), fill=WHITE)
save(img, "part7-hardening.jpg")

# ---------------------------------------------------------------- p8
img, d = new()
header(d, "One advisory, many trains: the version sprawl",
       "No single fixed release — a matrix per train, platform and SMU")
# four train lines
for i, (label, col) in enumerate([("7.9.x", BLUE), ("7.11.x", BLUE), ("24.x", AMBER), ("25.x", GREEN)]):
    y = 190 + i * 78
    d.text((80, y - 8), label, font=F(15), fill=col)
    d.line([(180, y), (1100, y)], fill=(52, 60, 84), width=3)
    for k in range(6):
        x = 220 + k * 150
        d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=col if k < 4 else GREY)
    d.ellipse([900, y - 12, 924, y + 12], outline=RED, width=3)
d.text((180, 152), "advisory", font=F(12, False), fill=DARKGREY)
d.text((930, 160), "first fixed?", font=F(12, False), fill=RED)
panel(d, 60, 505, 1080, 75)
d.text((80, 518), "Per device: platform · train · image · active packages · committed packages", font=F(14), fill=WHITE)
d.text((80, 544), "advisory status · first fixed · SMU · support state · decision · owner · date", font=F(14, False), fill=GREY)
d.text((60, 600), "Unknown is a state in the matrix, not an answer.", font=F(15, False), fill=AMBER)
save(img, "part8-versions.jpg")

# ---------------------------------------------------------------- p9
img, d = new()
header(d, "From a read-only account to a rewritten routing table",
       "Two chains: policy change, or reconvergence — neither needs a payload")
panel(d, 60, 150, 520, 380)
d.text((80, 166), "ACCESS-CONTROL CLASS", font=F(15), fill=AMBER)
acc = [("1", "low-privilege foothold"), ("2", "missing check crossed"),
       ("3", "route-policy rewritten"), ("4", "traffic steered / blackholed")]
for i, (n, t) in enumerate(acc):
    y = 200 + i * 78
    panel(d, 80, y, 480, 60, outline=AMBER if i < 3 else RED, width=2)
    d.text((96, y + 12), n, font=F(18), fill=AMBER if i < 3 else RED)
    d.text((126, y + 18), t, font=F(14, False), fill=WHITE)
panel(d, 620, 150, 520, 380)
d.text((640, 166), "AVAILABILITY CLASS", font=F(15), fill=CYAN)
av = [("1", "traffic shape / resource threshold"), ("2", "process crash or watchdog"),
      ("3", "all BGP sessions drop"), ("4", "peers reconverge, repeat if trigger persists")]
for i, (n, t) in enumerate(av):
    y = 200 + i * 78
    panel(d, 640, y, 480, 60, outline=CYAN if i < 3 else RED, width=2)
    d.text((656, y + 12), n, font=F(18), fill=CYAN if i < 3 else RED)
    d.text((686, y + 18), t, font=F(13, False), fill=WHITE)
d.text((60, 552), "Silent success: nothing crashes, counters look normal, the network obeys the attacker.", font=F(15, False), fill=WHITE)
d.text((60, 582), "The signature is a configuration diff, not a packet.", font=F(15, False), fill=AMBER)
save(img, "part9-chain.jpg")

# ---------------------------------------------------------------- p10
img, d = new()
header(d, "The way out: matrix, hardened plane, watchful ops",
       "There is no OwlMan patch — the ladder is operator controls")
rungs = [
    ("1", "Patch matrix per train", "trains · images · SMUs · EoL", GREEN),
    ("2", "Harden the management plane", "ACL · CoPP · out-of-band", GREEN),
    ("3", "AAA least privilege", "command accounting · MFA", AMBER),
    ("4", "Config integrity", "hash · diff · alert", AMBER),
    ("5", "Protocol stability", "max-prefix · GTSM · NSR", BLUE),
    ("6", "Redundancy", "dual RP · NSF · tested switchover", BLUE),
    ("7", "Detection", "watchdog · panic · memory slope", VIOLET),
]
for i, (n, t, s, c) in enumerate(rungs):
    if i < 4:
        x, y = 60, 150 + i * 100
    else:
        x, y = 620, 150 + (i - 4) * 100
    panel(d, x, y, 520, 84, outline=c, width=2)
    d.text((x + 18, y + 16), n, font=F(24), fill=c)
    d.text((x + 58, y + 12), t, font=F(16), fill=WHITE)
    d.text((x + 58, y + 44), s, font=F(12, False), fill=GREY)
panel(d, 620, 450, 520, 84, outline=RED, width=2)
d.text((640, 462), "NO OWLMAN PATCH", font=F(16), fill=RED)
d.text((640, 488), "closed source · operator controls only", font=F(12, False), fill=GREY)
d.text((60, 560), "The advisory is one document. The fix is a matrix, and the matrix needs an owner.", font=F(15, False), fill=WHITE)
d.text((60, 590), "Know your versions. Shrink the plane. Watch the boxes.", font=F(15, False), fill=AMBER)
save(img, "part10-fix.jpg")

print("wrote", len([f for f in os.listdir(DIR) if f.endswith('.jpg')]), "heroes")