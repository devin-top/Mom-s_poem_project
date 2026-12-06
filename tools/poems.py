"""Чтение произведений из content/poems: общая часть сборщика и генератора сайта."""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
POEMS = ROOT / 'content' / 'poems'


def read_poems(folder=POEMS):
    """Возвращает {id: произведение}; id берётся из заголовка файла, а не из его имени."""
    poems = {}
    for f in sorted(folder.glob('*.md')):
        _, head, body = f.read_text(encoding='utf-8').split('---\n', 2)
        p = {k: json.loads(v) for k, v in (l.split(': ', 1) for l in head.strip().split('\n'))}
        p['text'] = body.strip('\n')
        poems[p['id']] = p
    return poems
