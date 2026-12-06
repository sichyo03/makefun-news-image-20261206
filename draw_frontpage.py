#!/usr/bin/env python3
"""Draw the 5 December 2026 broadsheet front page (1024x1024 PNG).

Build-time generator for the make.fun news-image-20261205 entry.
The submitted program (main.ts) copies the PNG this script produces.
Everything is drawn with PIL shapes and text: no network, no photos.
Every story below was verified as happened or first reported on
Sat 5 Dec 2026 (in some timezone); big stories from other days are
listed in the DATE CHECK footer instead of being shown as the day's news.
"""
from PIL import Image, ImageDraw, ImageFont
import math
import os

W = H = 1024
PAPER = (250, 246, 236)
INK = (24, 24, 28)
NAVY = (16, 34, 74)
RED = (178, 32, 40)
GREY = (96, 96, 104)
RULE = (196, 188, 172)
CREAM = (244, 238, 222)

SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANS_I = "/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf"
DEJA_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def F(path, size):
    return ImageFont.truetype(path, size)


# ---------------------------------------------------------------- data
# (kicker, headline, summary, why-or-None, source, badge, scene, region)
LEADS = [
    ("REKO DIQ · PAKISTAN", "Siege ends: 8 hostages killed, Barrick halts work",
     "All 7 attackers dead; 1,000+ evacuated. Dead: 1 Australian, 2 South Africans, 5 Pakistanis.",
     "A giant copper-gold find, now shut.",
     "Dawn · AP", "CONFIRMED", "mine", "S. ASIA"),
    ("BANJUL · ELECTION", "Gambia counts: Barrow leads early tallies",
     "7.5% counted by 00:37 GMT: Barrow 38%, Darboe 27%, Bensouda 25%. Final results due Sunday night.",
     "A third term hangs on the count.",
     "The Standard", "ONGOING", "ballot", "AFRICA"),
    ("GLOBAL · MARKETS", "Bitcoin slides to ~$43,300 after $4B capitulation",
     "Down 25% on the week after a record $4B capitulation day. $43,164 at 01:13 UTC Sunday.",
     "Crypto rout pressures risk assets.",
     "Coinotag · Finnhub", "REPORTED", "coin", "MARKETS"),
]

PANELS = [
    ("WASHINGTON · USA", "Democrats tie funding deal to Iran war limits",
     "Funding runs out 11 Dec; no bill text by Saturday night.",
     "ASEAN NOW", "REPORTED", "gavel", "N. AMERICA"),
    ("ABU DHABI · F1", "Hadjar on pole for Abu Dhabi finale",
     "Maiden pole 1:23.956; race 17:00 local today.",
     "Sky Sports", "ONGOING", "race", "M. EAST"),
    ("LONDON · RUSSIA", "UK spy chief warns on Russian misinformation",
     "MI6 chief cites AI fakes, incl. a fake Burnham–Macron call.",
     "Reuters", "REPORTED", "tower", "EUROPE"),
    ("DOHA · DIPLOMACY", "Doha Forum day 2: trust in governance",
     "Day two of the 24th forum in Qatar.",
     "QNA", "REPORTED", "forum", "M. EAST"),
    ("DAKAR · SENEGAL", "IMF lent $1.8B on hidden-debt books",
     "Fund lent as Senegal's true debt load was concealed, report says.",
     "Today News Africa", "REPORTED", "bars", "AFRICA"),
    ("SOUTH CHINA SEA", "China fires water cannon at Philippine vessel",
     "Coast Guard statement Sunday after Saturday's clash at sea.",
     "Reuters", "CONFIRMED", "boat", "E. ASIA"),
    ("SEOUL · KOREA", "Heavy rain, winds disrupt 235 flights",
     "52 cancelled, 183 delayed as storms batter the peninsula.",
     "Aju Press", "REPORTED", "flood", "E. ASIA"),
    ("LA PAZ · BOLIVIA", "Diesel-subsidy strike enters day seven",
     "Nationwide blockades hold; third La Paz meeting failed.",
     "TheWkly", "ONGOING", "strike", "S. AMERICA"),
    ("NAROOMA · AUSTRALIA", "Surfer missing after shark attack",
     "Attack ~7:45am local; remains found in search off NSW coast.",
     "AFP", "REPORTED", "shark", "OCEANIA"),
    ("VANDENBERG · SPACE", "Falcon 9 to launch 32 OneWeb satellites",
     "Liftoff 15:54 UTC today; booster on its ninth flight.",
     "Space Calendar", "ONGOING", "rocket", "SCIENCE"),
]

# (place, text, source, region) — one-line briefs, all first reported 6 Dec 2026
BRIEFS = [
    ("WELLINGTON", "Labour holds both recount seats", "Stuff", "OCEANIA"),
    ("PORT MORESBY", "Marape: NZ a steady partner", "PNG Hauslain", "OCEANIA"),
    ("MANILA", "Duterte ran Davao police: ICC", "Manila Times", "S.E. ASIA"),
    ("MANILA", "VP verdict set for Dec 17", "Manila Times", "S.E. ASIA"),
    ("MANILA", "Petition vs DOJ findings", "Manila Times", "S.E. ASIA"),
    ("MANILA", "Ceres Bus sees 2027 growth", "Manila Times", "S.E. ASIA"),
    ("HAPUR", "AIMIM calls Dec 6 a dark day", "Indian Econ. Observer", "S. ASIA"),
    ("INDIA", "Andhra into maiden SMAT final", "Daily Jagran", "S. ASIA"),
    ("ZHUHAI", "PLA Navy ships for airshow", "China Daily Brief", "E. ASIA"),
    ("NANJING", "City expands AI integration", "China Daily Brief", "E. ASIA"),
    ("SYDNEY", "Greens to challenge PM in 2028", "SMH", "OCEANIA"),
    ("SYDNEY", "PM: Bondi anniversary difficult", "Reuters", "OCEANIA"),
    ("GENEVA", "Bosphorus delays lift oil costs", "Ports Europe", "WORLD"),
    ("BRUSSELS", "Nine EU states seek $13.1B loans", "Defense Post", "EUROPE"),
    ("SKIVE", "Clean Planet buys plastic plant", "Hub-4", "EUROPE"),
    ("ANTWERP", "EU imports Russian ammonia", "Germany Eye", "EUROPE"),
    ("BERLIN", "Tax take to hit €1tn in 2027", "Germany Eye", "EUROPE"),
    ("SANAA", "Coalition says it hit 2 launchers", "tafs.uz", "M. EAST"),
    ("BEIRUT", "Hezbollah protests continue", "Earth Daily Record", "M. EAST"),
    ("RIYADH", "GCC condemns Farasan port attack", "SPA", "M. EAST"),
    ("MOGADISHU", "Speaker bars 12 MPs", "FTL Somalia", "AFRICA"),
    ("ABU DHABI", "F2 title decider: Dunne leads by 2", "RacingNews365", "M. EAST"),
    ("LONDON", "North London derby today", "NBC Sports", "EUROPE"),
    ("NEWCASTLE", "Tyne-Wear derby today", "FootballGroundGuide", "EUROPE"),
    ("LIVERPOOL", "Everton v Fulham today", "NBC Sports", "EUROPE"),
    ("PITTSBURGH", "NFL: Texans at Steelers tonight", "Yardbarker", "N. AMERICA"),
    ("USA", "NFL Week 13: 12 Sunday games", "NFLSchedules", "N. AMERICA"),
    ("DETROIT", "NBA Cup: Celtics at Pistons", "Sportradar", "N. AMERICA"),
    ("PORTLAND", "NBA Cup: Grizzlies at Blazers", "Hoopster", "N. AMERICA"),
    ("INDIANAPOLIS", "Big Ten title game live", "247Sports", "N. AMERICA"),
    ("USA", "Playoff bracket reveal today", "AP", "N. AMERICA"),
    ("SE USA", "Severe storms risk Sunday", "WPC", "N. AMERICA"),
    ("COLORADO", "Winter storm snow tapers Sunday", "NWS", "N. AMERICA"),
    ("FLORIDA", "Record Dec heat, fog, storms", "NWS", "N. AMERICA"),
    ("KYIV", "All-day power cuts in force", "Ukrenergo", "EUROPE"),
]

