#!/usr/bin/env python3
"""Собирает статический сайт из content/ в _site/. Запуск: python3 tools/build.py"""
import datetime, html, json, pathlib, random, re, shutil, urllib.parse
from urllib.parse import quote

from poems import read_poem, read_poems

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / 'content', ROOT / '_site'
AUTHOR = 'Татьяна Давыдова'
FULL_AUTHOR = 'Татьяна Сергеевна Давыдова'
PUBLIC_SITE = 'https://devin-top.github.io/Mom-s_poem_project/'
CMS = 'https://app.pagescms.org/github/devin-top/Mom-s_poem_project/main/'
SITE_NAME = 'С душою от сердца. Творчество Татьяны Давыдовой'
SITE_DESCRIPTION = 'Стихотворения разных лет, проза, песни, видео и книги Татьяны Давыдовой.'
PAGES = []
TOOLS = ('<div class="tools"><button type="button" data-toggle="focus" hidden>Только текст</button><button type="button" data-toggle="mode" hidden></button>'
         '<button type="button" data-fs="-1" aria-label="Уменьшить шрифт">А−</button><button type="button" data-fs="1" aria-label="Увеличить шрифт">А+</button></div>')
SHARE = ('<p class="share" hidden><button type="button" class="btn ghost" data-share>Поделиться</button>'
         '<button type="button" class="btn ghost" data-fav aria-pressed="false">В избранное</button><span role="status"></span></p>')
STIHI_AUTHOR = 'https://stihi.ru/avtor/tatadavydova'
YOUTUBE = 'https://www.youtube.com/@TataDavydova'
THEME_BOOTSTRAP = '''<script>
(function () {
  var seasons = SEASON_KEYS;
  var root = document.documentElement;
  var season = seasons[Math.floor(((new Date().getMonth() + 1) % 12) / 3)];
  var choice;
  try { choice = localStorage.getItem('site-theme'); } catch (err) {}
  if (seasons.indexOf(choice) < 0) choice = 'auto';
  root.dataset.season = season;
  root.dataset.themeChoice = choice;
  root.dataset.theme = choice === 'auto' ? season : choice;
  var mode;
  try { mode = localStorage.getItem('site-mode'); if (sessionStorage.getItem('site-focus')) root.dataset.focus = ''; } catch (err) {}
  if (mode !== 'light' && mode !== 'dark') mode = window.matchMedia && matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
  root.dataset.mode = mode;
})();
</script>'''
MONTHS = 'января февраля марта апреля мая июня июля августа сентября октября ноября декабря'.split()
BOOK_LABELS = {
    '4': 'духовная лирика', '8': 'весна', '14': 'лето',
    '15': 'осень', '2': 'зима', '1': 'о любви',
    '5': 'гражданская лирика', '18': 'гражданская лирика', '12': 'родное',
    '10': 'размышления', '7': 'детям', '11': 'радостное', '9': 'память',
    '6': 'о стихах', '16': 'о сайте и его обитателях', '27': 'с улыбкой', '3': 'портреты',
    '17': 'загадочное', '21': 'разное', '22': 'разное', '20': 'Игра слов со смыслом',
    '26': 'проза', '23': 'проза', '25': 'проза', '0': 'недавно', '29': 'мысли',
}
ORDER = ['4', '6', '2', '8', '14', '15', '10', '5', '1', '12', '18', '11', '9', '7', '16', '3', '27', '17', '22', '21', '20', '29', '0', '26', '25', '23']
SEASONS = {'winter': ('2', 'зима'), 'spring': ('8', 'весна'), 'summer': ('14', 'лето'), 'autumn': ('15', 'осень')}
# порядок и названия групп на странице «Песни»
SONG_SECTIONS = [
    ('Песни на мои стихи', 'Песни на стихи Татьяны Давыдовой'),
    ('Песни на мои стихи в исполнении Ирины Алексеевой', 'Исполняет Ирина Алексеева'),
    ('Песни на мои стихи в исполнении Александра Речкина', 'Исполняет Александр Речкин'),
    ('Песни на мои стихи в исполнении Сергея Морозова', 'Исполняет Сергей Морозов'),
    ('Песни на мои стихи в исполнении Владимира Зачепы', 'Исполняет Владимир Зачепа'),
    ('Видео к песням на мои стихи', 'Видео'),
    ('Декламация', 'Декламация'),
    ('С душою от сердца', 'Стихи и музыка'),
]
e = html.escape


def metadata_line(meta):
    return f'<p class="meta">{meta}</p>'


def validate_poem(p):
    p.setdefault('time', '')
    p.setdefault('rubric', '')
    for field in ('title', 'date', 'time', 'rubric'):
        if not isinstance(p[field], str):
            raise ValueError(f'{field} должен быть строкой')
    if datetime.date.fromisoformat(p['date']).isoformat() != p['date']:
        raise ValueError('дата должна быть в формате ГГГГ-ММ-ДД')
    if not isinstance(p.get('source', ''), str):
        raise ValueError('source должен быть строкой')


