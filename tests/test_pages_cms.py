import contextlib, io, json, pathlib, re, sys, tempfile, unittest
from unittest.mock import patch

import yaml

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / 'tools'))
import build
from poems import poem_ids


class PagesCMS(unittest.TestCase):
    def test_saved_poems_round_trip_through_the_site(self):
        with tempfile.TemporaryDirectory() as d:
            root = pathlib.Path(d)
            src = root / 'content'
            out = root / '_site'
            (root / 'assets').mkdir()
            (src / 'poems').mkdir(parents=True)
            old_id = '2026-10-16-6940'
            new_id = 'site-2027-01-12-181233'
            text = '  Первый снег\nВторая строка\n\nТретья строка\n---\nЕщё строка'
            new = ('---\ntitle: Снег и тепло\ndate: 2027-01-12\nbook: "2"\n'
                   'certificate: "127011200000"\n---\n' + text)
            edited = ('---\nid: ' + old_id + '\ntitle: "Стихи: исправлено"\nbook: \'2\'\n'
                      'date: 2026-10-16\ntime: "22:13"\n'
                      'source: https://stihi.ru/2026/10/16/6940\n---\nТекст после правки\n')
            (src / 'poems' / f'{new_id}.md').write_bytes(new.replace('\n', '\r\n').encode())
            (src / 'poems' / 'Стихи #1.md').write_text(edited, encoding='utf-8')
            (src / 'books.json').write_text(json.dumps([
                dict(id='0', title='Без раздела', poems=[old_id]),
                dict(id='2', title='Зима', poems=[]),
            ]), encoding='utf-8')
            (src / 'about.txt').write_text('Об авторе.', encoding='utf-8')
            (src / 'videos.json').write_text('[]', encoding='utf-8')
            (src / 'ebooks').mkdir()
            (src / 'ebooks/book.json').write_text(json.dumps(dict(
                slug='book', title='Книга', sub='Сборник', year=2026, about='Описание',
                publisher='Издательство', isbn='123', poems=[
                    dict(title='Стихи: исправлено', text='Текст после правки', sub='', epi='', note=''),
                ],
            )), encoding='utf-8')
            (src / 'songs').mkdir()
            (src / 'songs/site-2027-01-12-181234.md').write_text(
                '---\ntitle: Новая песня\ndate: 2027-01-12\nsection: Песни на мои стихи\n'
                'recording: /Mom-s_poem_project/media/audio/primer.mp3\n---\n', encoding='utf-8')
            (src / 'songs/site-2027-01-12-181235.md').write_text(
                '---\ntitle: Новая декламация\ndate: 2027-01-12\nsection: Декламация\n'
                'recording: /Mom-s_poem_project/media/audio/2027/01/primer.mp3\n---\n', encoding='utf-8')
            with patch.multiple(build, SRC=src, OUT=out, ROOT=root), contextlib.redirect_stdout(io.StringIO()):
                build.main()
            self.assertEqual(poem_ids(src / 'poems'), ({new_id, old_id}, []))
            self.assertFalse((out / 'razdel/0/index.html').exists())
            section = (out / 'razdel/2/index.html').read_text(encoding='utf-8')
            home = (out / 'index.html').read_text(encoding='utf-8').split('<h2>Новое</h2>')[1].split('</ul>')[0]
            for pid in (new_id, old_id):
                self.assertIn(f'stihi/{pid}/', section)
                self.assertIn(f'stihi/{pid}/', home)
            rendered = (out / 'stihi' / new_id / 'index.html').read_text(encoding='utf-8')
            self.assertIn('<span class="l">  Первый снег</span><span class="l">Вторая строка</span></div>'
                          '<div class="st"><span class="l">Третья строка</span>', rendered)
            self.assertIn('Свидетельство о публикации №127011200000', rendered)
            archive = (out / 'stihi' / old_id / 'index.html').read_text(encoding='utf-8')
            self.assertIn('№126101606940', archive)
            self.assertIn('Текст после правки', archive)
            cms = 'https://app.pagescms.org/github/devin-top/Mom-s_poem_project/main/'
            self.assertIn(f'href="{cms}collection/poems/entry/content/poems/'
                          '%D0%A1%D1%82%D0%B8%D1%85%D0%B8%20%231.md" target="_blank" rel="nofollow noopener"', archive)
            self.assertIn(f'href="{cms}collection/poems/entry/content/poems/{new_id}.md"', rendered)
            self.assertRegex(archive, r'<p class="meta editable-meta">[^<]+ <span class="cms-action">.*?>изменить</a></span></p>')
            catalog = (out / 'stihi/index.html').read_text(encoding='utf-8')
            self.assertIn(f'href="{cms}collection/poems/new"', catalog)
            book = (out / 'knigi/book/1/index.html').read_text(encoding='utf-8')
            self.assertNotIn(cms, book)
            videos = (out / 'video/index.html').read_text(encoding='utf-8')
            self.assertIn(f'href="{cms}file/videos"', videos)
            search = json.loads((out / 'assets/search-index.json').read_text(encoding='utf-8'))
            self.assertEqual(search[:2], [
                dict(u=f'stihi/{new_id}/', t='Снег и тепло', x=text),
                dict(u=f'stihi/{old_id}/', t='Стихи: исправлено', x='Текст после правки'),
            ])
            self.assertEqual({k: search[2][k] for k in 'uk'}, dict(u='knigi/book/1/', k='книга «Книга»'))
            song = next(s for s in search if s['t'] == 'Новая песня')
            self.assertEqual(song['k'], 'песни и декламации')
            self.assertIn(f'id="{song["u"].removeprefix("pesni/#")}"', (out / 'pesni/index.html').read_text(encoding='utf-8'))
            songs = (out / 'pesni/index.html').read_text(encoding='utf-8')
            self.assertIn('Новая песня', songs)
            self.assertIn('src="../media/audio/primer.mp3"', songs)
            self.assertIn('src="../media/audio/2027/01/primer.mp3"', songs)
            self.assertIn(f'href="{cms}collection/songs/entry/content/songs/site-2027-01-12-181234.md"', songs)
            self.assertRegex(songs, r'<p class="meta editable-meta">12 января 2027 <span class="cms-action">.*?>изменить</a></span></p>')

    def test_configuration_matches_archive(self):
        config = yaml.safe_load((build.ROOT / '.pages.yml').read_text(encoding='utf-8'))
        songs = next(c for c in config['content'] if c['name'] == 'songs')
        groups = next(f for f in songs['fields'] if f['name'] == 'section')['options']['values']
        self.assertEqual([g['value'] if isinstance(g, dict) else g for g in groups],
                         [name for name, _ in build.SONG_SECTIONS])
        catalog = next(c for c in config['content'] if c['name'] == 'sections')
        books = json.loads((build.SRC / catalog['path'].split('/')[-1]).read_text(encoding='utf-8'))
        self.assertEqual(catalog['list']['min'], len(books))
        self.assertEqual(catalog['list']['max'], len(books))
        _, sections = build.load()
        self.assertEqual({b['id']: [p['id'] for p in b['poems']] for b in sections},
                         {b['id']: b['poems'] for b in books})

    def test_song_video_accepts_youtube_embed_query_parameters(self):
        config = yaml.safe_load((build.ROOT / '.pages.yml').read_text(encoding='utf-8'))
        songs = next(c for c in config['content'] if c['name'] == 'songs')
        pattern = next(f['pattern'] for f in songs['fields'] if f['name'] == 'video')
        embed = 'https://www.youtube.com/embed/fZzLSKx10_8'
        for suffix in ('', '?rel=0', '?feature=oembed', '?start=90', '?start=90&rel=0'):
            with self.subTest(suffix=suffix):
                self.assertRegex(embed + suffix, pattern)
        self.assertIsNone(re.fullmatch(pattern, 'https://www.youtube.com.example.org/embed/fZzLSKx10_8'))