NUMBERS = [
    ("8", "hostages killed at Reko Diq"),
    ("38%", "Barrow share, early Gambia tallies"),
    ("$43,164", "Bitcoin at 01:13 UTC Sunday"),
    ("11 DEC", "US federal funding runs out"),
    ("1:23.956", "Hadjar's maiden F1 pole lap"),
    ("235", "Korea flights hit by rain"),
]

TIMELINE = [
    ("00:05", "Spy chief warns on misinfo"),
    ("00:13", "Bitcoin $43.3k"),
    ("00:37", "Gambia: Barrow 38%"),
    ("00:54", "Reko Diq outcome out"),
    ("01:13", "Bitcoin $43,164"),
    ("13:00", "F1 Abu Dhabi finale"),
]

EXCLUDED = [
    "Fujian tunnel fire, 26 dead — 5 Dec",
    "F-16 down near Hormuz — crashed 4 Dec",
    "Fort Hood execution carried out — 5 Dec",
    "Spain election, PP wins — voted 29 Nov",
    "UK-EU reset summit deal — 20 Nov",
    "Kyiv/Kaniv barrage, 12 dead — 5 Dec",
    "SpiceJet six-day halt — announced 5 Dec",
    "Bitcoin crash to $41k — 4-5 Dec",
    "Machado convoy pelted — 5 Dec",
    "Houthi hits Farasan pier — 5 Dec",
]

BADGE_COLORS = {
    "OFFICIAL": (28, 122, 54),
    "CONFIRMED": (16, 34, 74),
    "REPORTED": (154, 92, 16),
    "CLAIM": (178, 32, 40),
    "ONGOING": (110, 52, 140),
}


# ---------------------------------------------------------------- helpers
def wrap(draw, text, font, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=font) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def badge(draw, x, y, label):
    f = F(SANS_B, 10)
    tw = draw.textlength(label, font=f)
    c = BADGE_COLORS[label]
    draw.rounded_rectangle([x, y, x + tw + 12, y + 16], radius=3, fill=c)
    draw.text((x + 6, y + 2), label, font=f, fill=(255, 255, 255))
    return tw + 12


def num_chip(draw, cx, cy, n):
    r = 11
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED)
    f = F(DEJA_B, 12)
    t = str(n)
    tw = draw.textlength(t, font=f)
    draw.text((cx - tw / 2, cy - 8), t, font=f, fill=(255, 255, 255))


