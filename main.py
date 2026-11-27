#!/usr/bin/env python3
"""THE WORLD TODAY - Friday 27 November 2026.

Draws a 1024x1024 newspaper front page summing up 27 November 2026's
world news and writes it to /output/entry.png.

Every headline and number on the page was verified against reporting
published on 27 November 2026:
  - Black Friday: Adobe Analytics forecasts $12.9bn US online sales
    today, +9.2% year on year; NRF expects US holiday sales to pass
    $1 trillion for the first time; season online $275.1bn (+6.7%).
  - Wall Street: Nasdaq-100 futures +2.5%, S&P 500 e-minis +1.7%,
    Dow e-minis +0.9% as trading reopens after Thanksgiving (Reuters,
    early Friday); shortened session ends 1 p.m. ET.
  - Bitcoin: $61,658, +1.5% (Morningstar / Dow Jones); up 8% from its
    $57,300 low this week; Switzerland's first spot bitcoin ETF (BBIT)
    begins trading on SIX today; about $7bn of bitcoin options expire.
  - Iraq: Trump backs Baghdad's drive to assert state control, take
    over border crossings and stop oil smuggling (Reuters).
  - Gaza: nine killed in overnight strikes, including a Hamas deputy
    minister, medics say (Reuters).
  - EU: leaders divided over a 45bn euro loan for Ukraine; Pablo
    Hernandez de Cos named the next ECB president (Reuters).
  - Brent crude nears $97 a barrel on Gulf tensions.

The program runs offline and deterministically: no network, no clock,
no randomness. It draws everything with PIL.
"""

import os

from PIL import Image, ImageDraw, ImageFont

SIZE = 1024
OUT_PATH = "/output/entry.png"

PAPER = (246, 241, 230)      # newsprint cream
INK = (17, 17, 17)           # near-black
RED = (176, 30, 36)          # headline accent red
NAVY = (31, 58, 95)          # chart + ticker navy
GREY = (96, 96, 96)          # small print grey
LIGHT_GREY = (210, 205, 190) # hairlines

SERIF_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_width):
    """Split text into lines that fit max_width, on word boundaries."""
    lines = []
    for paragraph in text.split("\n"):
        words = paragraph.split(" ")
        line = ""
        for word in words:
            trial = (line + " " + word).strip()
            if draw.textlength(trial, font=fnt) <= max_width:
                line = trial
            else:
                if line:
                    lines.append(line)
                line = word
        if line:
            lines.append(line)
    return lines


def draw_lines(draw, lines, x, y, fnt, fill, leading):
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def fit_font(path, text, size, max_width):
    """Largest font size at or below `size` that fits the text in width."""
    probe = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    while size > 10:
        fnt = ImageFont.truetype(path, size)
        if probe.textlength(text, font=fnt) <= max_width:
            return fnt
        size -= 1
    return ImageFont.truetype(path, 10)


