#!/usr/bin/env python3
"""Собирает картинки для карточек из персонажей макета (scripts/figma_chars.py).

Каждая картинка — небольшая SVG-сцена 800x400: фон из палитры, персонажи
выглядывают снизу, иногда реплики-облачка. Результат дописывается
в src/data/characters.json под ключами card_* и group, после чего
их можно вставлять на страницы как {{char:card_club}}.

Запуск: python3 scripts/make_cards.py && python3 scripts/build.py
"""
import json
from pathlib import Path

from figma_chars import CHARS

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "src" / "data" / "characters.json"

W, H = 800, 400
INK = "#2C2825"


def put(name, x, y, h, flip=False):
    """Персонаж высотой h, верхний левый угол рамки в (x, y)."""
    (bx, by, bw, bh), body = CHARS[name]
    s = h / bh
    w = bw * s
    if flip:
        t = f"translate({x + w:.1f} {y:.1f}) scale({-s:.4f} {s:.4f}) translate({-bx} {-by})"
    else:
        t = f"translate({x:.1f} {y:.1f}) scale({s:.4f}) translate({-bx} {-by})"
    return f'<g transform="{t}">{body}</g>'


def bubble(x, y, text, tail="left", fs=30, fill="#fff"):
    """Облачко-реплика. (x, y) — левый верхний угол."""
    w = int(len(text) * fs * 0.56 + fs * 1.3)
    h = int(fs * 2.0)
    r = h / 2
    if tail == "left":
        tp = f"M{x + 26} {y + h - 4} L{x + 14} {y + h + 22} L{x + 52} {y + h - 4}Z"
    else:
        tp = f"M{x + w - 52} {y + h - 4} L{x + w - 14} {y + h + 22} L{x + w - 26} {y + h - 4}Z"
    return (
        f'<g><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}"/>'
        f'<path d="{tp}" fill="{fill}"/>'
        f'<text x="{x + w / 2}" y="{y + h / 2 + fs * 0.36}" text-anchor="middle" '
        f'font-family="Onest, system-ui, sans-serif" font-weight="500" font-size="{fs}" fill="{INK}">{text}</text></g>'
    )


def star(cx, cy, r, fill="#FDD817"):
    pts = []
    for i in range(8):
        rr = r if i % 2 == 0 else r * 0.38
        a = i * 3.14159 / 4
        import math
        pts.append(f"{cx + rr * math.sin(a):.1f},{cy - rr * math.cos(a):.1f}")
    return f'<polygon points="{" ".join(pts)}" fill="{fill}"/>'


def heart(cx, cy, s, fill="#FF86C9"):
    return (f'<path transform="translate({cx} {cy}) scale({s})" '
            f'd="M0 12C-14 0-26-6-26-18C-26-28-18-34-10-34C-5-34-2-31 0-27C2-31 5-34 10-34C18-34 26-28 26-18C26-6 14 0 0 12Z" fill="{fill}"/>')


def scene(bg, *parts, label=""):
    return (f'<svg viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice" '
            f'xmlns="http://www.w3.org/2000/svg" aria-hidden="true" focusable="false">'
            f'<rect width="{W}" height="{H}" fill="{bg}"/>' + "".join(parts) + "</svg>")


