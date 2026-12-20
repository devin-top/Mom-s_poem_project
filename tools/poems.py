"""Чтение произведений из content/poems: общая часть сборщика и генератора сайта."""
import json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
POEMS = ROOT / 'content' / 'poems'


def read_poem(f):
    _, head, body = f.read_text(encoding='utf-8').split('---\n', 2)
    p = {k: json.loads(v) for k, v in (l.split(': ', 1) for l in head.strip().split('\n'))}
    p['text'] = body.strip('\n')
    return p


def read_poems(folder=POEMS, validate=None):
    """Возвращает {id: произведение}; id берётся из заголовка файла, а не из его имени."""
    poems = {}
    for f in sorted(folder.glob('*.md')):
        try:
            p = read_poem(f)
            if not isinstance(p['id'], str) or not p['id'].strip():
                raise ValueError('id должен быть непустой строкой')
            if validate is not None:
                validate(p)
        except (ValueError, KeyError) as error:
            print(f'Предупреждение: пропущен файл {f}: {error}', file=sys.stderr)
            continue
        poems[p['id']] = p
    return poems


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