# ---------------------------------------------------------------- scenes
def scene_jet(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(24, 34, 58))
    # sea
    d.rectangle([x0, y1 - 18, x1, y1], fill=(30, 72, 110))
    for i in range(5):
        wx = x0 + 10 + i * ((x1 - x0 - 20) // 4)
        d.arc([wx, y1 - 16, wx + 18, y1 - 6], 180, 360, fill=(120, 170, 210), width=2)
    # fighter jet silhouette, nose down-right
    jx, jy = x0 + 60, y0 + 22
    d.polygon([(jx - 34, jy + 6), (jx + 30, jy - 2), (jx + 40, jy + 2),
               (jx + 6, jy + 10), (jx - 8, jy + 18), (jx - 12, jy + 8)], fill=(200, 205, 215))
    d.polygon([(jx - 34, jy + 6), (jx - 46, jy - 4), (jx - 40, jy + 8)], fill=(160, 168, 182))
    d.ellipse([jx + 8, jy - 3, jx + 22, jy + 4], fill=(90, 130, 190))
    # parachute + pilot over the sea
    px, py = x1 - 52, y0 + 20
    d.arc([px - 16, py - 10, px + 16, py + 10], 180, 360, fill=(250, 220, 120), width=3)
    d.line([(px - 14, py), (px, py + 14)], fill=(250, 220, 120), width=1)
    d.line([(px + 14, py), (px, py + 14)], fill=(250, 220, 120), width=1)
    d.ellipse([px - 3, py + 14, px + 3, py + 20], fill=(255, 255, 255))
    d.line([(px, py + 20), (px, py + 28)], fill=(255, 255, 255), width=2)
    # rescue boat
    bx = x1 - 78
    d.polygon([(bx, y1 - 18), (bx + 44, y1 - 18), (bx + 36, y1 - 10), (bx + 8, y1 - 10)],
              fill=(240, 120, 40))
    d.rectangle([bx + 16, y1 - 26, bx + 30, y1 - 18], fill=(240, 200, 120))
    d.rectangle([x0, y1 - 14, x0 + 172, y1], fill=RED)
    d.text((x0 + 6, y1 - 12), "FELL FRIDAY · PILOT SAFE", font=F(SANS_B, 9), fill=(255, 255, 255))


def scene_mine(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(56, 48, 42))
    # mountain ridge
    d.polygon([(x0, y1), (x0 + 40, y0 + 14), (x0 + 86, y1)], fill=(96, 78, 58))
    d.polygon([(x0 + 70, y1), (x0 + 130, y0 + 6), (x0 + 196, y1)], fill=(112, 92, 68))
    d.polygon([(x0 + 118, y0 + 20), (x0 + 130, y0 + 6), (x0 + 142, y0 + 20)], fill=(230, 225, 215))
    # mine entrance + headframe
    d.rectangle([x0 + 96, y1 - 26, x0 + 150, y1], fill=(30, 26, 22))
    d.polygon([(x0 + 104, y1 - 26), (x0 + 123, y1 - 44), (x0 + 142, y1 - 26)], outline=(210, 200, 180), width=2)
    d.line([(x0 + 123, y1 - 44), (x0 + 123, y1 - 26)], fill=(210, 200, 180), width=2)
    # smoke
    for i in range(3):
        sx = x0 + 150 + i * 18
        d.ellipse([sx - 10, y0 + 8 + i * 3, sx + 10, y0 + 26 + i * 3], fill=(120, 115, 108))
    d.rectangle([x0, y1 - 14, x0 + 168, y1], fill=RED)
    d.text((x0 + 6, y1 - 12), "8 KILLED · SIEGE OVER", font=F(SANS_B, 9), fill=(255, 255, 255))


def scene_ballot(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(250, 246, 236), outline=RULE)
    d.rectangle([x0 + 14, y0 + 20, x0 + 78, y1 - 6], fill=(120, 84, 48))
    d.rectangle([x0 + 24, y0 + 27, x0 + 68, y0 + 33], fill=INK)
    d.rectangle([x0 + 34, y0 + 6, x0 + 58, y0 + 29], fill=(255, 255, 255), outline=GREY)
    # marbles (Gambia votes with marbles dropped in drums)
    for i, mx in enumerate((x0 + 40, x0 + 52)):
        d.ellipse([mx - 4, y0 + 12 + i * 6, mx + 4, y0 + 20 + i * 6], fill=(28, 122, 54) if i == 0 else RED)
    d.text((x0 + 88, y0 + 8), "BARROW AHEAD", font=F(DEJA_B, 20), fill=RED)
    d.text((x0 + 88, y0 + 34), "38% IN EARLY TALLIES", font=F(SANS_B, 8), fill=GREY)


def scene_gavel(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(52, 44, 36))
    for i in range(3):
        bx = x0 + 14 + i * 26
        d.rectangle([bx, y0 + 18, bx + 12, y1 - 10], fill=(232, 224, 200))
    d.polygon([(x0 + 6, y0 + 18), (x0 + 92, y0 + 18), (x0 + 49, y0 + 5)], fill=(232, 224, 200))
    d.rectangle([x0 + 6, y1 - 10, x0 + 92, y1 - 5], fill=(232, 224, 200))
    d.text((x0 + 98, y0 + 8), "SHUTDOWN", font=F(DEJA_B, 14), fill=(255, 255, 255))
    d.text((x0 + 98, y0 + 27), "FUNDS END 11 DEC", font=F(SANS_B, 8), fill=(235, 220, 190))


def scene_tower(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(70, 62, 54))
    tx = x0 + 30
    d.rectangle([tx, y0 + 8, tx + 22, y1], fill=(210, 200, 180))
    d.polygon([(tx + 4, y0 + 8), (tx + 11, y0 + 1), (tx + 18, y0 + 8)], fill=(210, 200, 180))
    for r in range(3):
        for c in range(2):
            d.rectangle([tx + 4 + c * 9, y0 + 14 + r * 10, tx + 10 + c * 9, y0 + 20 + r * 10],
                        fill=(90, 80, 66))
    # interception flash
    fx, fy = tx + 58, y0 + 16
    for k in range(8):
        a = k * math.pi / 4
        d.line([(fx, fy), (fx + 14 * math.cos(a), fy + 14 * math.sin(a))], fill=(255, 200, 80), width=2)
    d.ellipse([fx - 5, fy - 5, fx + 5, fy + 5], fill=(255, 230, 140))
    d.line([(fx - 30, fy + 24), (fx - 4, fy + 4)], fill=(200, 200, 205), width=2)
    d.rectangle([x0, y1 - 14, x0 + 118, y1], fill=RED)
    d.text((x0 + 5, y1 - 12), "MISINFO WARNING", font=F(SANS_B, 9), fill=(255, 255, 255))


def scene_explosion(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(44, 40, 38))
    # facility block
    d.rectangle([x0 + 12, y1 - 24, x0 + 96, y1], fill=(120, 112, 100))
    for i in range(3):
        d.rectangle([x0 + 20 + i * 26, y1 - 18, x0 + 32 + i * 26, y1 - 10], fill=(60, 56, 50))
    # blast star
    cx, cy = x0 + 54, y0 + 22
    for k in range(10):
        a = k * math.pi / 5
        r1 = 16 if k % 2 == 0 else 8
        d.line([(cx, cy), (cx + r1 * math.cos(a), cy + r1 * math.sin(a))],
               fill=(255, 140, 40) if k % 2 == 0 else (255, 210, 90), width=3)
    d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=(255, 240, 190))
    # smoke
    for i in range(3):
        sx = x0 + 96 + i * 16
        d.ellipse([sx - 9, y0 + 6 + i * 2, sx + 9, y0 + 22 + i * 2], fill=(105, 100, 95))
    d.text((x0 + 96, y0 + 30), "5 DEAD", font=F(DEJA_B, 13), fill=(255, 255, 255))
    d.rectangle([x0, y1 - 14, x0 + 150, y1], fill=RED)
    d.text((x0 + 5, y1 - 12), "IAEA SEEKS ANSWERS", font=F(SANS_B, 9), fill=(255, 255, 255))


