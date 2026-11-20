# Временные персонажи-«капли» в цветах бренда. Заменяются на настоящие из Figma.
import json, sys
from pathlib import Path
C = {"orange":"#FFA91E","olive":"#828F40","blue":"#7EBDD3","purple":"#8F4082","pink":"#FF7BC8","black":"#13171A"}
shapes = {
 "a": "M20 160 C10 90 40 20 105 18 C165 16 195 80 185 160 Z",
 "b": "M15 160 C25 110 30 45 90 30 C150 15 190 70 188 160 Z",
 "c": "M30 160 C5 100 55 10 120 25 C180 40 200 110 175 160 Z",
}
def open_eyes(fill_dark):
    return ('<ellipse cx="85" cy="78" rx="17" ry="13" fill="#fff"/><ellipse cx="122" cy="78" rx="17" ry="13" fill="#fff"/>'
            '<circle cx="91" cy="80" r="7" fill="#2C2825"/><circle cx="128" cy="80" r="7" fill="#2C2825"/>')
def sleepy(stroke):
    return (f'<path d="M72 82 q12 12 24 0" fill="none" stroke="{stroke}" stroke-width="6" stroke-linecap="round"/>'
            f'<path d="M110 82 q12 12 24 0" fill="none" stroke="{stroke}" stroke-width="6" stroke-linecap="round"/>')
plan = {"orange":("a","open"),"olive":("b","sleepy"),"blue":("c","open"),"purple":("a","sleepy"),"pink":("b","open"),"black":("c","sleepy")}
out = {}
for name,(s,e) in plan.items():
    eyes = open_eyes(None) if e=="open" else sleepy("#fff" if name in ("black","purple") else "#2C2825")
    out[name] = f'<svg viewBox="0 0 200 160" aria-hidden="true" focusable="false"><path d="{shapes[s]}" fill="{C[name]}"/>{eyes}</svg>'
# группа для обложки
g = []
for i,(name,x,y,sc) in enumerate([("blue",250,0,.95),("purple",320,0,1.05),("orange",95,0,1.35),("olive",0,0,1)]):
    s,e = plan[name]
    eyes = open_eyes(None) if e=="open" else sleepy("#fff" if name in ("black","purple") else "#2C2825")
    y = 262 - 160*sc
    g.append(f'<g transform="translate({x} {y}) scale({sc})"><path d="{shapes[s]}" fill="{C[name]}"/>{eyes}</g>')
out["group"] = '<svg viewBox="0 0 500 260" aria-hidden="true" focusable="false"><g transform="translate(0 0)">' + "".join(g) + '</g></svg>'
Path(sys.argv[1]).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
