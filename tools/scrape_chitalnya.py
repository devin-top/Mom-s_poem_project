#!/usr/bin/env python3
"""Сохраняет песни, декламации и видео автора с chitalnya.ru в content/songs/*.md.

Запуск: python3 tools/scrape_chitalnya.py [--audio]   (--audio скачивает mp3 в media/audio/)
"""
import html, json, pathlib, re, sys, time, urllib.request

USER = 'tatadavydova'
BASE = 'https://www.chitalnya.ru'
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'content' / 'songs'
AUDIO = ROOT / 'media' / 'audio'
SKIP = {'Понравившиеся произведения других авторов'}

TEXT = re.compile(r'<div id="mp_custom_\d+"></div>\s*<div class="clearfix"></div>(.*?)<div class="clearfix">', re.S)


def fetch(url, binary=False):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (family archive)'})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                data = r.read()
                time.sleep(1.0)
                return data if binary else data.decode('utf-8', 'replace')
        except Exception:
            time.sleep(5 * (attempt + 1))
    raise RuntimeError('не удалось скачать ' + url)


def clean(s):
    s = re.sub(r'<br\s*/?>', '\n', s)
    s = html.unescape(re.sub(r'<[^>]+>', '', s)).replace('\r', '').replace('\xa0', ' ')
    return '\n'.join(l.rstrip() for l in s.split('\n')).strip('\n')


def tube(wid):
    req = urllib.request.Request(f'{BASE}/scripts/ajax_add_tube.php', data=f'id={wid}'.encode(),
                                 headers={'User-Agent': 'Mozilla/5.0', 'X-Requested-With': 'XMLHttpRequest',
                                          'Referer': f'{BASE}/work/{wid}/'})
    with urllib.request.urlopen(req, timeout=60) as r:
        m = re.search(r'src="([^"]+)"', r.read().decode('utf-8', 'replace'))
    return m.group(1) if m else ''


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    page = fetch(f'{BASE}/users/{USER}/')
    parts = re.split(r'<h2>(.*?)</h2>', page)
    seen = set()
    sections = [(clean(a), b) for a, b in zip(parts[1::2], parts[2::2])]
    # «Недавно» дублирует остальные разделы, поэтому идёт последним
    sections.sort(key=lambda x: x[0] == 'Недавно')
    for section, body in sections:
        if section in SKIP:
            continue
        for wid, date in re.findall(r'href="/work/(\d+)/">.*?опубл\. (\d\d\.\d\d\.\d{4})', body, re.S):
            f = OUT / f'{wid}.md'
            if wid in seen:
                continue
            seen.add(wid)
            if f.exists() or (OUT / f'{wid}.skip').exists():
                continue
            w = fetch(f'{BASE}/work/{wid}/')
            audio = re.search(r'<source src="([^"]+\.mp3)"', w)
            video = tube(wid) if 'id="TubeAJ"' in w else ''
            if not audio and not video:
                (OUT / f'{wid}.skip').write_text('')
                continue
            title = clean(re.search(r'<h1>(.*?)</h1>', w, re.S).group(1))
            m = TEXT.search(re.sub(r'<script.*?</script>', '', w, flags=re.S))
            d, mth, y = date.split('.')
            meta = dict(id=wid, title=title, date=f'{y}-{mth}-{d}', section=section,
                        audio=BASE + audio.group(1) if audio else '', video=video, source=f'{BASE}/work/{wid}/')
            f.write_text('---\n' + ''.join(f'{k}: {json.dumps(v, ensure_ascii=False)}\n' for k, v in meta.items())
                         + '---\n' + (clean(m.group(1)) if m else '') + '\n', encoding='utf-8')
            print(section, '|', title, flush=True)
    if '--audio' in sys.argv:
        AUDIO.mkdir(parents=True, exist_ok=True)
        for f in sorted(OUT.glob('*.md')):
            url = re.search(r'^audio: "(.+)"$', f.read_text(encoding='utf-8'), re.M)
            dst = AUDIO / f'{f.stem}.mp3'
            if url and not dst.exists():
                dst.write_bytes(fetch(url.group(1), binary=True))
                print('mp3', f.stem, dst.stat().st_size, flush=True)


if __name__ == '__main__':
    main()
