"""Чтение произведений из content/poems: общая часть сборщика и генератора сайта."""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
POEMS = ROOT / 'content' / 'poems'


def read_poem(f):
    _, head, body = f.read_text(encoding='utf-8').split('---\n', 2)
    p = {k: json.loads(v) for k, v in (l.split(': ', 1) for l in head.strip().split('\n'))}
    p['text'] = body.strip('\n')
    return p


def read_poems(folder=POEMS):
    """Возвращает {id: произведение}; id берётся из заголовка файла, а не из его имени."""
    return {p['id']: p for p in map(read_poem, sorted(folder.glob('*.md')))}


def poem_ids(folder=POEMS):
    """Возвращает (id сохранённых произведений, файлы без разборчивого заголовка) и не падает на черновиках.

    Для неразборчивого файла его id считается именем файла, чтобы запись о нём не пропала из раздела.
    """
    ids, bad = set(), []
    for f in sorted(folder.glob('*.md')):
        try:
            ids.add(read_poem(f)['id'])
        except (ValueError, KeyError):
            ids.add(f.stem)
            bad.append(f)
    return ids, bad
