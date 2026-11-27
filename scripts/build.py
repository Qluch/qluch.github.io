#!/usr/bin/env python3
"""Собирает HTML-страницы сайта Q+luch из src/ в корень репозитория.

Запуск:  python3 scripts/build.py            (для публикации)
         python3 scripts/build.py --preview  (ссылки вида page/index.html, для просмотра без сервера)

Страница = файл src/pages/*.html. Вверху — блок настроек:
<!--
title: Заголовок вкладки
description: Описание для поиска (1–2 предложения)
lang: ru | es | ca | en
out: help/index.html        (куда положить готовый файл)
nav: help                   (какой пункт меню подсветить)
-->
Дальше — HTML содержимого страницы. Внутри можно писать:
  {{link:help}}         ссылка на страницу (home, help, programs, materials, about, es, ca, en)
  {{root}}              путь к корню сайта (для картинок и css)
  {{char:orange}}       персонаж (orange, olive, blue, purple, pink, black, group)
  {{telegram_feed}}     последние посты из Telegram (src/data/telegram.json)
  {{contacts.bot}} и т.п. значения из src/data/site.json
"""
import json, re, sys, html
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
PREVIEW = "--preview" in sys.argv

site = json.loads((SRC / "data" / "site.json").read_text(encoding="utf-8"))
tg = json.loads((SRC / "data" / "telegram.json").read_text(encoding="utf-8"))
chars = json.loads((SRC / "data" / "characters.json").read_text(encoding="utf-8"))
layout = (SRC / "layout.html").read_text(encoding="utf-8")

PAGES = {  # ключ -> путь в корне сайта
    "home": "", "help": "help/", "programs": "programs/",
    "materials": "materials/", "about": "about/", "es": "es/", "ca": "ca/", "en": "en/",
}

# Переключатель языков: ключ страницы, подпись, код языка
LANGS = [("home", "RU", "ru"), ("es", "ES", "es"), ("ca", "CA", "ca"), ("en", "EN", "en")]
LANG_NAMES = {"ru": "Русский", "es": "Español", "ca": "Català", "en": "English"}
GLOBE = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true">'
         '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.7 3.8 5.7 3.8 9s-1.3 6.3-3.8 9'
         'c-2.5-2.7-3.8-5.7-3.8-9S9.5 5.7 12 3z"/></svg>')

UI = {
    "ru": {"skip": "К содержанию", "menu": "Меню", "nav": "Основное меню"},
    "es": {"skip": "Ir al contenido", "menu": "Menú", "nav": "Menú principal"},
    "ca": {"skip": "Vés al contingut", "menu": "Menú", "nav": "Menú principal"},
    "en": {"skip": "Skip to content", "menu": "Menu", "nav": "Main menu"},
}

NAV = {
    "ru": [("programs", "Встречи и программы"), ("materials", "Материалы"), ("about", "О нас и участие"), ("help", "Поддержка")],
    # на иностранных страницах меню ведёт по разделам этой же страницы
    "es": [("#actividades", "Qué hacemos"), ("#parejas", "Voluntariado"), ("#colabora", "Colabora")],
    "ca": [("#activitats", "Què fem"), ("#parelles", "Voluntariat"), ("#collabora", "Col·labora")],
    "en": [("#activities", "What we do"), ("#track-record", "Track record"), ("#contact", "Contact")],
}


def link(key, root):
    p = PAGES[key]
    if PREVIEW:
        p = p + "index.html"
    return root + p if p else (root if root else "./")


def telegram_feed():
    out = []
    for pid in tg.get("posts", [])[:3]:
        out.append(
            f'<div><script async src="https://telegram.org/js/telegram-widget.js?22" '
            f'data-telegram-post="{tg["channel"]}/{int(pid)}" data-width="100%" data-userpic="false"></script></div>'
        )
    return '<div class="tg-feed">' + "\n".join(out) + "</div>"