def typo(s):
    """Среднее тире вместо дефиса или длинного тире между словами, в начале реплики и в конце строки; «ёлочки» вместо прямых кавычек. Исходные файлы не меняются."""
    s = re.sub(r'(?<=[^\s\-–—]) +[-–—](?: +(?=[^\s\-–—])| *$)', lambda m: '\u00a0–' + ' ' * m[0].endswith(' ') * (m.end() < len(s) and s[m.end()] != '\n'), s, flags=re.M)
    s = re.sub(r'^[-–—] +(?=[^\s\-–—])', '– ', s, flags=re.M)
    s = re.sub(r'(?<=[,.!?…])-(?= |$)', '–', s, flags=re.M).replace('—', '–')
    return re.sub(r'(?:^|(?<=[\s(\[«–-]))"(?=\S)', '«', s, flags=re.M).replace('"', '»')


def polish(p):
    p['title'], p['text'] = typo(p['title']), typo(p['text'])
    return p


def load():
    poems = read_poems(SRC / 'poems', validate_poem)
    for p in poems.values():
        polish(p)
    if not poems:
        raise ValueError(f'Нет произведений для публикации: {SRC / "poems"}')
    books = json.loads((SRC / 'books.json').read_text(encoding='utf-8'))
    sections = {b['id'] for b in books}
    previous = {pid: b['id'] for b in books for pid in b['poems']}
    assignments = {sid: [] for sid in sections}
    for p in sorted(poems.values(), key=lambda p: (p['date'], p['time']), reverse=True):
        sid = p.get('book')
        if not isinstance(sid, str) or sid not in sections:
            sid = previous.get(p['id'], '0')
        if sid in assignments:
            assignments[sid].append(p['id'])
    for b in books:
        selected = assignments[b['id']]
        selected_ids = set(selected)
        ordered = [pid for pid in b['poems'] if pid in selected_ids]
        ordered_ids = set(ordered)
        b['poems'] = [poems[pid] for pid in selected if pid not in ordered_ids]
        b['poems'].extend(poems[pid] for pid in ordered)
        b['kicker'] = BOOK_LABELS.get(b['id'], '')
        b['title'] = typo(b['title'].replace(' - проза', '').replace(' гр. л.', '').replace('Без раздела', 'Новое'))
    books = [b for b in books if b['poems']]
    books.sort(key=lambda b: ORDER.index(b['id']) if b['id'] in ORDER else 99)
    return poems, books


def load_songs():
    songs = []
    for f in sorted((SRC / 'songs').glob('*.md')):
        p = polish(read_poem(f))
        p['local'] = (ROOT / 'media' / 'audio' / f'{p["id"]}.mp3').exists()
        songs.append(p)
    return sorted(songs, key=lambda p: p['date'], reverse=True)


def search_index(poems, ebooks, songs):
    """Записи поиска: u — адрес на сайте, t — название, x — текст, k — подпись для книг и записей."""
    index = [dict(u=f'stihi/{p["id"]}/', t=p['title'], x=p['text']) for p in poems]
    index += [dict(u=f'knigi/{b["slug"]}/{i + 1}/', t=p['title'], x=p['text'], k=f'книга «{b["title"]}»')
              for b in ebooks for i, p in enumerate(b['poems'])]
    index += [dict(u=f'pesni/#s{s["id"]}', t=s['title'], x=s['text'], k='песни и прочее') for s in songs]
    return index


def song_audio(p, r):
    recording = re.fullmatch(r'/Mom-s_poem_project/(media/audio/(?:(?!\.{1,2}/)[^/]+/)*[^/]+\.mp3)',
                             p.get('recording') or '')
    if recording or p.get('audio'):
        src = r + recording[1] if recording else (f'{r}media/audio/{p["id"]}.mp3' if p['local'] else p['audio'])
        return f'<audio controls preload="none" src="{e(src)}"></audio>'
    return ''


def song_html(p, r):
    media = ''
    if p.get('video'):
        media += f'<div class="video"><iframe src="{e(p["video"])}" title="{e(p["title"])}" loading="lazy" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe></div>'
    media += song_audio(p, r)
    text = f'<details><summary>Текст</summary>{verse(p["text"])}</details>' if p['text'].strip() else ''
    return f'<article class="song" id="s{p["id"]}"><h3>{e(p["title"])}</h3>{media}{text}{metadata_line(date_ru(p["date"]))}</article>'


def date_ru(d):
    y, m, dd = d.split('-')
    return f'{int(dd)} {MONTHS[int(m) - 1]} {y}'


def match_lines(text):
    lines = (re.sub(r'[^а-я]', '', l.lower().replace('ё', 'е')) for l in text.split('\n'))
    return {l for l in lines if len(l) > 12}


