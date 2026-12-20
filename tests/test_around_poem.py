import pathlib, sys, unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / 'tools'))
import build

POEM = '\n'.join(f'Строка стихотворения номер {w}' for w in ('один', 'два', 'три', 'четыре', 'пять'))


def song(title, text=''):
    return {'id': '1', 'title': title, 'text': text}


class Recordings(unittest.TestCase):
    works = [('stihi/a/', 'Хорошая', POEM), ('stihi/b/', 'Другая', POEM.replace('Строка', 'Совсем иная строка'))]

    def test_recording_is_matched_by_text_not_by_title(self):
        s = song('"Другая" Музыка и исполнение', 'Вступление автора к этой записи\n' + POEM)
        self.assertEqual(build.link_recordings([s], self.works), {'stihi/a/': [s]})

    def test_recording_without_text_is_matched_by_quoted_title(self):
        s = song('Видео на песню "Хорошая"', 'Спасибо всем слушателям')
        self.assertEqual(build.link_recordings([s], self.works), {'stihi/a/': [s]})

    def test_closest_version_wins_in_archive_and_each_book(self):
        other = POEM.replace('номер пять', 'в другой редакции')
        works = self.works + [('stihi/c/', 'Хорошая - 2', other), ('knigi/x/1/', 'Хорошая', other)]
        s = song('Песня', POEM)
        self.assertEqual(build.link_recordings([s], works), {'stihi/a/': [s], 'knigi/x/1/': [s]})

    def test_poem_field_overrides_the_guess(self):
        s = dict(song('Видео на песню "Хорошая"'), poem='b')
        self.assertEqual(build.link_recordings([s], self.works), {'stihi/b/': [s]})

    def test_few_shared_lines_are_not_a_match(self):
        s = song('Попурри', POEM.split('\n')[0] + '\n' + '\n'.join(f'Чужая длинная строка {w}' for w in ('первая', 'вторая', 'третья')))
        self.assertEqual(build.link_recordings([s], self.works), {})


class Around(unittest.TestCase):
    def test_read_next_prefers_rubric_and_skips_neighbours(self):
        ps = [{'id': str(i), 'title': f'Стих {i}', 'date': '2020-01-01', 'rubric': 'лирика' if i > 5 else ''} for i in range(10)]
        html = build.read_next(ps, 7)
        self.assertEqual(html.count('<li>'), 3)
        for skipped in ('../6/', '../7/', '../8/'):
            self.assertNotIn(skipped, html)
        self.assertIn('../9/', html)
        self.assertEqual(html, build.read_next(ps, 7))
        self.assertEqual(build.read_next(ps[:2], 0), '')

    def test_review_link_only_for_stihi_ru_source(self):
        self.assertIn('href="https://stihi.ru/addrec.html?2017/09/17/752"', build.actions('https://stihi.ru/2017/09/17/752'))
        self.assertNotIn('addrec', build.actions(''))
        self.assertIn('data-fav', build.actions(''))

    def test_listen_block_is_collapsed_under_a_one_line_summary(self):
        rec = {'id': '7', 'title': 'Песня', 'audio': 'https://example.org/a.mp3', 'local': False}
        self.assertEqual(build.listen([], '../'), '')
        self.assertIn('<details class="listen"><summary>Слушать: 1 запись</summary>', build.listen([rec], '../'))
        self.assertIn('<summary>Слушать: 2 записи</summary>', build.listen([rec, rec], '../'))
        self.assertIn('<summary>Слушать: 5 записей</summary>', build.listen([rec] * 5, '../'))


if __name__ == '__main__':
    unittest.main()