def render(text, root):
    text = re.sub(r"\{\{link:(\w+)\}\}", lambda m: link(m.group(1), root), text)
    text = re.sub(r"\{\{char:(\w+)\}\}", lambda m: chars[m.group(1)], text)
    text = text.replace("{{telegram_feed}}", telegram_feed())
    def val(m):
        cur = site
        for k in m.group(1).split("."):
            cur = cur[k]
        return str(cur)
    text = re.sub(r"\{\{([a-z_]+\.[a-z_.]+)\}\}", val, text)
    return text.replace("{{root}}", root)


def build_page(path):
    raw = path.read_text(encoding="utf-8")
    m = re.match(r"\s*<!--(.*?)-->\s*(.*)", raw, re.S)
    meta = dict(
        (k.strip(), v.strip())
        for k, v in (line.split(":", 1) for line in m.group(1).strip().splitlines() if ":" in line)
    )
    body = m.group(2)
    out = meta["out"]
    depth = out.count("/")
    root = "../" * depth
    if meta.get("absolute") == "yes":  # 404: открывается по любому адресу, пути от корня сайта
        root = "/"
    lang = meta.get("lang", "ru")

    nav_items = []
    for key, label in NAV[lang]:
        if key.startswith("#"):
            nav_items.append(f'<a href="{key}">{label}</a>')
            continue
        cur = ' aria-current="page"' if meta.get("nav") == key else ""
        nav_items.append(f'<a href="{{{{link:{key}}}}}"{cur}>{label}</a>')
    for key, label, code in LANGS:
        if code != lang:
            nav_items.append(f'<a class="lang" href="{{{{link:{key}}}}}" lang="{code}" hreflang="{code}">{label}</a>')
    # выпадающий выбор языка с глобусом (виден на телефоне рядом с кнопкой меню)
    cur_code = next(code for _, label, code in LANGS if code == lang)
    lang_links = "".join(
        f'<li><a href="{{{{link:{key}}}}}" lang="{code}" hreflang="{code}"'
        + (' aria-current="true"' if code == lang else "") + f'>{LANG_NAMES[code]}</a></li>'
        for key, _, code in LANGS
    )
    langmenu = (f'<details class="langs"><summary aria-label="Язык · Idioma · Llengua · Language">{GLOBE}'
                f'<span>{cur_code.upper()}</span></summary><ul>{lang_links}</ul></details>')
    alternates = "\n".join(
        f'<link rel="alternate" hreflang="{code}" href="{site["url"]}{PAGES[key]}">' for key, _, code in LANGS
    )

    page = layout
    page = page.replace("{{nav}}", "\n".join(nav_items))
    page = page.replace("{{langmenu}}", langmenu)
    page = page.replace("{{alternates}}", alternates)
    page = page.replace("{{site_url}}", site["url"])
    page = page.replace("{{logo_link}}", "{{link:home}}" if lang == "ru" else "{{link:" + meta.get("nav", lang) + "}}")
    page = page.replace("{{logo_small}}", "Ключ" if lang == "ru" else "")
    page = page.replace("{{content}}", body)
    page = page.replace("{{title}}", html.escape(meta["title"]))
    page = page.replace("{{description}}", html.escape(meta.get("description", "")))
    page = page.replace("{{lang}}", lang)
    for k, v in UI[lang].items():
        page = page.replace("{{t_" + k + "}}", v)
    page = page.replace("{{canonical}}", site["url"] + PAGES.get(meta.get("nav", "home"), ""))
    page = page.replace("{{footer}}", (SRC / f"footer.{lang}.html").read_text(encoding="utf-8"))
    page = page.replace("{{quick_exit}}", (SRC / "quick-exit.html").read_text(encoding="utf-8") if meta.get("quick_exit") == "yes" else "")
    page = render(page, root)

    dest = ROOT / out
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(page, encoding="utf-8")
    return out


if __name__ == "__main__":
    built = [build_page(p) for p in sorted((SRC / "pages").glob("*.html"))]
    # карта сайта для поисковиков
    urls = "\n".join(f"  <url><loc>{site['url']}{p}</loc></url>" for p in PAGES.values())
    (ROOT / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n',
        encoding="utf-8",
    )
    print("Собрано:", ", ".join(built), "(preview)" if PREVIEW else "")
