#!/usr/bin/env python3
"""Берёт 3 последних поста канала (без ответов на свои посты) с публичной страницы t.me/s/<канал>
и записывает их номера в src/data/telegram.json. Запускается автоматически раз в день (GitHub Actions).
Если страница недоступна или формат изменился — ничего не меняет."""
import json, re, sys, urllib.request, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "src" / "data" / "telegram.json"
data = json.loads(DATA.read_text(encoding="utf-8"))
ch = data["channel"]

try:
    req = urllib.request.Request(f"https://t.me/s/{ch}", headers={"User-Agent": "Mozilla/5.0"})
    page = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")
except Exception as e:
    print("Не удалось открыть канал:", e); sys.exit(0)

posts = []
for chunk in page.split('data-post="' + ch + '/')[1:]:
    m = re.match(r"(\d+)\"", chunk)
    if not m:
        continue
    body = chunk.split('data-post="', 1)[0]
    if "tgme_widget_message_reply" in body:
        continue
    posts.append(int(m.group(1)))

posts = sorted(set(posts), reverse=True)[:3]
if len(posts) < 1:
    print("Посты не найдены, оставляю как было"); sys.exit(0)
if posts == data.get("posts"):
    print("Без изменений"); sys.exit(0)
data["posts"] = posts
data["updated"] = datetime.date.today().isoformat()
DATA.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("Обновлено:", posts)