def scene_tunnel(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(48, 46, 50))
    # tunnel arch
    d.pieslice([x0 + 18, y0 + 4, x1 - 18, y1 + 40], 180, 360, fill=(22, 22, 26))
    d.rectangle([x0 + 18, (y0 + y1) // 2 + 8, x1 - 18, y1], fill=(22, 22, 26))
    # truck silhouette
    ty = y1 - 16
    d.rectangle([x0 + 44, ty - 14, x0 + 92, ty], fill=(150, 150, 158))
    d.rectangle([x0 + 92, ty - 10, x0 + 106, ty], fill=(130, 130, 138))
    for wx in (x0 + 52, x0 + 84, x0 + 98):
        d.ellipse([wx - 4, ty - 1, wx + 4, ty + 6], fill=(15, 15, 18))
    # flames
    for i, fx in enumerate((x0 + 56, x0 + 70, x0 + 84)):
        d.polygon([(fx - 6, ty - 14), (fx, ty - 28 - (i % 2) * 5), (fx + 6, ty - 14)],
                  fill=(255, 120, 30) if i % 2 == 0 else (255, 190, 60))
    d.rectangle([x0, y1 - 14, x0 + 150, y1], fill=RED)
    d.text((x0 + 5, y1 - 12), "26 DEAD IN TUNNEL FIRE", font=F(SANS_B, 9), fill=(255, 255, 255))


def scene_handshake(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(22, 44, 120))
    cx, cy, r = x0 + 34, (y0 + y1) // 2, 17
    for k in range(12):
        a = k * math.pi / 6
        d.regular_polygon((cx + r * math.cos(a), cy + r * math.sin(a), 4), 5, fill=(250, 205, 40))
    sx, sy = x1 - 34, (y0 + y1) // 2
    d.ellipse([sx - 12, sy - 12, sx + 12, sy + 12], fill=(250, 205, 40))
    for k in range(8):
        a = k * math.pi / 4
        d.line([(sx + 14 * math.cos(a), sy + 14 * math.sin(a)),
                (sx + 20 * math.cos(a), sy + 20 * math.sin(a))], fill=(250, 205, 40), width=2)
    mid = (y0 + y1) // 2
    # cracked link line: the bloc frays
    d.line([(cx + 24, mid), (cx + 48, mid - 4)], fill=(255, 255, 255), width=3)
    d.line([(sx - 48, mid + 4), (sx - 24, mid)], fill=(255, 255, 255), width=3)
    d.line([(cx + 52, mid - 10), (cx + 58, mid + 6)], fill=(255, 120, 90), width=2)
    d.text((cx + 28, mid - 20), "MERCOSUR CLASH", font=F(SANS_B, 9), fill=(255, 255, 255))


def scene_rocket(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(14, 18, 38))
    for i in range(8):
        sx = x0 + 10 + (i * 37) % (x1 - x0 - 20)
        sy = y0 + 6 + (i * 13) % 20
        d.ellipse([sx - 1, sy - 1, sx + 1, sy + 1], fill=(200, 210, 235))
    # rocket body
    rx = x0 + 52
    d.polygon([(rx - 8, y1 - 18), (rx - 8, y0 + 16), (rx, y0 + 4), (rx + 8, y0 + 16), (rx + 8, y1 - 18)],
              fill=(225, 228, 235))
    d.rectangle([rx - 8, y0 + 20, rx + 8, y0 + 26], fill=(178, 32, 40))
    d.polygon([(rx - 8, y1 - 18), (rx - 16, y1 - 6), (rx - 8, y1 - 6)], fill=(160, 168, 182))
    d.polygon([(rx + 8, y1 - 18), (rx + 16, y1 - 6), (rx + 8, y1 - 6)], fill=(160, 168, 182))
    # exhaust
    d.polygon([(rx - 6, y1 - 6), (rx, y1 + 2), (rx + 6, y1 - 6)], fill=(255, 150, 40))
    d.text((x0 + 74, y0 + 8), "15:54 UTC", font=F(DEJA_B, 14), fill=(255, 255, 255))
    d.text((x0 + 74, y0 + 27), "ONEWEB 21 · TODAY", font=F(SANS_B, 8), fill=(190, 205, 235))


def scene_virus(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(250, 246, 236), outline=RULE)
    # virus particles
    for cx, cy, r in ((x0 + 34, (y0 + y1) // 2, 15), (x0 + 66, y0 + 14, 9), (x0 + 64, y1 - 14, 8)):
        for k in range(8):
            a = k * math.pi / 4
            d.line([(cx + r * math.cos(a), cy + r * math.sin(a)),
                    (cx + (r + 6) * math.cos(a), cy + (r + 6) * math.sin(a))], fill=RED, width=2)
            d.ellipse([cx + (r + 6) * math.cos(a) - 2, cy + (r + 6) * math.sin(a) - 2,
                       cx + (r + 6) * math.cos(a) + 2, cy + (r + 6) * math.sin(a) + 2], fill=RED)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(230, 110, 110))
        d.ellipse([cx - 4, cy - 4, cx + 3, cy + 3], fill=(200, 60, 60))
    d.text((x0 + 100, y0 + 8), "SINCE 1991", font=F(DEJA_B, 13), fill=RED)
    d.text((x0 + 100, y0 + 27), "HIGHEST IN 34 YEARS", font=F(SANS_B, 8), fill=GREY)


def scene_boat(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(36, 58, 88))
    # sea + waves
    d.rectangle([x0, y1 - 16, x1, y1], fill=(24, 46, 74))
    for i in range(5):
        wx = x0 + 8 + i * ((x1 - x0 - 16) // 4)
        d.arc([wx, y1 - 18, wx + 20, y1 - 6], 180, 360, fill=(110, 160, 200), width=2)
    # listing boat
    bx, by = x0 + 30, y1 - 22
    d.polygon([(bx, by), (bx + 96, by - 8), (bx + 86, by + 8), (bx + 14, by + 8)], fill=(150, 96, 52))
    d.line([(bx + 48, by - 4), (bx + 52, by - 26)], fill=(210, 200, 180), width=2)
    d.polygon([(bx + 52, by - 26), (bx + 70, by - 12), (bx + 53, by - 10)], fill=(230, 225, 215))
    # life ring
    lx, ly = x1 - 30, y1 - 12
    d.ellipse([lx - 7, ly - 7, lx + 7, ly + 7], outline=(240, 120, 40), width=3)
    d.text((x0 + 40, y0 + 6), "WATER CANNON", font=F(DEJA_B, 14), fill=(255, 255, 255))
    d.text((x0 + 40, y0 + 24), "SOUTH CHINA SEA", font=F(SANS_B, 8), fill=(180, 205, 230))


def scene_retreat(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(16, 66, 52))
    # two flags on poles
    for i, fx in enumerate((x0 + 30, x0 + 86)):
        d.line([(fx, y0 + 8), (fx, y1 - 8)], fill=(220, 220, 225), width=2)
        if i == 0:  # Singapore-ish: red over white
            d.rectangle([fx, y0 + 8, fx + 26, y0 + 16], fill=(220, 50, 50))
            d.rectangle([fx, y0 + 16, fx + 26, y0 + 24], fill=(245, 245, 245))
        else:       # Malaysia-ish: stripes + blue canton
            for r in range(4):
                d.rectangle([fx, y0 + 8 + r * 4, fx + 26, y0 + 12 + r * 4],
                            fill=(220, 50, 50) if r % 2 == 0 else (245, 245, 245))
            d.rectangle([fx, y0 + 8, fx + 12, y0 + 16], fill=(20, 40, 120))
    # strait line below
    d.line([(x0 + 16, y1 - 12), (x1 - 16, y1 - 12)], fill=(120, 190, 230), width=3)
    d.text((x0 + 120, y0 + 8), "BOUNDARY", font=F(SANS_B, 10), fill=(255, 255, 255))
    d.text((x0 + 120, y0 + 22), "DEAL IN IPOH", font=F(SANS_B, 9), fill=(190, 235, 205))


def scene_flood(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(58, 66, 72))
    for i in range(9):
        rx = x0 + 12 + i * ((x1 - x0 - 24) // 8)
        d.line([(rx, y0 + 4), (rx - 5, y0 + 18)], fill=(170, 190, 220), width=2)
    wy = y1 - 12
    for i in range(3):
        tx = x0 + 16 + i * ((x1 - x0 - 40) // 3)
        d.polygon([(tx, wy), (tx + 18, wy - 18), (tx + 36, wy)], fill=(214, 196, 150))
    d.rectangle([x0, wy, x1, y1], fill=(70, 110, 150))
    d.rectangle([x0 + 28, y0, x0 + 146, y0 + 14], fill=RED)
    d.text((x0 + 33, y0 + 3), "52 FLIGHTS CUT", font=F(SANS_B, 8), fill=(255, 255, 255))


def scene_grid(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(16, 22, 44))
    # dark skyline, a few lit windows
    for i, (bx, bh) in enumerate(((x0 + 8, 20), (x0 + 34, 27), (x0 + 62, 16))):
        d.rectangle([bx, y1 - bh, bx + 20, y1], fill=(30, 38, 66))
        for r in range(3):
            for c in range(2):
                if (i + r + c) % 3 == 0:
                    d.rectangle([bx + 4 + c * 9, y1 - bh + 5 + r * 7,
                                 bx + 8 + c * 9, y1 - bh + 9 + r * 7], fill=(240, 200, 90))
    # transmission pylon
    px = x0 + 128
    d.line([(px - 15, y1), (px, y0 + 8)], fill=(200, 208, 224), width=2)
    d.line([(px + 15, y1), (px, y0 + 8)], fill=(200, 208, 224), width=2)
    d.line([(px - 19, y0 + 16), (px + 19, y0 + 16)], fill=(200, 208, 224), width=2)
    d.line([(px - 14, y0 + 27), (px + 14, y0 + 27)], fill=(200, 208, 224), width=2)
    d.line([(px - 9, y1 - 12), (px + 9, y1 - 23)], fill=(200, 208, 224), width=1)
    d.line([(px + 9, y1 - 12), (px - 9, y1 - 23)], fill=(200, 208, 224), width=1)
    # lightning bolt
    bx = x0 + 162
    d.polygon([(bx + 8, y0 + 6), (bx - 4, y0 + 26), (bx + 3, y0 + 26),
               (bx - 6, y1 - 4), (bx + 10, y0 + 20), (bx + 3, y0 + 20)],
              fill=(250, 204, 60))
    # banner clears the number chip at top-left
    d.rectangle([x0 + 26, y0, x0 + 118, y0 + 14], fill=RED)
    d.text((x0 + 31, y0 + 3), "ALL-DAY CUTS", font=F(SANS_B, 8), fill=(255, 255, 255))


def scene_forum(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(16, 34, 74))
    # conference hall: roof line + columns
    d.rectangle([x0 + 10, y0 + 18, x1 - 10, y0 + 24], fill=(232, 224, 200))
    for i in range(5):
        cx = x0 + 18 + i * ((x1 - x0 - 44) // 4)
        d.rectangle([cx, y0 + 24, cx + 7, y1 - 12], fill=(232, 224, 200))
    d.rectangle([x0 + 10, y1 - 12, x1 - 10, y1 - 6], fill=(232, 224, 200))
    # flags between columns (Qatar maroon + white, UN blue, gold)
    for i, fx in enumerate((x0 + 34, x0 + 82, x0 + 130)):
        d.rectangle([fx, y0 + 28, fx + 18, y0 + 36],
                    fill=((128, 32, 48), (90, 140, 210), (250, 205, 40))[i])
    d.rectangle([x0 + 26, y0, x0 + 110, y0 + 14], fill=RED)
    d.text((x0 + 31, y0 + 3), "DOHA DAY 2", font=F(SANS_B, 8), fill=(255, 255, 255))


def scene_plane(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(24, 34, 58))
    # runway
    d.rectangle([x0, y1 - 12, x1, y1], fill=(52, 52, 60))
    for i in range(5):
        rx = x0 + 14 + i * ((x1 - x0 - 28) // 4)
        d.rectangle([rx, y1 - 7, rx + 14, y1 - 5], fill=(235, 220, 160))
    # parked airliner, side view facing right
    fy = y1 - 30
    d.polygon([(x0 + 18, fy), (x0 + 130, fy - 2), (x0 + 156, fy + 2),
               (x0 + 150, fy + 10), (x0 + 30, fy + 10)], fill=(225, 228, 235))
    d.polygon([(x0 + 18, fy), (x0 + 8, fy - 16), (x0 + 24, fy - 14)], fill=(178, 32, 40))
    d.polygon([(x0 + 84, fy + 8), (x0 + 104, fy + 20), (x0 + 116, fy + 20),
               (x0 + 102, fy + 8)], fill=(160, 168, 182))
    for i in range(6):
        wx = x0 + 44 + i * 14
        d.rectangle([wx, fy + 2, wx + 7, fy + 6], fill=(90, 130, 190))
    d.line([(x0 + 44, fy + 10), (x0 + 44, fy + 18)], fill=(200, 205, 215), width=2)
    d.line([(x0 + 120, fy + 10), (x0 + 120, fy + 18)], fill=(200, 205, 215), width=2)
    d.ellipse([x0 + 40, fy + 17, x0 + 48, fy + 25], fill=(15, 15, 18))
    d.ellipse([x0 + 116, fy + 17, x0 + 124, fy + 25], fill=(15, 15, 18))
    # grounded marker: red X over the nose
    d.line([(x0 + 138, fy - 8), (x0 + 156, fy + 10)], fill=(255, 90, 80), width=3)
    d.line([(x0 + 156, fy - 8), (x0 + 138, fy + 10)], fill=(255, 90, 80), width=3)
    d.rectangle([x0 + 26, y0, x0 + 104, y0 + 14], fill=RED)
    d.text((x0 + 31, y0 + 3), "6-DAY HALT", font=F(SANS_B, 8), fill=(255, 255, 255))


def scene_dam(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(16, 22, 44))
    # dam wall across the middle, piers below the crest
    dy = y0 + 26
    d.rectangle([x0 + 8, dy, x1 - 8, dy + 7], fill=(150, 150, 158))
    for i in range(5):
        px = x0 + 16 + i * ((x1 - x0 - 40) // 4)
        d.rectangle([px, dy + 7, px + 7, y1 - 8], fill=(120, 120, 130))
    # reservoir water under the wall
    d.rectangle([x0 + 8, y1 - 8, x1 - 8, y1], fill=(30, 72, 110))
    for i in range(4):
        wx = x0 + 20 + i * ((x1 - x0 - 50) // 3)
        d.arc([wx, y1 - 9, wx + 16, y1 - 2], 180, 360, fill=(120, 170, 210), width=1)
    # incoming streaks from the top right
    for i, (sx, sy) in enumerate(((x1 - 30, y0 + 4), (x1 - 58, y0 + 2), (x1 - 84, y0 + 6))):
        d.line([(sx, sy), (sx - 16, sy + 12)], fill=(255, 170, 80), width=2)
        d.ellipse([sx - 19, sy + 11, sx - 14, sy + 16], fill=(255, 220, 140))
    # impact flash on the crest
    fx, fy = x0 + 66, dy + 2
    for k in range(8):
        a = k * math.pi / 4
        d.line([(fx, fy), (fx + 11 * math.cos(a), fy + 11 * math.sin(a))],
               fill=(255, 200, 80), width=2)
    d.ellipse([fx - 4, fy - 4, fx + 4, fy + 4], fill=(255, 240, 190))
    # banner clears the number chip at top-left; width follows the text
    bt = "12 KILLED · DAM ROAD SHUT"
    bw = d.textlength(bt, font=F(SANS_B, 9)) + 12
    d.rectangle([x0 + 26, y0, x0 + 26 + bw, y0 + 14], fill=RED)
    d.text((x0 + 32, y0 + 3), bt, font=F(SANS_B, 9), fill=(255, 255, 255))


def scene_coin(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(24, 34, 58))
    # falling price line, left high to right low, with arrow head
    pts = [(x0 + 14, y0 + 14), (x0 + 52, y0 + 20), (x0 + 84, y0 + 30),
           (x0 + 118, y0 + 36), (x0 + 150, y1 - 10)]
    d.line(pts, fill=(255, 90, 80), width=3)
    d.polygon([(x0 + 150, y1 - 10), (x0 + 138, y1 - 12), (x0 + 146, y1 - 20)],
              fill=(255, 90, 80))
    for px, py in pts:
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(255, 90, 80))
    # gold coin with a B, bottom left
    cx, cy, r = x0 + 34, y1 - 18, 13
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(250, 205, 40),
              outline=(200, 160, 20), width=2)
    d.text((cx - 5, cy - 8), "B", font=F(DEJA_B, 15), fill=(120, 90, 10))
    d.text((x0 + 54, y1 - 24), "-25% THIS WEEK", font=F(SANS_B, 9), fill=(255, 255, 255))
    d.rectangle([x0 + 26, y0, x0 + 116, y0 + 14], fill=RED)
    d.text((x0 + 31, y0 + 3), "$43,164", font=F(SANS_B, 8), fill=(255, 255, 255))


def scene_strike(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(74, 68, 58))
    # Andean ridge behind the highway
    d.polygon([(x0, y0 + 26), (x0 + 46, y0 + 10), (x0 + 92, y0 + 26)], fill=(96, 84, 66))
    d.polygon([(x0 + 80, y0 + 26), (x0 + 130, y0 + 6), (x0 + 180, y0 + 26)], fill=(108, 94, 74))
    d.polygon([(x0 + 120, y0 + 14), (x0 + 130, y0 + 6), (x0 + 140, y0 + 14)], fill=(230, 225, 215))
    # highway across the lower third
    d.rectangle([x0, y1 - 18, x1, y1], fill=(52, 52, 60))
    for i in range(5):
        rx = x0 + 12 + i * ((x1 - x0 - 24) // 4)
        d.rectangle([rx, y1 - 10, rx + 16, y1 - 8], fill=(235, 220, 160))
    # two parked trucks blockading the road, facing each other
    for tx, cab in ((x0 + 22, 1), (x1 - 78, -1)):
        ty = y1 - 32
        d.rectangle([tx, ty, tx + 42, ty + 14], fill=(200, 120, 40))
        if cab > 0:
            d.rectangle([tx + 42, ty + 4, tx + 56, ty + 14], fill=(170, 100, 34))
            d.rectangle([tx + 46, ty + 6, tx + 52, ty + 10], fill=(90, 130, 190))
        else:
            d.rectangle([tx - 14, ty + 4, tx, ty + 14], fill=(170, 100, 34))
            d.rectangle([tx - 10, ty + 6, tx - 4, ty + 10], fill=(90, 130, 190))
        for wx in (tx + 8, tx + 32):
            d.ellipse([wx - 4, ty + 13, wx + 4, ty + 21], fill=(15, 15, 18))
    # striped barrier between the trucks
    bx = (x0 + x1) // 2 - 16
    d.rectangle([bx, y1 - 26, bx + 32, y1 - 20], fill=(240, 120, 40))
    for i in range(3):
        sx = bx + 4 + i * 10
        d.line([(sx, y1 - 20), (sx + 6, y1 - 26)], fill=(255, 255, 255), width=2)
    d.line([(bx + 4, y1 - 20), (bx + 4, y1 - 12)], fill=(200, 205, 215), width=2)
    d.line([(bx + 28, y1 - 20), (bx + 28, y1 - 12)], fill=(200, 205, 215), width=2)
    # banner clears the number chip at top-left; width follows the text
    bt = "DAY 7 STRIKE"
    bw = d.textlength(bt, font=F(SANS_B, 9)) + 12
    d.rectangle([x0 + 26, y0, x0 + 26 + bw, y0 + 14], fill=RED)
    d.text((x0 + 32, y0 + 3), bt, font=F(SANS_B, 9), fill=(255, 255, 255))


def scene_bars(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(24, 34, 58))
    # rising casualty bars, the last one red; axis along the bottom
    base = y1 - 8
    d.line([(x0 + 14, base), (x1 - 14, base)], fill=(200, 208, 224), width=2)
    for i, h in enumerate((10, 17, 24, 31)):
        bx = x0 + 30 + i * 34
        fill = (255, 90, 80) if i == 3 else (150, 170, 210)
        d.rectangle([bx, base - h, bx + 22, base], fill=fill)
    # banner clears the number chip at top-left; width follows the text
    bt = "$1.8B HIDDEN DEBT"
    bw = d.textlength(bt, font=F(SANS_B, 9)) + 12
    d.rectangle([x0 + 26, y0, x0 + 26 + bw, y0 + 14], fill=RED)
    d.text((x0 + 32, y0 + 3), bt, font=F(SANS_B, 9), fill=(255, 255, 255))


def scene_race(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(28, 34, 54))
    # track with red-white kerb along the bottom
    d.rectangle([x0, y1 - 14, x1, y1], fill=(52, 52, 60))
    for i in range(9):
        kx = x0 + i * ((x1 - x0) // 9)
        d.rectangle([kx, y1 - 6, kx + (x1 - x0) // 18, y1], fill=(215, 50, 50))
        d.rectangle([kx + (x1 - x0) // 18, y1 - 6, kx + (x1 - x0) // 9, y1], fill=(240, 240, 240))
    # F1 car silhouette, side view facing right
    cy = y1 - 22
    d.polygon([(x0 + 16, cy), (x0 + 52, cy - 2), (x0 + 74, cy - 9), (x0 + 98, cy - 9),
               (x0 + 122, cy - 3), (x0 + 146, cy - 2), (x0 + 150, cy + 3), (x0 + 18, cy + 4)],
              fill=(200, 40, 48))
    d.polygon([(x0 + 16, cy), (x0 + 10, cy - 13), (x0 + 26, cy - 12), (x0 + 30, cy - 1)],
              fill=(200, 40, 48))  # rear wing
    d.polygon([(x0 + 142, cy - 2), (x0 + 158, cy + 1), (x0 + 158, cy + 5), (x0 + 144, cy + 4)],
              fill=(160, 30, 38))  # front wing
    for wx in (x0 + 34, x0 + 128):
        d.ellipse([wx - 7, cy + 1, wx + 7, cy + 15], fill=(12, 12, 14))
        d.ellipse([wx - 3, cy + 5, wx + 3, cy + 11], fill=(120, 124, 132))
    # chequered flag top right
    fx, fy = x1 - 44, y0 + 4
    d.line([(fx, fy), (fx, fy + 26)], fill=(230, 230, 235), width=2)
    for r in range(3):
        for c in range(4):
            fill = (20, 20, 24) if (r + c) % 2 == 0 else (245, 245, 245)
            d.rectangle([fx + 2 + c * 9, fy + r * 8, fx + 11 + c * 9, fy + 8 + r * 8], fill=fill)
    # banner clears the number chip at top-left; width follows the text
    bt = "HADJAR ON POLE"
    bw = d.textlength(bt, font=F(SANS_B, 9)) + 12
    d.rectangle([x0 + 26, y0, x0 + 26 + bw, y0 + 14], fill=RED)
    d.text((x0 + 32, y0 + 3), bt, font=F(SANS_B, 9), fill=(255, 255, 255))


def scene_shark(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(36, 72, 110))
    # sea surface with wave crests
    d.rectangle([x0, y1 - 16, x1, y1], fill=(24, 54, 88))
    for i in range(5):
        wx = x0 + 8 + i * ((x1 - x0 - 16) // 4)
        d.arc([wx, y1 - 20, wx + 22, y1 - 8], 180, 360, fill=(140, 185, 220), width=2)
    # shark fin cutting the surface, left of centre
    fx = x0 + 62
    d.polygon([(fx - 16, y1 - 14), (fx, y1 - 38), (fx + 14, y1 - 14)], fill=(60, 68, 78))
    d.polygon([(fx - 16, y1 - 14), (fx, y1 - 38), (fx - 2, y1 - 14)], fill=(84, 94, 106))
    # wake behind the fin
    d.arc([fx - 34, y1 - 18, fx + 6, y1 - 8], 180, 360, fill=(170, 200, 230), width=2)
    # empty surfboard bobbing right of centre
    bx = x0 + 118
    d.polygon([(bx, y1 - 16), (bx + 52, y1 - 20), (bx + 58, y1 - 15), (bx + 6, y1 - 11)],
              fill=(235, 220, 160))
    d.line([(bx + 26, y1 - 18), (bx + 26, y1 - 12)], fill=(200, 60, 50), width=2)
    # banner clears the number chip at top-left; width follows the text
    bt = "SURFER MISSING"
    bw = d.textlength(bt, font=F(SANS_B, 9)) + 12
    d.rectangle([x0 + 26, y0, x0 + 26 + bw, y0 + 14], fill=RED)
    d.text((x0 + 32, y0 + 3), bt, font=F(SANS_B, 9), fill=(255, 255, 255))


SCENES = {
    "jet": scene_jet, "mine": scene_mine, "ballot": scene_ballot,
    "gavel": scene_gavel, "tower": scene_tower, "explosion": scene_explosion,
    "tunnel": scene_tunnel, "handshake": scene_handshake, "rocket": scene_rocket,
    "virus": scene_virus, "boat": scene_boat, "retreat": scene_retreat,
    "flood": scene_flood, "grid": scene_grid, "forum": scene_forum,
    "plane": scene_plane, "coin": scene_coin, "dam": scene_dam,
    "strike": scene_strike, "bars": scene_bars, "race": scene_race,
    "shark": scene_shark,
}


# ---------------------------------------------------------------- panels
def panel(d, box, n, kicker, headline, summary, why, source, badge_label, scene, big=False):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(255, 255, 255), outline=RULE, width=1)
    sh = 80 if big else 48
    SCENES[scene](d, (x0 + 1, y0 + 1, x1 - 1, y0 + sh))
    num_chip(d, x0 + 15, y0 + 15, n)
    ty = y0 + sh + 4
    d.text((x0 + 8, ty), kicker, font=F(SANS_B, 10), fill=RED)
    ty += 13
    hf = F(SERIF_B, 18 if big else 14.5)
    for line in wrap(d, headline, hf, x1 - x0 - 14)[:2]:
        d.text((x0 + 8, ty), line, font=hf, fill=INK)
        ty += 20 if big else 16
    sf = F(SANS, 11.5 if big else 10.5)
    for line in wrap(d, summary, sf, x1 - x0 - 14)[:2]:
        d.text((x0 + 8, ty), line, font=sf, fill=(52, 52, 60))
        ty += 13
    if why:
        for line in wrap(d, "WHY IT MATTERS: " + why, F(SANS_I, 10), x1 - x0 - 14)[:1]:
            d.text((x0 + 8, ty), line, font=F(SANS_I, 10), fill=(80, 80, 90))
            ty += 13
    d.text((x0 + 8, y1 - 15), "SOURCE: " + source, font=F(SANS, 9), fill=GREY)
    bw = d.textlength(badge_label, font=F(SANS_B, 10)) + 12
    badge(d, x1 - bw - 6, y1 - 20, badge_label)


# ---------------------------------------------------------------- map
# crude continent blobs in a 300x150 box, pins at (lon, lat)-ish positions
CONTINENTS = [
    [(8, 30), (46, 18), (78, 26), (84, 48), (66, 66), (50, 62), (40, 84), (30, 70), (16, 54)],
    [(52, 84), (66, 78), (76, 96), (68, 124), (58, 118), (52, 100)],
    [(138, 30), (158, 22), (172, 30), (168, 46), (152, 50), (142, 44)],
    [(146, 56), (172, 52), (186, 74), (176, 104), (160, 100), (150, 78)],
    [(178, 24), (232, 16), (268, 30), (260, 56), (236, 74), (214, 66), (196, 78), (184, 52)],
    [(238, 96), (268, 92), (278, 110), (258, 122), (240, 112)],
]
PINS = {  # story number -> (x, y) inside map box
    1: (212, 56),   # Reko Diq, Balochistan
    2: (142, 66),   # Banjul, The Gambia
    # 3 is Bitcoin, a global markets story: no pin (see map title)
    4: (58, 44),    # Washington DC
    5: (192, 60),   # Abu Dhabi
    6: (146, 34),   # London (UK spy chief)
    7: (202, 66),   # Doha, Qatar
    8: (138, 62),   # Dakar, Senegal
    9: (252, 66),   # South China Sea
    10: (262, 44),  # Seoul, South Korea
    11: (60, 108),  # La Paz, Bolivia
    12: (268, 116), # Narooma, NSW, Australia
    13: (34, 46),   # Vandenberg, California
}


def world_map(d, box):
    x0, y0, x1, y1 = box
    d.text((x0, y0), "WHERE IT HAPPENED — PINS 1-13 · 3 GLOBAL", font=F(SANS_B, 10), fill=INK)
    my = y0 + 16
    sc = (x1 - x0) / 300.0
    for poly in CONTINENTS:
        pts = [(x0 + px * sc, my + py) for px, py in poly]
        d.polygon(pts, fill=(196, 200, 172), outline=(150, 152, 130))
    for n, (px, py) in PINS.items():
        cx, cy = x0 + px * sc, my + py
        d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=RED)
        f = F(DEJA_B, 9)
        t = str(n)
        tw = d.textlength(t, font=f)
        d.text((cx - tw / 2, cy - 6), t, font=f, fill=(255, 255, 255))


# ---------------------------------------------------------------- compose
def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 16  # margin
    total_stories = len(LEADS) + len(PANELS) + len(BRIEFS)
    regions = {}
    sources = set()
    for s in LEADS:
        regions[s[7]] = regions.get(s[7], 0) + 1
        sources.add(s[4])
    for s in PANELS:
        regions[s[6]] = regions.get(s[6], 0) + 1
        sources.add(s[3])
    for s in BRIEFS:
        regions[s[3]] = regions.get(s[3], 0) + 1
        sources.add(s[2])

    # top strip
    d.rectangle([0, 0, W, 24], fill=NAVY)
    d.text((M, 5), "THE WORLD IN ONE DAY", font=F(SANS_B, 13), fill=(255, 255, 255))
    strip = (f"{total_stories} STORIES · {len(regions)} REGIONS · {len(sources)} SOURCES · "
             f"EVERY ONE FIRST REPORTED SUN 6 DEC 2026")
    d.text((W - M - d.textlength(strip, font=F(SANS_B, 11)), 6), strip,
           font=F(SANS_B, 11), fill=(255, 255, 255))

    # masthead
    mast = "Sunday 6 December 2026"
    mf = F(SERIF_B, 58)
    d.text(((W - d.textlength(mast, font=mf)) / 2, 28), mast, font=mf, fill=INK)
    stand = ("Reko Diq siege ends with eight hostages dead, The Gambia "
             "counts its votes, Bitcoin slides to $43,000, Hadjar on pole in Abu Dhabi.")
    d.text(((W - d.textlength(stand, font=F(SERIF, 15))) / 2, 94), stand,
           font=F(SERIF, 15), fill=(60, 60, 68))

    # numbers strip
    ny = 118
    nw = (W - 2 * M) // 6
    for i, (big, small) in enumerate(NUMBERS):
        bx = M + i * nw
        d.rectangle([bx + 2, ny, bx + nw - 2, ny + 50], outline=RULE, fill=CREAM)
        d.text((bx + 10, ny + 5), big, font=F(DEJA_B, 23), fill=RED)
        d.text((bx + 10, ny + 34), small, font=F(SANS, 10), fill=GREY)

    # region chips
    cy = ny + 58
    chip_colors = [(16, 34, 74), (178, 32, 40), (28, 122, 54), (154, 92, 16),
                   (110, 52, 140), (16, 110, 120), (120, 60, 30), (60, 90, 160), (90, 90, 90),
                   (140, 40, 90), (40, 100, 60), (170, 100, 20)]
    items = sorted(regions.items(), key=lambda kv: -kv[1])
    cw = (W - 2 * M) // len(items)
    for i, (name, cnt) in enumerate(items):
        bx = M + i * cw
        d.rectangle([bx + 1, cy, bx + cw - 1, cy + 19], fill=chip_colors[i % len(chip_colors)])
        t = f"{name} {cnt}"
        d.text((bx + (cw - d.textlength(t, font=F(SANS_B, 10))) / 2, cy + 4), t,
               font=F(SANS_B, 10), fill=(255, 255, 255))

    # timeline
    ty = cy + 25
    d.rectangle([M, ty, W - M, ty + 19], fill=(238, 232, 216))
    d.text((M + 6, ty + 4), "THE DAY IN UTC", font=F(SANS_B, 11), fill=RED)
    tx = M + 118
    for t, what in TIMELINE:
        seg = f"{t} {what}"
        d.text((tx, ty + 4), seg, font=F(SANS, 10), fill=INK)
        tx += d.textlength(seg, font=F(SANS, 10)) + 10

    # leads
    ly = ty + 25
    lw = (W - 2 * M - 12) // 3
    for i, s in enumerate(LEADS):
        bx = M + i * (lw + 6)
        panel(d, (bx, ly, bx + lw, ly + 192), i + 1, s[0], s[1], s[2], s[3], s[4], s[5], s[6], big=True)

    # panel rows
    py = ly + 198
    pw = (W - 2 * M - 24) // 5
    for row in range(2):
        for col in range(5):
            s = PANELS[row * 5 + col]
            bx = M + col * (pw + 6)
            panel(d, (bx, py, bx + pw, py + 142), 4 + row * 5 + col,
                  s[0], s[1], s[2], None, s[3], s[4], s[5])
        py += 148

    # map + briefs
    by = py + 2
    world_map(d, (M, by, M + 270, by + 190))
    bx0 = M + 282
    d.text((bx0, by), f"ALSO ON SUNDAY 6 DECEMBER — {len(BRIEFS)} MORE STORIES",
           font=F(SANS_B, 12), fill=INK)
    cols = 3
    per = (len(BRIEFS) + cols - 1) // cols
    colw = (W - M - bx0) // cols
    bf = F(SANS, 9.5)
    for i, (place, text, src, _reg) in enumerate(BRIEFS):
        c, r = divmod(i, per)
        x = bx0 + c * colw
        y = by + 20 + r * 13.5
        line = f"{14 + i}. {place} — {text} — {src}"
        if d.textlength(line, font=bf) > colw - 6:
            line = f"{14 + i}. {place} — {text}"
        d.text((x, y), line, font=bf, fill=(40, 40, 48))

    # date check footer
    dy = by + 184
    d.rectangle([M, dy, W - M, dy + 74], outline=RED, width=2, fill=(252, 244, 238))
    d.text((M + 8, dy + 4), "DATE CHECK — THESE ARE NOT 6 DECEMBER, SO THEY ARE LEFT OUT",
           font=F(SANS_B, 11), fill=RED)
    per_col = (len(EXCLUDED) + 2) // 3
    for i, e in enumerate(EXCLUDED):
        c, r = divmod(i, per_col)
        x = M + 10 + c * ((W - 2 * M) // 3)
        d.text((x, dy + 20 + r * 11), "× " + e, font=F(SANS, 9), fill=(90, 40, 40))

    # legend + colophon
    gy = dy + 80
    d.text((M, gy), "HOW SURE: OFFICIAL = an authority's own word · CONFIRMED = wire or two sources · "
                    "REPORTED = one named outlet · CLAIM = one side's account · ONGOING = still unfolding",
           font=F(SANS, 9.5), fill=GREY)
    d.text((M, gy + 13), "Every story here happened or was first reported on Sunday 6 December 2026. "
                         "Sources are named on each story. Scenes are original drawings, not photographs.",
           font=F(SANS_I, 10), fill=(70, 70, 78))
    foot = f"THE WORLD IN ONE DAY · SUN 6 DEC 2026 · {total_stories} STORIES · {len(regions)} REGIONS"
    d.text(((W - d.textlength(foot, font=F(SANS_B, 10))) / 2, gy + 27), foot,
           font=F(SANS_B, 10), fill=NAVY)

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, "PNG", optimize=True)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
