#!/usr/bin/env python3
"""Переносит тексты электронных книг из media/books/*.epub в content/ebooks/*.json. Запуск: python3 tools/import_ebooks.py"""
import html, json, pathlib, posixpath, re, urllib.parse, zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
BOOKS = [
    dict(slug='v-strane-poezii', title='В стране поэзии рифмуется с любовью', sub='Избранное', year=2015,
         publisher='Авторская книга', isbn='978-5-91945-876-0',
         about='В книгу вошли самые дорогие автору произведения, написанные за двадцать лет: весёлые детские стихи, '
               'пейзажная лирика, размышления об искусстве, любви, дружбе и преданности.'),
    dict(slug='kak-zhit-na-svete-bez-lyubvi', title='Как жить на свете без любви?', sub='Избранное', year=2016,
         publisher='Издательство Российского союза писателей', isbn='978-5-906868-92-3',
         about='В книгу вошли философские размышления автора о жизни, любви, дружбе, искусстве.'),
]
# стили абзацев в вёрстке издательства: эпиграф, сноска, подзаголовок; оглавление и выходные данные пропускаем
KIND = {'x-------': 'epi', 'x------': 'note', 'x------------': 'sub'}
SKIP = {'x----------', 'x---------------', 'Zag-copy'}


def paragraphs(z):
    """Абзацы книги по порядку чтения: (стиль, начало стихотворения?, текст)."""
    opf = re.search(r'full-path="([^"]+)"', z.read('META-INF/container.xml').decode()).group(1)
    doc = z.read(opf).decode('utf-8')
    items = {}
    for tag in re.findall(r'<item\b[^>]*>', doc):
        items[re.search(r'\bid="([^"]+)"', tag).group(1)] = re.search(r'href="([^"]+)"', tag).group(1)
    for ref in re.findall(r'<itemref[^>]*idref="([^"]+)"', doc):
        page = z.read(posixpath.join(posixpath.dirname(opf), urllib.parse.unquote(items[ref]))).decode('utf-8')
        for attrs, inner in re.findall(r'<p\b([^>]*)>(.*?)</p>', page, re.S):
            cls = (re.search(r'class="([^"]*)"', attrs) or [''] * 2)[1].split(' ')[0]
            text = html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'<br\s*/?>', ' ', inner)))
            yield cls, 'toc_marker' in attrs, re.sub(r'\s+', ' ', text).strip()


def poems(z):
    out = []
    for cls, start, text in paragraphs(z):
        if start:
            out.append(dict(title=text, sub='', epi=[], text=[], note=[]))
        elif out and cls not in SKIP:
            kind = KIND.get(cls, 'text')
            if kind == 'sub':
                out[-1]['sub'] = text
            elif text or kind == 'text':
                out[-1][kind].append(text)
    for p in out:
        p['text'] = re.sub(r'\n{3,}', '\n\n', '\n'.join(p['text'])).strip('\n')
        p['epi'], p['note'] = '\n'.join(p['epi']), '\n'.join(p['note'])
    return out


def main():
    (ROOT / 'content' / 'ebooks').mkdir(exist_ok=True)
    for b in BOOKS:
        with zipfile.ZipFile(ROOT / 'media' / 'books' / f'{b["slug"]}.epub') as z:
            b['poems'] = poems(z)
        (ROOT / 'content' / 'ebooks' / f'{b["slug"]}.json').write_text(
            json.dumps(b, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
        print(b['title'], len(b['poems']))


if __name__ == '__main__':
    main()