def link_recordings(songs, works):
    """Находит для записей их стихотворения: по общим строкам текста, а если текста у записи нет — по названию в кавычках.
    Поле poem в записи (id произведения из архива) задаёт пару вручную.

    works — [(ключ, название, текст)]; возвращает {ключ: [записи]}.
    """
    title = lambda t: re.sub(r'[^а-я]', '', t.lower().replace('ё', 'е'))
    by_line, by_title, found = {}, {}, {}
    for key, name, text in works:
        by_title.setdefault(title(name), []).append(key)
        for l in match_lines(text):
            by_line.setdefault(l, []).append(key)
    for s in songs:
        lines = match_lines(s['text'])
        shared = {}
        for l in lines:
            for key in by_line.get(l, ()):
                shared[key] = shared.get(key, 0) + 1
        shared = {k: n for k, n in shared.items() if n >= 3 and n >= .6 * len(lines)}
        # из нескольких редакций стихотворения — самая близкая, отдельно в архиве и в каждой книге
        best = {}
        for k, n in shared.items():
            where = k.rsplit('/', 2)[0]
            best[where] = max(best.get(where, 0), n)
        keys = [k for k, n in shared.items() if n == best[k.rsplit('/', 2)[0]]]
        quoted = re.search(r'["«](.+?)["»]', s['title'])
        if not keys and quoted:
            keys = by_title.get(title(quoted[1]), [])
        if s.get('poem'):  # стихотворение указано в самой записи
            keys = [k for k in keys if not k.startswith('stihi/')] + [k for k, _, _ in works if k == f'stihi/{s["poem"]}/']
        for key in keys:
            found.setdefault(key, []).append(s)
    return found


def listen(records, r):
    items = ''
    for s in records:
        media = song_audio(s, r) or f'<a class="more" href="{r}pesni/#s{s["id"]}">Смотреть видео</a>'
        items += f'<div><p>{e(s["title"])}</p>{media}</div>'
    n = len(records)
    word = 'запись' if n % 10 == 1 and n % 100 != 11 else 'записи' if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14) else 'записей'
    return f'<details class="listen"><summary>Слушать: {n} {word}</summary>{items}</details>' if items else ''


def read_next(ps, i):
    """Три стихотворения того же раздела, по возможности той же рубрики; соседи уже есть в «предыдущее/следующее»."""
    p = ps[i]
    rest = [x for j, x in enumerate(ps) if abs(j - i) > 1]
    same = [x for x in rest if p['rubric'] not in ('', 'без рубрики') and x['rubric'] == p['rubric']]
    rnd = random.Random(p['id'])
    pick = rnd.sample(same, min(3, len(same)))
    rest = [x for x in rest if x not in pick]
    pick += rnd.sample(rest, min(3 - len(pick), len(rest)))
    if not pick:
        return ''
    lst = ''.join(f'<li><a href="../{x["id"]}/">{e(x["title"])}</a><time>{x["date"][:4]}</time></li>' for x in pick)
    return f'<aside class="next"><h2>Читать дальше</h2><ul class="rec list">{lst}</ul></aside>'


def actions(source=''):
    publication = stihi_publication(source)
    review = (f'<p class="review"><a href="https://stihi.ru/addrec.html?{"/".join(publication.groups())}" target="_blank" rel="noopener">'
              'Оставить отзыв на Стихи.ру</a></p>') if publication else ''
    return SHARE + review


def plural(n):
    if n % 10 == 1 and n % 100 != 11:
        return f'{n} произведение'
    if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14):
        return f'{n} произведения'
    return f'{n} произведений'


def archive_copy_author(text):
    sections = re.split(r'\n\s*\n', text.strip())
    if len(sections) == 3 and sections[1].lstrip().startswith('«'):
        byline = re.fullmatch(r'([^\n.]+)\. Цитата из статьи «[^\n]+»:', sections[0])
        if byline and sections[2].startswith(byline[1] + '. Цитата из статьи «'):
            return byline[1]
    return FULL_AUTHOR


YEAR_LINE = re.compile(r'(?:19|20)\d\d(?:, (?:19|20)\d\d)*\.?')


def verse(text, path='', source='', author=FULL_AUTHOR, shown_year=''):
    """shown_year — год, который страница и так показывает под текстом: такой же год последней строкой не выводится."""
    out = []
    for stanza in text.split('\n\n'):
        lines = [l for l in stanza.split('\n') if l.strip()]
        if lines:
            out.append(lines)
    if out and len(out[-1]) > 1 and YEAR_LINE.fullmatch(out[-1][-1].strip()):
        out.append([out[-1].pop()])
    if len(out) > 1 and len(out[-1]) == 1 and out[-1][0].strip().rstrip('.') == shown_year:
        out.pop()
    year = len(out) - 1 if len(out) > 1 and len(out[-1]) == 1 and YEAR_LINE.fullmatch(out[-1][0].strip()) else -1
    out = [f'<div class="st{" yr" * (i == year)}">' + ''.join(f'<span class="l">{e(l)}</span>' for l in st) + '</div>' for i, st in enumerate(out)]
    copy_attrs = ''
    if path:
        copy_attrs = f' data-path="{e(path)}" data-copy-url="{e(PUBLIC_SITE + path)}" data-copy-author="{e(author)}"'
        if stihi_publication(source):
            copy_attrs += f' data-copy-source="{e(source)}"'
    flow = ' flow' if any(len(l) > 90 for l in text.split('\n')) else ''
    return f'<div class="verse{flow}"{copy_attrs}>' + ''.join(out) + '</div>'