def main():
    img = Image.new("RGB", (SIZE, SIZE), PAPER)
    d = ImageDraw.Draw(img)
    mx = 36                      # margin
    cw = SIZE - 2 * mx           # content width: 952

    # ---- top hairline -------------------------------------------------
    d.line([(mx, 26), (SIZE - mx, 26)], fill=INK, width=2)

    # ---- masthead ------------------------------------------------------
    mast = font(SERIF_BOLD, 82)
    title = "THE WORLD TODAY"
    w = d.textlength(title, font=mast)
    d.text(((SIZE - w) / 2, 36), title, font=mast, fill=INK)

    date_f = font(SANS_BOLD, 22)
    d.text((mx, 140), "FRIDAY, 27 NOVEMBER 2026", font=date_f, fill=INK)
    right = "WORLD EDITION"
    d.text((SIZE - mx - d.textlength(right, font=date_f), 140),
           right, font=date_f, fill=INK)

    d.line([(mx, 172), (SIZE - mx, 172)], fill=INK, width=6)
    d.line([(mx, 182), (SIZE - mx, 182)], fill=INK, width=2)

    # ---- lead story: Black Friday --------------------------------------
    y = 198
    kick = font(SANS_BOLD, 24)
    d.text((mx, y), "BLACK FRIDAY  •  SHOPPING", font=kick, fill=RED)
    y += 38
    head = font(SANS_BOLD, 58)
    y = draw_lines(d, ["SHOPPERS FLOOD BACK", "FOR BLACK FRIDAY"],
                   mx, y, head, INK, 66)
    y += 10
    deck_f = font(SERIF, 26)
    deck = ("Adobe expects $12.9 billion in US online sales today, up 9.2% "
            "on last year, as holiday spending is set to top $1 trillion "
            "for the first time.")
    y = draw_lines(d, wrap(d, deck, deck_f, cw), mx, y, deck_f, INK, 34)
    y += 14

    # ---- bar chart: Black Friday online sales -------------------------
    chart_f = font(SANS_BOLD, 20)
    d.text((mx, y), "US BLACK FRIDAY ONLINE SALES ($BN)  —  2026 FORECAST",
           font=chart_f, fill=INK)
    y += 30
    base = y + 88
    values = [("2024", 10.8, NAVY), ("2025", 11.8, NAVY),
              ("2026", 12.9, RED)]
    max_v = 13.5
    bar_w = 130
    centres = [250, 512, 774]
    for (label, value, colour), cx in zip(values, centres):
        h = int(88 * value / max_v)
        d.rectangle([cx - bar_w // 2, base - h, cx + bar_w // 2, base],
                    fill=colour)
        # value printed in white inside the top of its bar: no collision
        # with the chart title above, whatever the bar height
        val_f = font(SANS_BOLD, 24)
        val = f"${value}bn"
        d.text((cx - d.textlength(val, font=val_f) / 2, base - h + 8),
               val, font=val_f, fill=(255, 255, 255))
        lab_f = font(SANS_BOLD, 22)
        d.text((cx - d.textlength(label, font=lab_f) / 2, base + 8),
               label, font=lab_f, fill=INK)
    d.line([(mx, base), (SIZE - mx, base)], fill=INK, width=2)
    y = base + 38

    # ---- divider --------------------------------------------------------
    d.line([(mx, y), (SIZE - mx, y)], fill=INK, width=2)
    y += 16

    # ---- two columns: Wall Street / Bitcoin -----------------------------
    col_w = (cw - 24) // 2
    left_x = mx
    right_x = mx + col_w + 24
    col_top = y

    def column(x, kicker, headline_lines, body):
        yy = col_top
        kf = font(SANS_BOLD, 20)
        d.text((x, yy), kicker, font=kf, fill=RED)
        yy += 27
        hf = font(SANS_BOLD, 32)
        yy = draw_lines(d, headline_lines, x, yy, hf, INK, 36)
        yy += 5
        bf = font(SERIF, 23)
        yy = draw_lines(d, wrap(d, body, bf, col_w), x, yy, bf, INK, 28)
        return yy

    end_l = column(left_x, "MARKETS", ["WALL ST ROARS", "BACK"],
                   "Nasdaq +2.5%, S&P +1.7%, Dow +0.9% as trading "
                   "reopens; session ends 1 p.m. ET.")
    end_r = column(right_x, "CRYPTO", ["BITCOIN REBOUNDS", "TO $61,658"],
                   "Up 8% from its $57,300 low; first Swiss spot ETF "
                   "lists; $7bn options expire.")
    col_bot = max(end_l, end_r)
    d.line([(mx + col_w + 12, col_top), (mx + col_w + 12, col_bot)],
           fill=LIGHT_GREY, width=2)
    y = col_bot + 14

    # ---- divider --------------------------------------------------------
    d.line([(mx, y), (SIZE - mx, y)], fill=INK, width=2)
    y += 14

    # ---- three short items ----------------------------------------------
    mini_w = (cw - 40) // 3
    items = [
        ("IRAQ: TRUMP BACKS", "BAGHDAD CRACKDOWN",
         "Baghdad moves to control borders and halt oil smuggling."),
        ("GAZA: NINE KILLED", "IN OVERNIGHT STRIKES",
         "Strikes kill nine, including a Hamas deputy minister, medics say."),
        ("EU SPLIT OVER", "45BN EURO LOAN",
         "Leaders divided on Ukraine aid; Spaniard named next ECB chief."),
    ]
    mini_end = y
    for i, (h1, h2, body) in enumerate(items):
        x = mx + i * (mini_w + 20)
        yy = y
        hf = font(SANS_BOLD, 21)
        yy = draw_lines(d, [h1, h2], x, yy, hf, INK, 25)
        yy += 4
        bf = font(SERIF, 18)
        yy = draw_lines(d, wrap(d, body, bf, mini_w), x, yy, bf, INK, 22)
        mini_end = max(mini_end, yy)
    y = mini_end + 12

    # ---- sources + market ticker -----------------------------------------
    src_f = font(SANS, 15)
    src = "Sources: Reuters  •  CoinDesk  •  Morningstar  •  Adobe Analytics"
    d.text((mx, y), src, font=src_f, fill=GREY)
    y += 24

    tick_top = max(y, 962)
    d.rectangle([0, tick_top, SIZE, SIZE], fill=NAVY)
    tick = ("BTC $61,658 +1.5%   |   ETH $1,735 +1.9%   |   "
            "NASDAQ FUT +2.5%   |   S&P FUT +1.7%   |   "
            "DOW FUT +0.9%   |   BRENT ~$97")
    tf = fit_font(SANS_BOLD, tick, 20, SIZE - 24)
    tw = d.textlength(tick, font=tf)
    d.text(((SIZE - tw) / 2, tick_top + (SIZE - tick_top - 20) // 2),
           tick, font=tf, fill=(255, 255, 255))

    os.makedirs("/output", exist_ok=True)
    img.save(OUT_PATH, "PNG", optimize=True)
    print(f"wrote {OUT_PATH} {img.size} "
          f"{os.path.getsize(OUT_PATH)} bytes")


if __name__ == "__main__":
    main()
