import pathlib, sys, tempfile, unittest
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / 'tools'))
import build


class Sharing(unittest.TestCase):
    def test_excerpt_keeps_whole_lines_within_the_limit(self):
        self.assertEqual(build.excerpt('Раз\n\nДва\nТри', 12), 'Раз / Два…')
        self.assertEqual(build.excerpt('Раз\nДва'), 'Раз / Два')
        self.assertEqual(build.excerpt('Одна длинная строка прозы\nДва', 12), 'Одна…')
        self.assertEqual(build.excerpt('Раз\nОдна длинная строка прозы', 20), 'Раз / Одна длинная…')
        self.assertEqual(build.excerpt('Слитно' * 9, 12), 'СлитноСлитн…')

    def test_page_has_description_card_and_local_fonts(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(build, 'OUT', pathlib.Path(tmp)), patch.object(build, 'PAGES', []):
            build.page('stihi/A/index.html', 'Стих', '', desc='Строка "раз"', image=build.hero_image('summer'))
            doc = (pathlib.Path(tmp) / 'stihi/A/index.html').read_text(encoding='utf-8')
            self.assertEqual(build.PAGES, [build.PUBLIC_SITE + 'stihi/A/'])
        self.assertIn('<meta name="description" content="Строка &quot;раз&quot;">', doc)
        self.assertIn(f'<meta property="og:url" content="{build.PUBLIC_SITE}stihi/A/">', doc)
        self.assertIn(f'<meta property="og:image" content="{build.PUBLIC_SITE}assets/img/hero-summer.jpg">', doc)
        self.assertNotIn('fonts.googleapis.com', doc)
        for name in ('', '-winter', '-summer', '-autumn'):
            self.assertTrue((build.ROOT / f'assets/img/hero{name}.jpg').exists())


if __name__ == '__main__':
    unittest.main()