def stihi_publication(source):
    return re.fullmatch(r'https://stihi\.ru/([0-9]{4})/([0-9]{2})/([0-9]{2})/([0-9]{1,5})', source)


def publication_credit(source, fallback_year='', certificate=''):
    publication = stihi_publication(source)
    year = publication[1] if publication else fallback_year
    year_suffix = f', {year}' if year else ''
    credit = f'<p>© Copyright: <a href="{STIHI_AUTHOR}">{FULL_AUTHOR}</a>{year_suffix}</p>'
    if publication:
        yy, month, day, serial = publication.groups()
        number = f'1{yy[-2:]}{month}{day}{serial.zfill(5)}'
        credit += f'<p><a href="{e(source)}">Свидетельство о публикации №{number}</a></p>'
    elif re.fullmatch(r'[0-9]{12}', certificate):
        credit += f'<p>Свидетельство о публикации №{certificate}</p>'
    return f'<div class="publication">{credit}</div>'


def poem_credit(meta, source, fallback_year='', certificate=''):
    return ('<div class="poem-divider" aria-hidden="true"></div>'
            f'{metadata_line(meta)}{publication_credit(source, fallback_year, certificate)}')


def publication_key(poem):
    return tuple(' '.join(poem[k].casefold().split()) for k in ('title', 'text'))


def publication_index(poems):
    sources = {}
    for p in poems:
        source = p.get('source', '')
        if stihi_publication(source):
            sources.setdefault(publication_key(p), set()).add(source)
    return {k: next(iter(v)) for k, v in sources.items() if len(v) == 1}


def about_html(text, poems, r):
    """Абзацы страницы «Об авторе». Строки подряд идут одним абзацем, каждое предложение с новой строки; пустая строка начинает новый абзац. После строки из звёздочек до «+++» идёт стихотворение: его строки не склеиваются."""
    paras, cur, verse = [], '', False
    for line in text.split('\n'):
        line = line.strip()
        if line and not line.strip('*'):
            verse = True
            continue
        if verse and line and line != '+++':
            cur = f'{cur}\n{line}'.strip()
            continue
        verse = verse and line != '+++'
        if not line or line == '+++':
            if cur:
                paras.append(cur)
            cur = ''
            if line == '+++':
                paras.append(None)
            continue
        cur = f"{cur}{chr(10) if cur[-1:] in tuple('.!?»)') else ' '}{line}".strip()
    if cur:
        paras.append(cur)

    def link(m):
        pid = m.group(1).replace('/', '-')
        if pid in poems:
            return f'<a class="more" href="{r}stihi/{pid}/">«{e(poems[pid]["title"])}»</a>'
        return f'<a class="more" href="{m.group(0)}">{m.group(0)}</a>'
    return ''.join('<hr>' if x is None else '<p>' + re.sub(r'https?://stihi\.ru/(\d{4}/\d\d/\d\d/\d+)', link, e(x)).replace('\n', '<br>') + '</p>' for x in paras)


