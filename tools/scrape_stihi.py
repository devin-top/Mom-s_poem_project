#!/usr/bin/env python3
"""Сохраняет произведения автора со stihi.ru в content/poems/*.md и content/books.json.

Запуск: python3 tools/scrape_stihi.py [--limit N] [--books 4,8,15]
Уже сохранённые произведения повторно не скачиваются.
"""
import argparse, html, json, pathlib, re, time, urllib.request

from poems import poem_ids, read_poem

AUTHOR = 'tatadavydova'
BASE = 'https://stihi.ru'
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'content'
SKIP_BOOKS = {'24'}  # «Понравившиеся произведения других авторов»

ITEM = re.compile(r'<a href="(/\d{4}/\d\d/\d\d/\d+)" class="poemlink">(.*?)</a>\s*<small>-\s*(.*?),\s*(\d\d)\.(\d\d)\.(\d{4}) (\d\d:\d\d)</small>')


def get(path):
    req = urllib.request.Request(BASE + path, headers={'User-Agent': 'Mozilla/5.0 (family archive)'})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                time.sleep(1.0)
                return r.read().decode('cp1251', 'replace')
        except Exception:
            time.sleep(5 * (attempt + 1))
    raise RuntimeError('не удалось скачать ' + path)


def clean(s):
    return html.unescape(re.sub(r'<[^>]+>', '', s)).replace('\r', '')


def items(page):
    return [dict(url=u, title=clean(t).strip(), rubric=r.strip(), date=f'{y}-{m}-{d}', time=tm)
            for u, t, r, d, m, y, tm in ITEM.findall(page)]


def listing(bid, first=None):
    """Все произведения раздела (или без раздела при bid=''), с учётом страниц по 50."""
    res, start = [], 0
    while True:
        q = (f'&s={start}' if start else '') + (f'&book={bid}' if bid else '')
        page = first if (first and not start) else get(f'/avtor/{AUTHOR}{q}')
        if bid:
            seg = page.split(f'<a name="{bid}">', 1)[-1].split('<div ID="bookheader">', 1)[0]
        else:
            seg = page.split('<div ID="bookheader">', 1)[0]
        res += items(seg)
        start += 50
        if f'&s={start}' not in seg:
            return res


def poem_text(page):
    m = re.search(r'<div class="text">(.*?)</div>', page, re.S)
    text = clean(m.group(1)) if m else ''
    lines = [l.rstrip().replace('\xa0', ' ') for l in text.split('\n')]
    return '\n'.join(lines).strip('\n')


def keep_local(index, old_index, have):
    """Оставляет в разделах произведения, которых нет на Стихи.ру (добавленные вручную или удалённые с сайта),
    на прежнем месте: сразу после того же соседа, что и раньше.

    index — разделы, собранные со Стихи.ру; old_index — прежний books.json; have — id сохранённых произведений.
    """
    placed = {i for b in index for i in b['poems']}
    by_id = {b['id']: b for b in index}
    for old in old_index:
        local = [i for i in old['poems'] if i not in placed and i in have]
        if not local:
            continue
        if old['id'] not in by_id:
            by_id[old['id']] = dict(id=old['id'], title=old['title'], poems=[])
            index.append(by_id[old['id']])
        new = by_id[old['id']]['poems']
        for i in local:
            k = old['poems'].index(i)
            before = next((x for x in reversed(old['poems'][:k]) if x in new), None)
            after = next((x for x in old['poems'][k + 1:] if x in new), None)
            if before is not None:
                new.insert(new.index(before) + 1, i)
            elif after is not None:
                new.insert(new.index(after), i)
            else:
                new.append(i)
            placed.add(i)


def keep_titles(index, old_index):
    """Оставляет разделам прежние названия и эпиграфы: их можно менять в редакторе сайта. Название со Стихи.ру получает только новый раздел."""
    old = {b['id']: b for b in old_index}
    for b in index:
        was = old.get(b['id'], b)
        b['title'] = was['title']
        if was.get('epigraph'):
            b['epigraph'] = was['epigraph']


