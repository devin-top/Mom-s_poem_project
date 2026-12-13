#!/usr/bin/env python3
"""Переносит тексты электронных книг из media/books/*.epub в content/ebooks/*.json и собирает из них FB2.
Запуск: python3 tools/import_ebooks.py"""
import base64, html, json, pathlib, posixpath, re, urllib.parse, zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
BOOKS = [
    dict(slug='v-strane-poezii', title='В стране поэзии рифмуется с любовью', sub='Избранное', year=2015,
         publisher='Авторская книга', isbn='978-5-91945-876-0',
         buy='https://www.avito.ru/moskva/knigi_i_zhurnaly/horoshiy_podarok._kniga._poeziya._lirika_2707082757',
         about='В книгу вошли самые дорогие автору произведения, написанные за двадцать лет: весёлые детские стихи, '
               'пейзажная лирика, размышления об искусстве, любви, дружбе и преданности.'),
    dict(slug='kak-zhit-na-svete-bez-lyubvi', title='Как жить на свете без любви?', sub='Избранное', year=2016,
         publisher='Издательство Российского союза писателей', isbn='978-5-906868-92-3',
         buy='https://www.avito.ru/moskva/knigi_i_zhurnaly/horoshiy_podarok._kniga._poeziya._lirika._izbrannoe_2707107356',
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


def fb2(b, cover):
    """FB2 с названиями стихотворений в оглавлении и разбивкой на строфы (в файлах издательства их не было)."""
    x = html.escape
    out = [f'''<?xml version="1.0" encoding="UTF-8"?>
<FictionBook xmlns="http://www.gribuser.ru/xml/fictionbook/2.0" xmlns:l="http://www.w3.org/1999/xlink">
<description><title-info><genre>poetry</genre><author><first-name>Татьяна</first-name><last-name>Давыдова</last-name></author>
<book-title>{x(b["title"])}</book-title><annotation><p>{x(b["about"])}</p></annotation><date>{b["year"]}</date>
<coverpage><image l:href="#cover.jpg"/></coverpage><lang>ru</lang></title-info>
<document-info><author><first-name>Татьяна</first-name><last-name>Давыдова</last-name></author><date>{b["year"]}</date><id>{b["slug"]}</id><version>2.0</version></document-info>
<publish-info><book-name>{x(b["title"])}</book-name><publisher>{x(b["publisher"])}</publisher><year>{b["year"]}</year><isbn>{b["isbn"]}</isbn></publish-info></description>
<body><title><p>Татьяна Давыдова</p><p>{x(b["title"])}</p><p>{x(b["sub"])}</p></title>''']
    for p in b['poems']:
        out.append(f'<section><title><p>{x(p["title"])}</p></title>')
        if p['epi']:
            out.append('<epigraph>' + ''.join(f'<p>{x(l)}</p>' for l in p['epi'].split('\n')) + '</epigraph>')
        if p['sub']:
            out.append(f'<subtitle>{x(p["sub"])}</subtitle>')
        out.append('<poem>' + ''.join(
            '<stanza>' + ''.join(f'<v>{x(l)}</v>' for l in st.split('\n')) + '</stanza>' for st in p['text'].split('\n\n')) + '</poem>')
        if p['note']:
            out.append(''.join(f'<p>{x(l)}</p>' for l in p['note'].split('\n')))
        out.append('</section>')
    out.append(f'</body><binary id="cover.jpg" content-type="image/jpeg">{base64.b64encode(cover).decode()}</binary></FictionBook>\n')
    return '\n'.join(out)


def main():
    (ROOT / 'content' / 'ebooks').mkdir(exist_ok=True)
    for b in BOOKS:
        files = ROOT / 'media' / 'books'
        with zipfile.ZipFile(files / f'{b["slug"]}.epub') as z:
            b['poems'] = poems(z)
        (ROOT / 'content' / 'ebooks' / f'{b["slug"]}.json').write_text(
            json.dumps(b, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
        (files / f'{b["slug"]}.fb2').write_text(fb2(b, (files / f'{b["slug"]}.jpg').read_bytes()), encoding='utf-8')
        print(b['title'], len(b['poems']))


if __name__ == '__main__':
    main()
