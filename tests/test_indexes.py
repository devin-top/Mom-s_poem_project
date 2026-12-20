import pathlib, sys, tempfile, unittest
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / 'tools'))
import build


def poem(title, date, time='10:00'):
    return {'id': date, 'title': title, 'date': date, 'time': time}


class Indexes(unittest.TestCase):
    poems = [poem('«Ёлка»', '2012-01-05'), poem('Ель', '2011-03-01'), poem('...а снег идёт', '2012-12-31'), poem('Memento mori!', '2012-06-01')]

    def test_alphabet_ignores_quotes_and_yo_and_puts_latin_last(self):
        groups = by = build.by_alphabet(self.poems)
        self.assertEqual([name for name, _ in groups], ['А', 'Е', 'M'])
        self.assertEqual([(p['title'], note) for p, note in by[1][1]], [('«Ёлка»', '2012'), ('Ель', '2011')])

    def test_years_go_from_newest(self):
        groups = build.by_year(self.poems)
        self.assertEqual([name for name, _ in groups], ['2012', '2011'])
        self.assertEqual([(p['title'], note) for p, note in groups[0][1]],
                         [('...а снег идёт', '31 декабря'), ('Memento mori!', '1 июня'), ('«Ёлка»', '5 января')])

    def test_not_found_page_links_from_site_root_and_stays_out_of_sitemap(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(build, 'OUT', pathlib.Path(tmp)), patch.object(build, 'PAGES', []) as pages:
            build.page('404.html', 'Страница не найдена', '', anywhere=True)
            doc = (pathlib.Path(tmp) / '404.html').read_text(encoding='utf-8')
        self.assertEqual(pages, [])
        self.assertIn('<meta name="robots" content="noindex">', doc)
        self.assertIn('href="/Mom-s_poem_project/assets/style.css"', doc)
        self.assertIn('data-root="/Mom-s_poem_project/"', doc)


class Sections(unittest.TestCase):
    def test_motto_links_to_the_poem_it_quotes(self):
        b = dict(id='1', epigraph='Первая строка\nВторая строка',
                 poems=[dict(id='a', title='Другое', text='Первая строка\nИное'), dict(id='b', title='Стих', text='Начало\nПервая строка\nВторая строка')])
        self.assertEqual(build.motto(b), '<blockquote class="motto">Первая строка<br>Вторая строка'
                                         '<cite><a href="../../stihi/b/">«Стих»</a></cite></blockquote>')
        self.assertEqual(build.motto(dict(b, epigraph='Своя строка')), '<blockquote class="motto">Своя строка</blockquote>')
        self.assertEqual(build.motto(dict(b, epigraph='')), '')

    def test_card_has_art_only_when_the_file_exists(self):
        self.assertIn('src="../assets/img/sections/4.webp"', build.section_art(dict(id='4'), '../'))
        self.assertEqual(build.section_art(dict(id='нет'), '../'), '')


if __name__ == '__main__':
    unittest.main()