CARDS = {
    # Разговорный клуб испанского: оливковый смотрит вправо, фиолетовый — влево,
    # жёлтый улыбается посередине
    "card_club": scene(
        "#7EBDD3",
        put("yellow", 285, 205, 300),
        put("olive", 60, 180, 330),
        put("purple", 545, 170, 340),
        bubble(40, 42, "¡Hola! ¿Qué tal?", "right"),
        bubble(560, 52, "¡Muy bien!", "left"),
    ),
    # Каталанский клуб: смотрят друг на друга
    "card_catala": scene(
        "#FDD817",
        put("purple", 170, 175, 340, flip=True),
        put("olive", 420, 180, 330, flip=True),
        bubble(90, 50, "Bon dia!", "right"),
        bubble(500, 50, "Com va?", "left"),
    ),
    # Языковые пары: оранжевый и розовый смотрят друг на друга
    "card_pairs": scene(
        "#828F40",
        put("orange", 130, 170, 360),
        put("pink", 400, 150, 380, flip=True),
        bubble(70, 48, "Привет!", "right"),
        bubble(500, 48, "¡Hola!", "left"),
    ),
    # Ридинг-группа: розовый и жёлтый читают книжку (как в макете)
    "card_reading": scene(
        "#D9C7FF",
        f'<g transform="translate(-160 -330) scale(0.62)">'
        + CHARS["yellow"][1] + CHARS["pink"][1] + CHARS["book"][1] + "</g>",
        star(640, 90, 26, "#fff"), star(700, 160, 14, "#fff"),
    ),
    # Группа поддержки: все вместе, рядом сердечко
    "card_support": scene(
        "#FFAACC",
        f'<g transform="translate(-110 -260) scale(0.6)">'
        + CHARS["blue"][1] + CHARS["purple"][1] + CHARS["orange"][1]
        + CHARS["olive"][1] + CHARS["black"][1] + "</g>",
        heart(650, 110, 1.6, "#fff"), heart(712, 58, 0.9, "#FF86C9"),
    ),
    # Поэтические вечера: ночь, звёзды, слушают с закрытыми глазами
    "card_poetry": scene(
        "#8F4082",
        star(90, 70, 22), star(180, 130, 12, "#fff"), star(640, 60, 18, "#fff"),
        star(720, 140, 26), star(400, 50, 12),
        '<circle cx="560" cy="110" r="38" fill="#FDD817"/><circle cx="578" cy="98" r="34" fill="#8F4082"/>',
        put("yellow", 80, 180, 280),
        put("blue", 330, 150, 300, flip=True),
        put("black", 540, 200, 260),
    ),
    # Лекции: доска и слушатели
    "card_lectures": scene(
        "#F7F2EE",
        '<rect x="230" y="34" width="340" height="190" rx="18" fill="#828F40"/>'
        '<rect x="262" y="70" width="180" height="16" rx="8" fill="#F7F2EE"/>'
        '<rect x="262" y="104" width="250" height="12" rx="6" fill="#F7F2EE" opacity=".7"/>'
        '<rect x="262" y="132" width="210" height="12" rx="6" fill="#F7F2EE" opacity=".7"/>'
        '<rect x="262" y="160" width="230" height="12" rx="6" fill="#F7F2EE" opacity=".7"/>'
        '<rect x="390" y="224" width="20" height="40" fill="#13171A"/>',
        put("orange", 40, 200, 260),
        put("purple", 250, 250, 230),
        put("olive", 500, 230, 240, flip=True),
    ),
}

# Обложка: группа персонажей из макета (слайд «место встречи?») с живыми глазами.
# Разметка для assets/js/eyes.js: у каждого персонажа <g class="ch">,
# глаза в <g class="eyes">, зрачки — class="pupil" с допустимым сдвигом data-rx/data-ry.
import re


def parts(name):
    return re.findall(r"<(?:path|ellipse|circle)[^>]*/>", CHARS[name][1])


def open_eye(cx, cy, rx, ry, pr, ink="#2C2825", white="white"):
    """Открытый глаз: белок и зрачок, который может двигаться внутри белка."""
    return (f'<g class="eye"><ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{white}"/>'
            f'<circle class="pupil" cx="{cx}" cy="{cy}" r="{pr}" fill="{ink}" '
            f'data-rx="{max(rx - pr - 2, 1):.1f}" data-ry="{max(ry - pr - 2, 1):.1f}"/></g>')


def lively(name, eyes_open, eyes_closed=None, extra_before="", extra_after=""):
    p = parts(name)
    body = p[0]
    out = f'<g class="ch" data-ch="{name}">{body}{extra_before}'
    if eyes_closed:  # спит: дужки, а открытые глаза спрятаны и появляются иногда
        out += f'<g class="eyes closed">{eyes_closed}</g><g class="eyes peek" style="opacity:0">{eyes_open}</g>'
    else:
        out += f'<g class="eyes">{eyes_open}</g>'
    return out + extra_after + "</g>"


pb = parts("blue"); pp = parts("purple"); po = parts("orange"); pl = parts("olive"); pk = parts("black")
GROUP_BODY = (
    lively("blue", open_eye(1163.5, 664, 15, 19, 8) + open_eye(1209.5, 664, 15, 19, 8),
           eyes_closed=pb[1] + pb[2])
    + lively("purple", open_eye(1232, 813.5, 13, 21.5, 7) + open_eye(1266, 813.5, 13, 21.5, 7),
             extra_before=pp[1])
    + lively("orange", open_eye(922.5, 631, 45.5, 34, 16.5, "#2A2A2A") + open_eye(1021, 631, 45.5, 34, 16.5, "#2A2A2A"))
    + lively("olive", open_eye(720.5, 867, 15.5, 25, 8.5, "#2A2A2A") + open_eye(761.5, 867, 15.5, 25, 8.5, "#2A2A2A"),
             extra_after=pl[5])
    + lively("black", open_eye(1059, 997, 15, 18, 8, "#13171A") + open_eye(1105, 997, 15, 18, 8, "#13171A"),
             eyes_closed=pk[1] + pk[2])
)
GROUP = ('<svg class="lively" viewBox="390 420 1200 660" xmlns="http://www.w3.org/2000/svg" '
         'aria-hidden="true" focusable="false">' + GROUP_BODY + "</svg>")

data = json.loads(OUT.read_text(encoding="utf-8"))
data.update(CARDS)
data["group"] = GROUP
OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
print("Готово:", ", ".join(list(CARDS) + ["group"]))
