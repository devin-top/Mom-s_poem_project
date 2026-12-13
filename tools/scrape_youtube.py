#!/usr/bin/env python3
"""Сохраняет список видео с YouTube-канала автора в content/videos.json. Запуск: python3 tools/scrape_youtube.py"""
import json, pathlib, re, urllib.request

CHANNEL = 'https://www.youtube.com/@TataDavydova'
OUT = pathlib.Path(__file__).resolve().parent.parent / 'content' / 'videos.json'


def videos(page):
    """Возвращает [{id, title}] в порядке канала (сначала новые) из текста страницы «Видео»."""
    data = json.loads(re.search(r'var ytInitialData = (\{.*?\});</script>', page, re.S).group(1))
    found = []

    def walk(x):
        if isinstance(x, dict):
            v = x.get('lockupViewModel')
            if v and v.get('contentType') == 'LOCKUP_CONTENT_TYPE_VIDEO':
                found.append(dict(id=v['contentId'], title=v['metadata']['lockupMetadataViewModel']['title']['content']))
            for y in x.values():
                walk(y)
        elif isinstance(x, list):
            for y in x:
                walk(y)
    walk(data)
    return found


def main():
    req = urllib.request.Request(CHANNEL + '/videos', headers={'User-Agent': 'Mozilla/5.0', 'Accept-Language': 'ru'})
    new = videos(urllib.request.urlopen(req, timeout=30).read().decode('utf-8'))
    if not new:
        raise SystemExit('на странице канала не нашлось видео, список не изменён')
    # видео, которых уже нет в начале списка канала, остаются в архиве
    old = json.loads(OUT.read_text(encoding='utf-8')) if OUT.exists() else []
    ids = {v['id'] for v in new}
    new += [v for v in old if v['id'] not in ids]
    OUT.write_text(json.dumps(new, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print('видео:', len(new))


if __name__ == '__main__':
    main()
