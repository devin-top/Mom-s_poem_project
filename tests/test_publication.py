import pathlib, sys, tempfile, unittest
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / 'tools'))
import build
from poems import read_poem


class Publication(unittest.TestCase):
    def test_stihi_credit_uses_the_original_date_and_certificate(self):
        source = 'https://stihi.ru/2026/10/16/6940'
        credit = build.publication_credit(source, '2025')
        self.assertIn('© Copyright: <a href="https://stihi.ru/avtor/tatadavydova">Татьяна Сергеевна Давыдова</a>, 2026', credit)
        self.assertIn(f'<a href="{source}">Свидетельство о публикации №126101606940</a>', credit)
        self.assertIn('№112032100037', build.publication_credit('https://stihi.ru/2012/03/21/37'))

    def test_unknown_original_gets_author_credit_without_a_certificate(self):
        credit = build.publication_credit('https://www.chitalnya.ru/work/12345/')
        self.assertIn(build.STIHI_AUTHOR, credit)
        self.assertNotIn('Свидетельство', credit)
        self.assertNotIn('chitalnya.ru', credit)

    def test_book_match_requires_both_title_and_text_and_is_unambiguous(self):
        poem = dict(title='Заголовок', text='Строка\nДругая строка', source='https://stihi.ru/2026/10/16/6940')
        book_poem = dict(title='ЗАГОЛОВОК', text='Строка  Другая строка')
        sources = build.publication_index([poem])
        self.assertEqual(sources[build.publication_key(book_poem)], poem['source'])
        self.assertNotIn(build.publication_key(dict(book_poem, text='Другое произведение')), sources)
        duplicate = dict(poem, source='https://stihi.ru/2026/10/17/1')
        self.assertNotIn(build.publication_key(book_poem), build.publication_index([poem, duplicate]))

    def test_only_attributed_verses_opt_in_to_copying_with_credit(self):
        source = 'https://stihi.ru/2026/10/16/6940'
        archive = build.verse('Строка', 'stihi/2026-10-16-6940/', source)
        self.assertIn('data-copy-url="https://devin-top.github.io/Mom-s_poem_project/stihi/2026-10-16-6940/"', archive)
        self.assertIn('data-copy-author="Татьяна Сергеевна Давыдова"', archive)
        self.assertIn(f'data-copy-source="{source}"', archive)
        book = build.verse('Строка', 'knigi/kniga/1/')
        self.assertIn('/knigi/kniga/1/"', book)
        self.assertNotIn('data-copy-source', book)
        self.assertNotIn('data-copy-', build.verse('Текст песни'))

    def test_bylined_article_excerpt_keeps_its_own_author_and_source(self):
        poem = read_poem(build.SRC / 'poems' / '2026-11-14-8296.md')
        author = build.archive_copy_author(poem['text'])
        content = build.verse(poem['text'], f'stihi/{poem["id"]}/', poem['source'], author)
        self.assertIn('data-copy-author="Протопресвитер Андрей Алёшин"', content)
        self.assertIn('data-copy-source="https://stihi.ru/2026/11/14/8296"', content)
        self.assertEqual(build.archive_copy_author(f'Мой текст\n\n{poem["text"]}'), build.FULL_AUTHOR)

    def test_navigation_uses_the_requested_order_and_labels(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(build, 'OUT', pathlib.Path(folder)):
            build.page('stihi/index.html', 'Стихотворения автора', '')
            page = (pathlib.Path(folder) / 'stihi/index.html').read_text(encoding='utf-8')
        nav = page.split('<nav class="wrap bar">', 1)[1].split('</nav>', 1)[0]
        first_row, sections = nav.split('<div class="nav-links">', 1)
        self.assertEqual(first_row, '<a class="logo" href="../">Татьяна Давыдова</a><a href="../o-sebe/">Об авторе</a>')
        self.assertEqual(sections, '<a href="../stihi/">Стихи</a>'
                         '<a href="../knigi/">Книги</a><a href="../pesni/">Песни</a>'
                         '<a href="../video/">Видео</a><a href="../poisk/">Поиск</a></div>')
