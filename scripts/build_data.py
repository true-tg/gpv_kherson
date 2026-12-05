"""Перетворює gpv.xls у data.js для сайту.
Запуск:  pip install xlrd pandas  &&  python scripts/build_data.py
Колонка «Час» навмисно ігнорується."""
import re, json, os
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
df = pd.read_excel(os.path.join(HERE, "gpv.xls"), header=None)

PREFIXES = [  # район на початку кожного блоку (відкидаємо)
    "Херсон Дніпровський район, Склотара", "Херсон Житлоселеще, Дніпровський район",
    "Херсон Центр, Дніпровський район", "Херсон Центр, Забалка", "Херсон Північний район",
    "Херсон Дніпровський район", "Херсон Шуменський район", "Херсон район Автовокзалу",
    "Херсон 2 та 3 Таврійський", "Херсон 2 та 4 Таврійський", "Херсон Таврійський",
    "Херсон Житлоселеще", "Херсон Центр",
]
UP = "А-ЯІЇЄҐ"
def strip_prefix(t):
    t = t.strip()
    for p in PREFIXES:
        if t.startswith(p):
            return t[len(p):].strip(" ,")
    return t

def is_house(tok):
    s = re.sub(r"корп\.?|прим\.?|частини", "", tok)
    s = re.sub(r"\([^)]*\)", "", s)
    return bool(re.match(r"^\s*\d", s)) and not re.search(r"[А-Яа-яІіЇїЄєҐґ']{3,}", s)

def norm(name):
    n = name.lower().replace("’", "").replace("ʼ", "").replace("'", "")
    n = re.sub(r"(?<=[а-яіїєґ])\d+", "", n)       # Промислова1 -> промислова
    return re.sub(r"\s+", " ", n).strip()

RNG = re.compile(r"^(\d+)([А-ЯІЇЄҐа-яіїєґ]?)(?::\d+)?(?:/\d+)?(?:\s*-\s*(\d+)([А-ЯІЇЄҐа-яіїєґ]?))?")
def ranges(houses):
    out = []
    for t in houses:
        m = RNG.match(t.strip())
        if m:
            lo = int(m.group(1)); hi = int(m.group(3)) if m.group(3) else lo
            out.append([lo, hi, m.group(2).upper()])
    return out

queues, cur = {}, None
for _, r in df.iloc[3:26].iterrows():
    if isinstance(r[2], str) and r[2].strip() != "(*)":
        cur = r[2].strip()
    elif not isinstance(r[2], str) and pd.notna(r[2]):
        cur = str(r[2])
    if cur is None or not isinstance(r[3], str):
        continue
    text = strip_prefix(r[3])
    text = re.sub(r"\s*\([^)]*частини\)", "", text)          # (28/100 частини)
    text = re.sub(rf"(?<=\d) (?=[{UP}](?:-|,|;|$))", "", text)  # «1 Б» -> «1Б»
    # пропущена крапка з комою між «…12 Вулиця 5»
    text = re.sub(rf"(?<=\d)([{UP}]?) (?=[{UP}][а-яіїєґ])", r"\1; ", text)
    for seg in text.split(";"):
        street, houses = None, []
        def flush():
            if street:
                queues.setdefault(cur, {}).setdefault(norm(street), {"n": street, "h": [], "r": []})
                e = queues[cur][norm(street)]
                e["h"] += houses; e["r"] += ranges(houses)
        for tok in [x.strip() for x in seg.split(",") if x.strip()]:
            if is_house(tok) and street:
                houses.append(tok); continue
            m = re.match(r"^(.*?\S)\s+(\d[^\s]*(?:\s*-\s*\S+)?)$", tok)
            flush()
            if m and not re.search(r"[А-Яа-я]{3,}", m.group(2)):
                street, houses = m.group(1), [m.group(2)]
            else:
                street, houses = tok, []
        flush()

data = []
for q in sorted(queues, key=lambda x: [int(p) for p in x.split(".")]):
    for k, e in queues[q].items():
        data.append({"q": q, "s": e["n"].strip(), "k": k, "h": ", ".join(e["h"]), "r": e["r"]})

with open(os.path.join(HERE, "..", "data.js"), "w", encoding="utf-8") as f:
    f.write("window.GPV=" + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";")
print(len(data), "записів;", sorted({d["q"] for d in data}))