def move_sections(index, old_index, folder):
    """Записывает новый раздел в файлы произведений, которые автор перенёс на Стихи.ру в другой сборник.

    index — разделы, собранные со Стихи.ру; old_index — прежний books.json. Возвращает id перенесённых.
    Раздел, выбранный в редакторе сайта, сохраняется, пока произведение не перенесено на Стихи.ру.
    """
    old = {i: b['id'] for b in old_index for i in b['poems']}
    moves = {i: b['id'] for b in index for i in b['poems'] if old.get(i, b['id']) != b['id']}
    moved = []
    for f in sorted(folder.glob('*.md')) if moves else []:
        try:
            pid = read_poem(f)['id']
        except (ValueError, KeyError):
            continue
        if pid not in moves:
            continue
        text = f.read_text(encoding='utf-8-sig')
        end = text.index('\n---\n', 4)
        pad = re.match(r'---\n(?:[ \t]*\n)*([ \t]*)', text).group(1)
        line = f'{pad}book: {json.dumps(moves[pid])}'
        head, found = re.subn(rf'(?m)^{pad}book:.*$', line, text[:end], count=1)
        f.write_text(head + ('' if found else '\n' + line) + text[end:], encoding='utf-8')
        moved.append(pid)
    return moved


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--limit', type=int, default=0, help='не больше N произведений из каждого раздела')
    ap.add_argument('--books', default='', help='номера разделов через запятую (по умолчанию все)')
    a = ap.parse_args()
    only = set(filter(None, a.books.split(',')))

    main_page = get(f'/avtor/{AUTHOR}')
    about = re.search(r'<div ID="textlink">(.*?)</div>', main_page, re.S)
    books = [dict(id='0', title='Без раздела', poems=listing('', main_page))]
    for bid, title in re.findall(r'book=(\d+)#\d+">(.*?)</a>', main_page):
        if bid in SKIP_BOOKS:
            continue
        books.append(dict(id=bid, title=clean(title), poems=listing(bid)))

    (OUT / 'poems').mkdir(parents=True, exist_ok=True)
    index = []
    for b in books:
        index.append(dict(id=b['id'], title=b['title'], poems=[p['url'].strip('/').replace('/', '-') for p in b['poems']]))
        if only and b['id'] not in only:
            continue
        for p in b['poems'][:a.limit or None]:
            pid = p['url'].strip('/').replace('/', '-')
            f = OUT / 'poems' / f'{pid}.md'
            if f.exists():
                continue
            text = poem_text(get(p['url']))
            meta = dict(id=pid, title=p['title'], date=p['date'], time=p['time'], rubric=p['rubric'],
                        book=b['id'], source=BASE + p['url'])
            f.write_text('---\n' + ''.join(f'{k}: {json.dumps(v, ensure_ascii=False)}\n' for k, v in meta.items()) + '---\n' + text + '\n', encoding='utf-8')
            print(b['title'], '|', p['title'], flush=True)
    f = OUT / 'books.json'
    if f.exists():
        have, bad = poem_ids(OUT / 'poems')
        for b in bad:
            print('пропущен файл без заголовка:', b.name, flush=True)
        old_index = json.loads(f.read_text(encoding='utf-8'))
        for pid in move_sections(index, old_index, OUT / 'poems'):
            print('перенесено в другой раздел:', pid, flush=True)
        keep_local(index, old_index, have)
        keep_titles(index, old_index)
    (OUT / 'books.json').write_text(json.dumps(index, ensure_ascii=False, indent=1), encoding='utf-8')
    if about and not (OUT / 'about.txt').exists():  # текст «Об авторе» на сайте свой, обновление его не трогает
        (OUT / 'about.txt').write_text(clean(about.group(1)).strip() + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
