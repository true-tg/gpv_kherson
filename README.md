# Черга відключень — Херсон

Односторінковий сайт: вводиш вулицю (і номер будинку) — отримуєш чергу.

## Як розмістити на GitHub Pages
1. Створіть репозиторій на github.com → завантажте всі файли цієї папки (`index.html`, `data.js`, `assets/`, `scripts/`).
2. Settings → Pages → Source: **Deploy from a branch** → гілка `main`, папка `/ (root)` → Save.
3. Через 1–2 хвилини сайт буде за адресою `https://<ваш-логін>.github.io/<назва-репо>/`.

## Як оновити дані
Замініть `scripts/gpv.xls` новим файлом і виконайте:
```
pip install xlrd pandas
python scripts/build_data.py
```
Файл `data.js` оновиться. Колонка «Час» не використовується.