def excerpt(text, limit=200):
    """Первые строки произведения для описания страницы и карточки при пересылке ссылки."""
    full = ' / '.join(filter(None, (l.strip() for l in text.split('\n'))))
    if len(full) <= limit:
        return full
    cut = full[:limit - 1]
    for sep, least in ((' / ', limit // 2), (' ', 0)):
        if cut.rfind(sep) > least:
            return cut[:cut.rfind(sep)] + '…'
    return cut + '…'


def hero_image(season=''):
    season = season or list(SEASONS)[datetime.date.today().month % 12 // 3]
    return f'assets/img/hero{"" if season == "spring" else "-" + season}.jpg'


def page(path, title, body, cls='', desc=SITE_DESCRIPTION, image='', anywhere=False, edit=''):
    """anywhere — страница показывается по любому адресу (404): ссылки от корня сайта, в карту сайта не входит.
    edit — куда в редакторе ведёт ссылка «Редактор сайта» внизу этой страницы."""
    url = PUBLIC_SITE + path.removesuffix('index.html')
    if not anywhere:
        PAGES.append(url)
    depth = len(pathlib.PurePosixPath(path).parts) - 1
    r = urllib.parse.urlsplit(PUBLIC_SITE).path if anywhere else '../' * depth
    robots = '<meta name="robots" content="noindex">' if anywhere else ''
    nav = ''.join(f'<a href="{r}{h}">{t}</a>' for h, t in [('stihi/', 'Стихи'), ('knigi/', 'Книги'), ('pesni/', 'Песни'), ('video/', 'Видео'), ('poisk/', 'Поиск')])
    themes = ''.join(f'<option value="{season}">{label}</option>' for season, (_, label) in SEASONS.items())
    doc = f'''<!doctype html>
<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>{robots}
<meta name="description" content="{e(desc)}"><link rel="canonical" href="{e(url)}">
<meta property="og:type" content="{'website' if path == 'index.html' else 'article'}"><meta property="og:site_name" content="{e(SITE_NAME)}"><meta property="og:locale" content="ru_RU">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{e(url)}">
<meta property="og:image" content="{PUBLIC_SITE}{image or hero_image()}"><meta property="og:image:width" content="1536"><meta property="og:image:height" content="1024">
<meta name="twitter:card" content="summary_large_image">
{THEME_BOOTSTRAP.replace('SEASON_KEYS', json.dumps(list(SEASONS)))}
<link rel="icon" href="{r}assets/img/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{r}assets/style.css"></head>
<body class="{cls}" data-root="{r}">
<header class="top"><nav class="wrap bar"><a class="logo" href="{r}">{AUTHOR}</a><a href="{r}o-sebe/">Об авторе</a><div class="nav-links">{nav}</div></nav></header>
<main>{body}</main>
<button type="button" class="up" hidden>↑ Наверх</button>
<footer><div class="wrap"><p><a href="{r}izbrannoe/">Избранное</a></p><p class="theme-picker" hidden><label for="theme">Оформление:</label>
<select id="theme"><option value="auto">по времени года</option>{themes}</select><button type="button" data-toggle="mode" hidden></button></p>
<p>© {FULL_AUTHOR}. Все права на произведения принадлежат автору.</p>
<p class="cms"><a href="{CMS}{quote(edit)}" target="_blank" rel="nofollow noopener">Редактор сайта</a></p></div></footer>
<script src="{r}assets/site.js"></script></body></html>'''
    f = OUT / path
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(doc, encoding='utf-8')


def index_page(path, title, subtitle, groups):
    """Указатель: groups — [(название группы, [(произведение, подпись справа)])]."""
    toc = ''.join(f'<a class="chip" href="#g{i}">{e(name)} <b>{len(items)}</b></a>' for i, (name, items) in enumerate(groups))
    body = ''.join(
        f'<h2 id="g{i}">{e(name)}</h2><ul class="rec list">'
        + ''.join(f'<li><a href="../{p["id"]}/">{e(p["title"])}</a><time>{e(note)}</time></li>' for p, note in items) + '</ul>'
        for i, (name, items) in enumerate(groups))
    page(path, f'{title} – {AUTHOR}', f'''<section><div class="wrap narrow">
<p class="crumb"><a href="../">Все разделы</a></p>
{page_heading(title, subtitle)}<p class="chips">{toc}</p>{body}</div></section>''', desc=f'{title}: {subtitle}.')


def alphabet_key(title):
    return re.sub(r'^[^0-9a-zа-я]+', '', title.lower().replace('ё', 'е'))


def by_alphabet(poems):
    groups = {}
    for p in sorted(poems, key=lambda p: (alphabet_key(p['title']), p['date'])):
        first = alphabet_key(p['title'])[:1].upper()
        groups.setdefault(first or '…', []).append((p, p['date'][:4]))
    return sorted(groups.items(), key=lambda g: (not 'А' <= g[0] <= 'Я', g[0]))


def by_year(poems):
    groups = {}
    for p in sorted(poems, key=lambda p: (p['date'], p.get('time', '')), reverse=True):
        day, month = int(p['date'][8:]), MONTHS[int(p['date'][5:7]) - 1]
        groups.setdefault(p['date'][:4], []).append((p, f'{day} {month}'))
    return list(groups.items())


def page_heading(title, subtitle='', kicker=''):
    label = f'<p class="k">{e(kicker)}</p>' if kicker else ''
    sub = f'<p class="sub">{e(subtitle)}</p>' if subtitle else ''
    return f'<header class="page-heading"><div>{label}<h1 class="h">{e(title)}</h1>{sub}</div></header>'


def ebook_card(b, r, link=True):
    files = f'{r}media/books/{b["slug"]}'
    read = f'<a class="btn" href="{r}knigi/{b["slug"]}/">Читать на сайте</a>' if link else ''
    buy = f'<a class="btn ghost" href="{e(b["buy"])}" target="_blank" rel="noopener">Купить бумажную книгу</a>' if b.get('buy') else ''
    title = f'<a href="{r}knigi/{b["slug"]}/">{e(b["title"])}</a>' if link else e(b['title'])
    return f'''<article class="ebook"><img src="{files}.jpg" alt="Обложка книги «{e(b["title"])}»" width="600" loading="lazy">
<div><p class="k">{e(b["sub"])} · {b["year"]}</p><{"h2" if link else "h1"} class="h">{title}</{"h2" if link else "h1"}>
<p>{e(b["about"])}</p><p class="sub">{plural(len(b["poems"]))} · {e(b["publisher"])} · ISBN {b["isbn"]}</p>
{read}{buy}<p class="dl">Скачать: <a class="chip" href="{files}.epub" download>EPUB</a> <a class="chip" href="{files}.fb2" download>FB2</a> <a class="chip" href="{files}.pdf" download>PDF</a></p></div></article>'''


def section_art(b, r):
    """Рисунок раздела: assets/img/sections/<номер раздела>.webp. У раздела без рисунка карточка остаётся текстовой."""
    name = f'assets/img/sections/{b["id"]}.webp'
    return f'<img class="art" src="{r}{name}" alt="" width="84" height="84" loading="lazy">' if (ROOT / name).exists() else ''


def cards(books, r):
    return '<div class="grid">' + ''.join(
        f'<a class="sec" href="{r}razdel/{b["id"]}/">{section_art(b, r)}<span class="k">{e(b["kicker"])}</span>'
        f'<span class="t">{e(b["title"])}</span><span class="n">{plural(len(b["poems"]))}</span></a>' for b in books) + '</div>'


def daily_poems(poems, books):
    def compact(items):
        return [p for p in items if 4 <= p['text'].count('\n') <= 13 and max(map(len, p['text'].split('\n'))) < 60]

    def details(p):
        source = p.get('source', '')
        return dict(id=p['id'], title=p['title'], text=p['text'], author=archive_copy_author(p['text']),
                    url=f'{PUBLIC_SITE}stihi/{p["id"]}/', source=source if stihi_publication(source) else '')

    sections = {b['id']: b['poems'] for b in books}
    pools = {'recent': compact(poems)[:60] or poems[:1]}
    for season, (section, _) in SEASONS.items():
        pools[season] = compact(sections.get(section, []))
    return {k: [details(p) for p in items] for k, items in pools.items()}


def main():
    poems, books = load()
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(ROOT / 'assets', OUT / 'assets')
    allp = sorted(poems.values(), key=lambda p: (p['date'], p['time']), reverse=True)

    # главная
    pools = daily_poems(allp, books)
    day = pools['recent'][0]
    recent = ''.join(f'<li><a href="stihi/{p["id"]}/">{e(p["title"])}</a><time>{date_ru(p["date"])}</time></li>' for p in allp[:6])
    daily = json.dumps(pools, ensure_ascii=False).replace('</', '<\\/')
    about = typo((SRC / 'about.txt').read_text(encoding='utf-8'))
    welcome = about.split('Первые стихотворения')[0].strip()
    page('index.html', f'{AUTHOR} – С душою от сердца. Стихотворения разных лет', f'''
<div class="hero"><div class="wrap"><div class="in"><h1>С душою<br>от сердца <small>Стихотворения разных лет</small></h1>
<p class="sub">Творчество Татьяны Давыдовой</p>
<p class="epi">«Стихи спасают от невзгод.<br>А, может, ими душу лечишь!?»</p>
<a class="btn" href="stihi/">Читать стихи</a><a class="btn ghost" href="knigi/">Книги</a><a class="btn ghost" href="pesni/">Слушать песни</a><a class="btn ghost" href="video/">Смотреть видео</a><a class="btn ghost" href="stihi/{day["id"]}/" data-random>Случайное стихотворение</a>
<div role="status"><p id="random-fallback" hidden>Не удалось выбрать случайное стихотворение. <a class="more" href="#daily">К стихотворению дня</a></p></div></div></div></div>
<section id="resume" hidden><div class="wrap"><h2>Продолжить чтение</h2><ul class="rec list"></ul>
<p><button type="button" class="forget">Сбросить список прочтений на этом устройстве</button></p></div></section>
<section><div class="wrap"><h2>Разделы</h2>{cards(books, '')}</div></section>
<section class="alt"><div class="wrap two"><div><h2>Стихотворение дня</h2>
<article class="poem" id="daily"><h3>{e(day["title"])}</h3>{verse(day["text"], f'stihi/{day["id"]}/', day['source'], day['author'])}<a class="more" href="stihi/{day["id"]}/">Открыть страницу</a></article></div>
<div><h2>Новое</h2><ul class="rec">{recent}</ul></div></div></section>
<section><div class="wrap narrow"><h2>Слово автора</h2><p class="lead">{e(welcome)}</p><p><a class="more" href="o-sebe/">Об авторе</a></p></div></section>
<script type="application/json" id="daily-data">{daily}</script>''', 'home')

    # все разделы
    page('stihi/index.html', f'Стихотворения автора – {AUTHOR}', f'''<section><div class="wrap">
{page_heading('Стихотворения автора', f'{plural(len(poems))} в {len(books)} разделах')}
<p class="chips"><a class="chip" href="alfavit/">По алфавиту</a><a class="chip" href="gody/">По годам</a></p>
{cards(books, "../")}</div></section>''', edit='collection/poems')
    index_page('stihi/alfavit/index.html', 'Стихи по алфавиту', f'{plural(len(allp))} по первой букве названия', by_alphabet(allp))
    index_page('stihi/gody/index.html', 'Стихи по годам', f'{plural(len(allp))} по дате произведения, от новых к ранним', by_year(allp))

    songs = load_songs()
    ebooks = [json.loads(f.read_text(encoding='utf-8')) for f in sorted((SRC / 'ebooks').glob('*.json'))]
    ebooks.sort(key=lambda b: b['year'])
    for b in ebooks:
        for p in b['poems']:
            p.update({k: typo(v) for k, v in p.items() if isinstance(v, str)})
    works = [(f'stihi/{p["id"]}/', p['title'], p['text']) for p in allp]
    works += [(f'knigi/{b["slug"]}/{i + 1}/', p['title'], p['text']) for b in ebooks for i, p in enumerate(b['poems'])]
    records = link_recordings(songs, works)

    # раздел и произведения
    season = {sid: name for name, (sid, _) in SEASONS.items()}
    for b in books:
        ps = b['poems']
        lst = ''.join(f'<li><a href="../../stihi/{p["id"]}/">{e(p["title"])}</a><time>{p["date"][:4]}</time></li>' for p in ps)
        page(f'razdel/{b["id"]}/index.html', f'{b["title"]} – {AUTHOR}', f'''<section><div class="wrap narrow">
<p class="crumb"><a href="../../stihi/">Все разделы</a></p>
{page_heading(b['title'], plural(len(ps)), b['kicker'])}<ul class="rec list">{lst}</ul></div></section>''',
             desc=f'«{b["title"]}»: {plural(len(ps))} Татьяны Давыдовой.', image=hero_image(season.get(b['id'])))
        for i, p in enumerate(ps):
            prev = f'<a class="pn" href="../{ps[i-1]["id"]}/"><span>← Предыдущее</span>{e(ps[i-1]["title"])}</a>' if i else '<span></span>'
            nxt = f'<a class="pn r" href="../{ps[i+1]["id"]}/"><span>Следующее →</span>{e(ps[i+1]["title"])}</a>' if i + 1 < len(ps) else '<span></span>'
            path = f'stihi/{p["id"]}/'
            source = p.get('source', '')
            meta = date_ru(p['date']) + (f' · {e(p["rubric"])}' if p['rubric'] else '')
            page(f'{path}index.html', f'{p["title"]} – {AUTHOR}', f'''<section><div class="wrap reading">
<p class="crumb"><a href="../../razdel/{b["id"]}/">{e(b["title"])}</a></p>
<article class="poem big">{TOOLS}
<h1 class="h">{e(p["title"])}</h1>{listen(records.get(path, ()), "../../")}{verse(p["text"], path, source, archive_copy_author(p['text']), p['date'][:4])}
{poem_credit(meta, source, p['date'][:4], p.get('certificate') or '')}{actions(source)}</article>
<div class="pager">{prev}{nxt}</div>{read_next(ps, i)}</div></section>''', cls='read', desc=excerpt(p['text']), image=hero_image(season.get(b['id'])), edit=f'collection/poems/entry/content/poems/{p["filename"]}')

    # электронные книги
    publications = publication_index(allp)
    page('knigi/index.html', f'Книги – {AUTHOR}', f'''<section><div class="wrap narrow">
{page_heading('Книги', 'Изданные сборники: можно читать на сайте или скачать для электронной книги и телефона')}
{"".join(ebook_card(b, "../") for b in ebooks)}</div></section>''')
    for b in ebooks:
        ps, base = b['poems'], f'knigi/{b["slug"]}'
        lst = ''.join(f'<li><a href="{i + 1}/">{e(p["title"])}</a></li>' for i, p in enumerate(ps))
        page(f'{base}/index.html', f'{b["title"]} – {AUTHOR}', f'''<section><div class="wrap narrow">
<p class="crumb"><a href="../">Все книги</a></p>{ebook_card(b, "../../", False)}<h2>Содержание</h2><ul class="rec list">{lst}</ul></div></section>''')
        for i, p in enumerate(ps):
            prev = f'<a class="pn" href="../{i}/"><span>← Предыдущее</span>{e(ps[i-1]["title"])}</a>' if i else '<span></span>'
            nxt = f'<a class="pn r" href="../{i + 2}/"><span>Следующее →</span>{e(ps[i+1]["title"])}</a>' if i + 1 < len(ps) else '<span></span>'
            sub = f'<p class="sub">{e(p["sub"])}</p>' if p['sub'] else ''
            epi = '<p class="epigraph">' + '<br>'.join(map(e, p['epi'].split('\n'))) + '</p>' if p['epi'] else ''
            note = f'<p class="note">{e(p["note"])}</p>' if p['note'] else ''
            source = publications.get(publication_key(p), '')
            path = f'{base}/{i + 1}/'
            page(f'{path}index.html', f'{p["title"]} – {b["title"]}', f'''<section><div class="wrap reading">
<p class="crumb"><a href="../">{e(b["title"])}</a></p>
<article class="poem big">{TOOLS}
<h1 class="h">{e(p["title"])}</h1>{sub}{epi}{listen(records.get(path, ()), "../../../")}{verse(p["text"], path, source)}{note}
{poem_credit(f'Из книги «{e(b["title"])}», {b["year"]} · {i + 1} из {len(ps)}', source)}{actions(source)}</article>
<div class="pager">{prev}{nxt}</div></div></section>''', cls='read', desc=excerpt(p['text']))

    # избранное читателя хранится в его браузере
    page('izbrannoe/index.html', f'Избранное – {AUTHOR}', f'''<section><div class="wrap narrow">
{page_heading('Избранное', 'Стихи, которые вы отметили на этом устройстве')}
<ul class="rec list" id="favs"></ul><p id="favs-empty">Здесь пока пусто. Откройте любое стихотворение и нажмите «В избранное» под текстом.</p>
</div></section>''')

    # страница для несуществующих адресов: GitHub Pages показывает 404.html из корня сайта
    page('404.html', f'Страница не найдена – {AUTHOR}', f'''<section><div class="wrap narrow">
{page_heading('Страница не найдена', 'По этому адресу ничего нет: возможно, ссылка устарела или в ней опечатка')}
<p>Все произведения на месте – их можно найти по разделам, по алфавиту или поиском.</p>
<p><a class="btn" href="{urllib.parse.urlsplit(PUBLIC_SITE).path}stihi/">Читать стихи</a><a class="btn ghost" href="{urllib.parse.urlsplit(PUBLIC_SITE).path}poisk/">Поиск</a><a class="btn ghost" href="{urllib.parse.urlsplit(PUBLIC_SITE).path}">На главную</a></p>
</div></section>''', anywhere=True)

    # песни, декламации, видео
    known = [k for k, _ in SONG_SECTIONS]
    groups = [(t, [x for x in songs if x['section'] == k]) for k, t in SONG_SECTIONS]
    groups.append(('Другие записи', [x for x in songs if x['section'] not in known]))
    groups = [(t, g) for t, g in groups if g]
    toc = ''.join(f'<a class="chip" href="#g{i}">{e(t)} <b>{len(g)}</b></a>' for i, (t, g) in enumerate(groups))
    body = ''.join(f'<h2 id="g{i}">{e(t)}</h2>' + ''.join(song_html(x, '../') for x in g) for i, (t, g) in enumerate(groups))
    page('pesni/index.html', f'Песни и прочее – {AUTHOR}', f'''<section><div class="wrap narrow">
{page_heading('Песни и прочее', f'Песни на стихи Татьяны Давыдовой, декламации, стихи и музыка, видео: {len(songs)} записей')}
<p class="chips">{toc}</p>{body}</div></section>''', edit='collection/songs')
    if (ROOT / 'media').exists():
        shutil.copytree(ROOT / 'media', OUT / 'media')

    # видео с канала на YouTube
    vids = json.loads((SRC / 'videos.json').read_text(encoding='utf-8'))
    for v in vids:
        v['title'] = typo(v['title'])
    body = ''.join(f'<article class="song"><h3>{e(v["title"])}</h3><div class="video"><iframe src="https://www.youtube.com/embed/{e(v["id"])}?rel=0" '
                   f'title="{e(v["title"])}" loading="lazy" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe></div></article>' for v in vids)
    page('video/index.html', f'Видео – {AUTHOR}', f'''<section><div class="wrap narrow">
{page_heading('Видео', f'Видеоролики с канала Татьяны Давыдовой на YouTube: {len(vids)}')}
{body}
<p><a class="more" href="{YOUTUBE}">Открыть канал на YouTube</a></p></div></section>''', edit='file/videos')

    # об авторе
    paras = about_html(about, poems, '../')
    page('o-sebe/index.html', f'Об авторе – {AUTHOR}', f'<section><div class="wrap narrow">{page_heading("Об авторе")}<div class="prose">{paras}</div></div></section>')

    # поиск
    page('poisk/index.html', f'Поиск – {AUTHOR}', '''<section><div class="wrap narrow"><h1 class="h">Поиск</h1>
<label class="search-label" for="q">Слово или строчка из стихотворения, книги или песни</label>
<input id="q" class="q" type="search" autofocus>
<p class="sub" id="qn" role="status" aria-live="polite"></p><button type="button" class="btn ghost" id="retry-search" hidden>Повторить</button>
<ul class="rec list" id="res"></ul><button type="button" class="btn ghost" id="more" hidden></button></div></section>''')
    (OUT / 'assets' / 'search-index.json').write_text(json.dumps(
        search_index(allp, ebooks, songs), ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    (OUT / 'assets' / 'ids.json').write_text(json.dumps([p['id'] for p in allp]), encoding='utf-8')
    (OUT / '.nojekyll').write_text('')
    (OUT / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                     + ''.join(f'<url><loc>{e(u)}</loc></url>\n' for u in PAGES) + '</urlset>\n', encoding='utf-8')
    print('готово:', len(poems), 'произведений,', len(books), 'разделов,', len(songs), 'записей,', len(ebooks), 'книги')


if __name__ == '__main__':
    main()
