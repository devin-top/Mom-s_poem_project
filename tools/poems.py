"""Чтение произведений из content/poems: общая часть сборщика и генератора сайта."""
import json, pathlib, sys

import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
POEMS = ROOT / 'content' / 'poems'


def read_poem(f):
    start, content = f.read_text(encoding='utf-8-sig').split('---\n', 1)
    head, boundary, body = content.partition('\n---\n')
    if start or not boundary:
        raise ValueError('неверные границы заголовка')
    try:
        p = {k: json.loads(v) for k, v in (l.split(': ', 1) for l in head.strip().split('\n'))}
    except ValueError as legacy_error:
        try:
            p = yaml.load(head, Loader=yaml.BaseLoader)
        except yaml.YAMLError as error:
            raise ValueError(f'неверный YAML: {error}') from error
        if not isinstance(p, dict) or not isinstance(p.get('title'), str):
            raise ValueError('в заголовке YAML отсутствует название') from legacy_error
    if f.stem.startswith('site-'):
        p.setdefault('id', f.stem)
    p['filename'] = f.name
    p['text'] = body.strip('\n')
    return p


def read_poems(folder=POEMS, validate=None):
    """Возвращает {id: произведение}; у новых записей редактора id берётся из имени файла."""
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
